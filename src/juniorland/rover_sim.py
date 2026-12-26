# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Additive compatibility shim re-exporting `Touring` kinematics from `touring_sim`."""
from __future__ import annotations

from .touring_sim import (
    DEADBAND,
    DT,
    DT_CAP,
    FixedLoop,
    Pose,
    Touring,
    forward,
    heading_steer,
    run_overland_waypoint_mission,
    steer_from_keys,
    terrain_elevation_at,
)

__all__ = [
    "DEADBAND",
    "DT",
    "DT_CAP",
    "FixedLoop",
    "Pose",
    "Touring",
    "forward",
    "heading_steer",
    "run_overland_waypoint_mission",
    "steer_from_keys",
    "terrain_elevation_at",
]
