# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Deterministic Fixed-Timestep Terrestrial Touring Kinematics, Terrain Grade & TTC Guard.

Controls basis (mandatory):
  yaw=0 faces world -Z, +yaw is CCW about +Y, forward = (-sin(yaw), 0, -cos(yaw)).
  KeyA -> steer +1 -> yaw increases -> forward.x goes negative -> nose turns screen-left.
  KeyD -> steer -1 -> mirror. Vehicle A/D is yaw rate, never strafe.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .protocol import LandReceiptChain, pack_trits_i2s

DT = 1.0 / 60.0
DT_CAP = 0.1
DEADBAND = 0.03


def forward(yaw: float) -> Tuple[float, float, float]:
    return (-math.sin(yaw), 0.0, -math.cos(yaw))


def steer_from_keys(key_a: bool, key_d: bool) -> int:
    """Trit steer: A=+1 (left), D=-1 (right), both/neither=0."""
    return (1 if key_a else 0) - (1 if key_d else 0)


def _wrap_angle(angle: float) -> float:
    while angle > math.pi:
        angle -= 2.0 * math.pi
    while angle < -math.pi:
        angle += 2.0 * math.pi
    return angle


@dataclass
class Pose:
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    yaw: float = 0.0

    def as_dict(self) -> Dict[str, float]:
        return {
            "x": round(self.x, 6),
            "y": round(self.y, 6),
            "z": round(self.z, 6),
            "yaw": round(self.yaw, 6),
        }


def terrain_elevation_at(x: float, z: float) -> float:
    """Deterministic smooth ridge elevation field (m) descending toward shoreline z=-60."""
    return 1.2 * math.sin(0.05 * x) * math.cos(0.04 * z) + max(0.0, (z + 60.0) * 0.02)


def heading_steer(pose: Pose, target_xz: Tuple[float, float], deadband: float = DEADBAND) -> int:
    """Heading-error trit controller: positive yaw error -> +1 (A=left)."""
    dx = target_xz[0] - pose.x
    dz = target_xz[1] - pose.z
    err = _wrap_angle(math.atan2(-dx, -dz) - pose.yaw)
    if err > deadband:
        return 1
    if err < -deadband:
        return -1
    return 0


@dataclass
class Touring:
    """Sovereign terrestrial Touring vehicle dynamics (fixed 1/60s step, trit throttle/steer)."""
    pose: Pose = field(default_factory=Pose)
    speed: float = 0.0
    max_speed: float = 8.0
    accel: float = 6.0
    turn_rate: float = 1.6
    grade_enabled: bool = False
    step_count: int = 0

    def evaluate_lidar_ttc_guard(self, obstacle_distance_m: Optional[float], min_ttc_s: float = 1.2) -> int:
        """Return -1 emergency brake trit if forward closing TTC < min_ttc_s, else 0."""
        if obstacle_distance_m is None or self.speed <= 0.05:
            return 0
        ttc = obstacle_distance_m / self.speed
        return -1 if ttc < min_ttc_s else 0

    def step(
        self,
        throttle: int,
        steer: int,
        dt: float = DT,
        obstacle_distance_m: Optional[float] = None,
    ) -> Pose:
        if throttle not in (-1, 0, 1) or steer not in (-1, 0, 1):
            raise ValueError("Touring accepts trit inputs in {-1, 0, +1} only")
        dt = min(dt, DT_CAP)
        eff_throttle = throttle
        if self.evaluate_lidar_ttc_guard(obstacle_distance_m) == -1 and eff_throttle > -1:
            eff_throttle = -1

        grade_drag = 0.0
        if self.grade_enabled:
            fx0, _, fz0 = forward(self.pose.yaw)
            h0 = terrain_elevation_at(self.pose.x, self.pose.z)
            h1 = terrain_elevation_at(self.pose.x + fx0 * 0.5, self.pose.z + fz0 * 0.5)
            slope = (h1 - h0) / 0.5
            grade_drag = 9.81 * slope * 0.15

        self.speed += (eff_throttle * self.accel - grade_drag) * dt
        self.speed = max(-self.max_speed / 2.0, min(self.max_speed, self.speed))
        if eff_throttle == 0:
            self.speed *= max(0.0, 1.0 - 1.5 * dt)

        speed_factor = max(-1.0, min(1.0, self.speed / 2.0))
        self.pose.yaw += steer * self.turn_rate * speed_factor * dt
        fx, _, fz = forward(self.pose.yaw)
        self.pose.x += fx * self.speed * dt
        self.pose.z += fz * self.speed * dt
        if self.grade_enabled:
            self.pose.y = terrain_elevation_at(self.pose.x, self.pose.z)
        self.step_count += 1
        return self.pose


class FixedLoop:
    """Fixed 1/60 s physics accumulator with 0.1 s frame-delta cap."""

    def __init__(self, craft: Touring) -> None:
        self.craft = craft
        self.acc = 0.0

    def advance(self, frame_dt: float, throttle: int, steer: int) -> int:
        self.acc += min(frame_dt, DT_CAP)
        steps = 0
        while self.acc >= DT:
            self.craft.step(throttle, steer, DT)
            self.acc -= DT
            steps += 1
        return steps


def run_overland_waypoint_mission(
    waypoints: Sequence[Tuple[float, float]] = ((-10.0, -30.0), (0.0, -60.0)),
    start_xz: Tuple[float, float] = (-20.0, 0.0),
    capture_radius: float = 4.0,
    max_ticks: int = 3600,
    grade_enabled: bool = True,
) -> Dict[str, Any]:
    """Navigate a multi-waypoint overland Touring route to shoreline handoff, sealing receipts per second."""
    touring = Touring(pose=Pose(x=start_xz[0], z=start_xz[1]), grade_enabled=grade_enabled)
    if grade_enabled:
        touring.pose.y = terrain_elevation_at(touring.pose.x, touring.pose.z)
    chain = LandReceiptChain("gaia_terrain")
    wp_idx = 0
    captured_ticks: List[int] = []
    tick = 0

    while tick < max_ticks and wp_idx < len(waypoints):
        tick += 1
        target = waypoints[wp_idx]
        steer = heading_steer(touring.pose, target)
        touring.step(1, steer, DT)
        if tick % 60 == 0:
            chain.emit(
                "land_move",
                {
                    "tick": tick,
                    "waypoint": wp_idx,
                    "throttle": 1,
                    "steer": steer,
                    "pose": touring.pose.as_dict(),
                    "speed": round(touring.speed, 6),
                    "trit_hex": pack_trits_i2s([1, steer]),
                },
            )
        if math.hypot(touring.pose.x - target[0], touring.pose.z - target[1]) <= capture_radius:
            captured_ticks.append(tick)
            chain.emit(
                "waypoint_captured",
                {
                    "tick": tick,
                    "waypoint": wp_idx,
                    "pose": touring.pose.as_dict(),
                    "trit_hex": pack_trits_i2s([1, steer]),
                },
            )
            wp_idx += 1

    return {
        "ok": wp_idx == len(waypoints) and chain.verify(),
        "vehicle": "Touring",
        "waypoints_total": len(waypoints),
        "waypoints_captured": wp_idx,
        "captured_ticks": captured_ticks,
        "total_ticks": tick,
        "final_pose": touring.pose.as_dict(),
        "final_speed": round(touring.speed, 6),
        "receipts_count": len(chain.entries),
        "chain_verified": chain.verify(),
        "chain_tip": chain.tip,
    }
