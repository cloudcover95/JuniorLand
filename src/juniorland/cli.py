# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""CLI & End-to-End Self-Test for `JuniorLand` (`Touring`)."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any, Dict, List, Optional

from .hephaestus_cad import evaluate_deck_dfm_contract
from .host_envelope import evaluate_bms_thermal_governor, sov_pio_dampen_hid, verify_t67_kinship_header
from .protocol import LAND_LEDGERS, PROTOCOL_ID, RATE, canonical_close
from .touring_sim import DT, FixedLoop, Touring, forward, run_overland_waypoint_mission, steer_from_keys


def selftest() -> Dict[str, Any]:
    # 1. Control law verification: KeyA = +1 yaw = screen-left (-X forward)
    touring = Touring()
    touring.speed = 4.0
    for _ in range(60):
        touring.step(1, steer_from_keys(True, False), DT)
    fx, _, _ = forward(touring.pose.yaw)
    assert touring.pose.yaw > 0.0 and fx < 0.0, (touring.pose.yaw, fx)

    # 2. FixedLoop 0.1s frame cap (5.0s stall -> max 6 ticks)
    assert FixedLoop(Touring()).advance(5.0, 1, 0) == 6

    # 3. Overland Touring waypoint mission + receipt chain verification
    mission = run_overland_waypoint_mission()
    assert mission["ok"] is True and mission["vehicle"] == "Touring" and mission["waypoints_captured"] == 2

    # 4. Hephaestus watertight STL & DFM + BMS governor + T67 16C1R + Sov.PIO
    dfm = evaluate_deck_dfm_contract()
    assert dfm["ok"] is True and dfm["manifold"]["euler_chi"] == 2
    gov_nom = evaluate_bms_thermal_governor()
    gov_low = evaluate_bms_thermal_governor(bus_voltage_v=45.2, soc_pct=15.0, temp_c=34.0)
    assert gov_nom["governor_state"] == "NOMINAL" and gov_low["governor_state"] == "LOW_POWER_SURVIVAL"
    kin = verify_t67_kinship_header("d" * 64)
    assert kin["ok"] is True and kin["fetch"] is False
    pio = sov_pio_dampen_hid([0.05, 0.85, -0.75, 0.0])
    assert pio["trits"] == [0, 1, -1, 0] and pio["i2s_hex"] == "24" and pio["hid_on_equity"] is False

    note = (
        f"receipt: juniorland_cli selftest | vehicle=Touring | ledgers={len(LAND_LEDGERS)} "
        f"| mission_tip={mission['chain_tip']} | dfm={dfm['close']} | rate={RATE}"
    )
    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "kingdom": "Land",
        "vehicle": "Touring",
        "ledgers_registered": len(LAND_LEDGERS),
        "mission_ticks": mission["total_ticks"],
        "mission_tip": mission["chain_tip"],
        "dfm_close": dfm["close"],
        "bms_nominal_close": gov_nom["close"],
        "t67_close": kin["close"],
        "close": canonical_close(mission["chain_tip"], bytes.fromhex(pio["i2s_hex"]), note),
    }


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="JuniorLand — Sovereign Terrestrial Touring Kinematics & Spatial CAD/DFM")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mission", action="store_true")
    ap.add_argument("--dfm", action="store_true")
    args = ap.parse_args(argv)
    if args.mission:
        out: Dict[str, Any] = run_overland_waypoint_mission()
    elif args.dfm:
        out = evaluate_deck_dfm_contract()
    else:
        out = selftest()
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
