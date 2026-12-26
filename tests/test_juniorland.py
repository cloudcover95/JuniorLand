# SPDX-License-Identifier: MIT
"""Unit tests for `JuniorLand` `Touring` kinematics, CAD/DFM, BMS envelope, T67 kinship, and MCP."""
from __future__ import annotations

import copy
import unittest

from juniorland.hephaestus_cad import evaluate_deck_dfm_contract
from juniorland.host_envelope import evaluate_bms_thermal_governor, verify_t67_kinship_header
from juniorland.mcp_stdio import selftest as mcp_selftest
from juniorland.protocol import LandReceiptChain, pack_trits_i2s
from juniorland.touring_sim import DT, Pose, Touring, forward, heading_steer, run_overland_waypoint_mission, steer_from_keys


class TestJuniorLand(unittest.TestCase):
    def test_controls_law_forward_and_reverse(self) -> None:
        t = Touring()
        t.speed = 4.0
        for _ in range(60):
            t.step(1, steer_from_keys(True, False), DT)
        self.assertGreater(t.pose.yaw, 0.0)
        self.assertLess(forward(t.pose.yaw)[0], 0.0)

        rev = Touring()
        rev.speed = -2.0
        for _ in range(60):
            rev.step(-1, steer_from_keys(True, False), DT)
        self.assertLess(rev.pose.yaw, 0.0)

        self.assertEqual(heading_steer(Pose(), (-10.0, -10.0)), 1)
        self.assertEqual(heading_steer(Pose(), (10.0, -10.0)), -1)

    def test_lidar_ttc_emergency_brake(self) -> None:
        t = Touring()
        t.speed = 6.0
        t.step(1, 0, DT, obstacle_distance_m=2.0)
        self.assertLess(t.speed, 6.0)

    def test_mission_determinism_and_tamper_veto(self) -> None:
        m1 = run_overland_waypoint_mission()
        m2 = run_overland_waypoint_mission()
        self.assertEqual(m1["chain_tip"], m2["chain_tip"])
        self.assertEqual(m1["vehicle"], "Touring")
        self.assertTrue(m1["ok"])

        chain = LandReceiptChain("chronos_land")
        chain.emit("tick", {"seq": 1, "trit_hex": pack_trits_i2s([1, 1])})
        self.assertTrue(chain.verify())
        bad = copy.deepcopy(chain)
        bad.entries[0]["data"]["seq"] = 99
        self.assertFalse(bad.verify())

    def test_dfm_bms_t67_and_mcp(self) -> None:
        self.assertTrue(evaluate_deck_dfm_contract()["ok"])
        self.assertFalse(evaluate_deck_dfm_contract(slot_wall_mm=0.9)["ok"])
        self.assertEqual(evaluate_bms_thermal_governor(temp_c=76.0)["governor_state"], "THERMAL_GUARD")
        self.assertFalse(verify_t67_kinship_header("e" * 64, frame_fields={"body": "leak"})["ok"])
        self.assertEqual(mcp_selftest()["selftest"], "PASS")


if __name__ == "__main__":
    unittest.main()
