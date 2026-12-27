# SPDX-License-Identifier: MIT
# Protocol: goldend-osai-omega/1
from __future__ import annotations

import unittest

from juniorland.muse_land_bridge import (
    LAND_RUNTIME_BRIDGE,
    LAND_SIBLING_SLOTS,
    build_land_4b_feature_pack,
    emit_land_shoreline_capsule,
    selftest,
)
from juniorland.protocol import PROTOCOL_ID, RATE


class TestMuseLandBridge(unittest.TestCase):
    def test_feature_pack_deterministic_and_honest(self) -> None:
        a = build_land_4b_feature_pack()
        b = build_land_4b_feature_pack()
        self.assertEqual(a["close"], b["close"])
        self.assertEqual(a["protocol"], PROTOCOL_ID)
        self.assertEqual(a["rate"], RATE)
        self.assertEqual(a["bind_host"], "127.0.0.1")
        self.assertEqual(a["execution_plane"], "user-space")
        self.assertFalse(LAND_RUNTIME_BRIDGE["watts_measured"])
        self.assertEqual(len(LAND_SIBLING_SLOTS), 3)

    def test_shoreline_capsule_and_low_power_divergence(self) -> None:
        nom = emit_land_shoreline_capsule()
        low = emit_land_shoreline_capsule(bus_voltage_v=45.2, soc_pct=15.0, temp_c=34.0)
        self.assertEqual(nom["source_kingdom"], "Land")
        self.assertEqual(nom["target_kingdom"], "Sea")
        self.assertEqual(low["governor_state"], "LOW_POWER_SURVIVAL")
        self.assertNotEqual(nom["capsule_close"], low["capsule_close"])

    def test_selftest(self) -> None:
        res = selftest()
        self.assertTrue(res["ok"])
        self.assertEqual(res["selftest"], "PASS")


if __name__ == "__main__":
    unittest.main()
