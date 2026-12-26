# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""JuniorLand — Sovereign Terrestrial Kinematics, Spatial CAD/DFM & Host Envelope."""
from __future__ import annotations

from .hephaestus_cad import evaluate_deck_dfm_contract, make_watertight_box_stl, verify_binary_stl_manifold
from .host_envelope import evaluate_bms_thermal_governor, sov_pio_dampen_hid, verify_t67_kinship_header
from .protocol import LAND_LEDGERS, PROTOCOL_ID, RATE, LandReceiptChain, pack_trits_i2s, winsor_p95_pack
from .rover_sim import DT, FixedLoop, LandRover, Pose, forward, heading_steer, steer_from_keys

__version__ = "0.1.0"
__all__ = [
    "DT",
    "FixedLoop",
    "LAND_LEDGERS",
    "LandReceiptChain",
    "LandRover",
    "PROTOCOL_ID",
    "Pose",
    "RATE",
    "evaluate_bms_thermal_governor",
    "evaluate_deck_dfm_contract",
    "forward",
    "heading_steer",
    "make_watertight_box_stl",
    "pack_trits_i2s",
    "sov_pio_dampen_hid",
    "steer_from_keys",
    "verify_binary_stl_manifold",
    "verify_t67_kinship_header",
    "winsor_p95_pack",
]
