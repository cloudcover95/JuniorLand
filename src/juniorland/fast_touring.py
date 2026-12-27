# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
"""Fast Touring step. Cached forward when steer is held.

Bit-exact vs Touring.step when the turn path uses the same += math.
"""
from __future__ import annotations

import math
from typing import Any, Optional

from .touring_sim import DT, DT_CAP, Pose, Touring, terrain_elevation_at


class FastTouring(Touring):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._fx = -math.sin(self.pose.yaw)
        self._fz = -math.cos(self.pose.yaw)
        self._yaw_cached = self.pose.yaw

    def _refresh_forward(self) -> None:
        if self.pose.yaw != self._yaw_cached:
            self._fx = -math.sin(self.pose.yaw)
            self._fz = -math.cos(self.pose.yaw)
            self._yaw_cached = self.pose.yaw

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
        eff = throttle
        if obstacle_distance_m is not None and self.speed > 0.05:
            if obstacle_distance_m / self.speed < 1.2:
                eff = -1
        grade_drag = 0.0
        if self.grade_enabled:
            self._refresh_forward()
            h0 = terrain_elevation_at(self.pose.x, self.pose.z)
            h1 = terrain_elevation_at(self.pose.x + self._fx * 0.5, self.pose.z + self._fz * 0.5)
            grade_drag = 9.81 * ((h1 - h0) / 0.5) * 0.15
        self.speed += (eff * self.accel - grade_drag) * dt
        self.speed = max(-self.max_speed / 2.0, min(self.max_speed, self.speed))
        if eff == 0:
            self.speed *= max(0.0, 1.0 - 1.5 * dt)
        sf = max(-1.0, min(1.0, self.speed / 2.0))
        if steer != 0:
            self.pose.yaw += steer * self.turn_rate * sf * dt
            self._fx = -math.sin(self.pose.yaw)
            self._fz = -math.cos(self.pose.yaw)
            self._yaw_cached = self.pose.yaw
        else:
            self._refresh_forward()
        self.pose.x += self._fx * self.speed * dt
        self.pose.z += self._fz * self.speed * dt
        if self.grade_enabled:
            self.pose.y = terrain_elevation_at(self.pose.x, self.pose.z)
        self.step_count += 1
        return self.pose


def selftest() -> dict[str, Any]:
    base = Touring()
    fast = FastTouring()
    for _ in range(600):
        base.step(1, 1)
        fast.step(1, 1)
    dx = abs(base.pose.x - fast.pose.x)
    dz = abs(base.pose.z - fast.pose.z)
    return {"ok": dx < 1e-9 and dz < 1e-9, "dx": dx, "dz": dz}
