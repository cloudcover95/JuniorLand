#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Throughput & Determinism Benchmark for `JuniorLand` (`Touring`)."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from juniorland.hephaestus_cad import evaluate_deck_dfm_contract  # noqa: E402
from juniorland.protocol import PROTOCOL_ID, RATE, canonical_close  # noqa: E402
from juniorland.touring_sim import DT, Touring, run_overland_waypoint_mission  # noqa: E402


def run_bench(steps: int = 200_000) -> Dict[str, Any]:
    t_craft = Touring(grade_enabled=False)
    t0 = time.perf_counter()
    for i in range(steps):
        t_craft.step(1, 1 if (i // 600) % 2 else -1, DT)
    wall = max(time.perf_counter() - t0, 1e-9)

    t_dfm0 = time.perf_counter()
    dfm = evaluate_deck_dfm_contract()
    dfm_ms = (time.perf_counter() - t_dfm0) * 1000.0
    mission = run_overland_waypoint_mission()
    assert dfm["ok"] and mission["ok"]

    steps_per_s = int(steps / wall)
    note = f"receipt: bench_juniorland vehicle=Touring steps={steps} steps_s={steps_per_s} dfm_ms={dfm_ms:.3f} rate={RATE}"
    return {
        "protocol": PROTOCOL_ID,
        "selftest": "PASS",
        "kingdom": "Land",
        "vehicle": "Touring",
        "touring_steps": steps,
        "touring_wall_s": round(wall, 4),
        "touring_steps_per_s": steps_per_s,
        "sim_seconds_per_wall_s": round((steps * DT) / wall, 1),
        "stl_dfm_verify_ms": round(dfm_ms, 3),
        "mission_ticks": mission["total_ticks"],
        "mission_tip": mission["chain_tip"],
        "close": canonical_close(mission["chain_tip"], bytes.fromhex(dfm["i2s_hex"]), note),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Benchmark JuniorLand Touring kinematics & STL DFM")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--steps", type=int, default=200_000)
    args = ap.parse_args(argv)
    n = 50_000 if args.selftest else args.steps
    print(json.dumps(run_bench(steps=n), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
