# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""JuniorLand 4B Muse Sandbox & goldend-osai-omega/1 Shoreline Handoff Bridge.

Bridges JuniorLand's terrestrial stack (Touring 1/60s kinematics, Hephaestus STL Euler DFM,
48V/45W BMS thermal governor, T67 kinship) into:
  - 4B BitNet b1.58 side-training feature packs (Winsor-P95 I2_S + LandReceiptChain close)
  - Land-kingdom sibling slots (JuniorMemSys-Suite #5, JuniorOmega #7, JuniorPython-Suite #20)
  - Deterministic Land->Sea shoreline handoff capsules for JuniorSea docking
  - Honest Linux/Metal user-space runtime descriptors (`watts_measured=False`, loopback-only)
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from .hephaestus_cad import evaluate_deck_dfm_contract
from .host_envelope import evaluate_bms_thermal_governor, sov_pio_dampen_hid, verify_t67_kinship_header
from .protocol import (
    BIND_HOST,
    FLAGS,
    PROTOCOL_ID,
    RATE,
    LandReceiptChain,
    canonical_close,
    winsor_p95_pack,
)
from .touring_sim import run_overland_waypoint_mission

EXECUTION_PLANE = "user-space"
MUSE_4B_TARGET = "muse-4b-b158-i2s"

LAND_SIBLING_SLOTS: Dict[str, Dict[str, Any]] = {
    "JuniorMemSys-Suite": {"slot": 5, "plane": "notes", "role": "palace", "binding": "kernel/engines/omni_svd_tda.py tda-mesh"},
    "JuniorOmega": {"slot": 7, "plane": "cad", "role": "cad", "binding": "kernel/engines/omega_spatial_rail.py gcode-dryrun"},
    "JuniorPython-Suite": {"slot": 20, "plane": "os", "role": "runtime", "binding": "kernel/engines/python_adapter.py"},
}

LAND_RUNTIME_BRIDGE: Dict[str, Any] = {
    "kingdom": "Land",
    "vehicle": "Touring",
    "protocol": PROTOCOL_ID,
    "bind_host": BIND_HOST,
    "execution_plane": EXECUTION_PLANE,
    "watts_measured": False,
    "runtimes": {
        "python_engine": "juniorland.touring_sim + hephaestus_cad + host_envelope",
        "linux_kernel_target": "csrc/goldend_trit.c (x86_64/aarch64-neon, 32KB tile)",
        "metal_runtime_target": "arm64-apple-darwin / asahi-mlx (TQ2_0 export only)",
        "mcp_stdio": "juniorland.mcp_stdio",
    },
}


def build_land_4b_feature_pack(
    bus_voltage_v: float = 48.0,
    soc_pct: float = 82.0,
    temp_c: float = 34.0,
    prev_close: Optional[str] = None,
) -> Dict[str, Any]:
    """Pack Touring kinematics, STL DFM, and 48V BMS governor state into a 4B Muse I2_S feature frame."""
    mission = run_overland_waypoint_mission()
    dfm = evaluate_deck_dfm_contract()
    gov = evaluate_bms_thermal_governor(bus_voltage_v=bus_voltage_v, soc_pct=soc_pct, temp_c=temp_c)
    kin = verify_t67_kinship_header("d" * 64)
    pio = sov_pio_dampen_hid([0.05, 0.85, -0.75, 0.0])

    # Deterministic 16-feature terrestrial state vector for 4B side-training conditioning.
    features: List[float] = [
        float(mission["total_ticks"]) / 1000.0,
        float(mission["waypoints_captured"]),
        float(dfm["manifold"]["euler_chi"]),
        float(dfm["manifold"]["volume_cm3"]) / 1000.0,
        float(bus_voltage_v) / 48.0,
        float(soc_pct) / 100.0,
        float(temp_c) / 100.0,
        1.0 if gov["governor_state"] == "NOMINAL" else -1.0,
        1.0 if kin["ok"] else -1.0,
        float(pio["trits"][0]),
        float(pio["trits"][1]),
        float(pio["trits"][2]),
        float(pio["trits"][3]),
        0.05,
        1.0,
        -1.0 if gov["governor_state"] == "LOW_POWER_SURVIVAL" else 0.0,
    ]
    pk = winsor_p95_pack(features)
    chain = LandReceiptChain("mnemosyne_land")
    if prev_close:
        chain.prev = prev_close
    entry = chain.emit(
        "muse_land_4b",
        {
            "target": MUSE_4B_TARGET,
            "vehicle": "Touring",
            "gov": gov["governor_state"],
            "euler": dfm["manifold"]["euler_chi"],
            "trit_hex": pk["i2s_hex"],
        },
    )
    note = entry["note"]
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "bind_host": BIND_HOST,
        "execution_plane": EXECUTION_PLANE,
        "kingdom": "Land",
        "target_4b": MUSE_4B_TARGET,
        "flags": dict(FLAGS),
        "mission_tip": mission["chain_tip"],
        "dfm_close": dfm["close"],
        "governor_state": gov["governor_state"],
        "i2s_hex": pk["i2s_hex"],
        "feature_count": len(features),
        "land_slots": sorted(LAND_SIBLING_SLOTS.keys()),
        "runtime_bridge": dict(LAND_RUNTIME_BRIDGE),
        "note": note,
        "close": entry["close"],
    }


def emit_land_shoreline_capsule(
    bus_voltage_v: float = 48.0,
    soc_pct: float = 82.0,
    temp_c: float = 34.0,
) -> Dict[str, Any]:
    """Emit a self-verifying JuniorLand -> JuniorSea shoreline handoff capsule."""
    pack = build_land_4b_feature_pack(bus_voltage_v=bus_voltage_v, soc_pct=soc_pct, temp_c=temp_c)
    capsule_note = (
        f"receipt: land_shoreline_capsule target={MUSE_4B_TARGET} "
        f"land_tip={pack['close']} i2s={pack['i2s_hex']} rate={RATE}"
    )
    capsule_close = canonical_close(pack["close"], bytes.fromhex(pack["i2s_hex"]), capsule_note)
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "rate": RATE,
        "bind_host": BIND_HOST,
        "execution_plane": EXECUTION_PLANE,
        "source_kingdom": "Land",
        "target_kingdom": "Sea",
        "target_4b": MUSE_4B_TARGET,
        "land_tip": pack["close"],
        "land_i2s_hex": pack["i2s_hex"],
        "governor_state": pack["governor_state"],
        "flags": dict(FLAGS),
        "note": capsule_note,
        "capsule_close": capsule_close,
    }


def selftest() -> Dict[str, Any]:
    c1 = emit_land_shoreline_capsule()
    c2 = emit_land_shoreline_capsule()
    assert c1 == c2 and len(c1["capsule_close"]) == 16
    low = emit_land_shoreline_capsule(bus_voltage_v=45.2, soc_pct=15.0, temp_c=34.0)
    assert low["governor_state"] == "LOW_POWER_SURVIVAL"
    assert low["capsule_close"] != c1["capsule_close"]
    return {
        "ok": True,
        "selftest": "PASS",
        "protocol": PROTOCOL_ID,
        "kingdom": "Land",
        "capsule_close": c1["capsule_close"],
        "low_power_close": low["capsule_close"],
    }


if __name__ == "__main__":
    print(json.dumps(selftest(), indent=2))
