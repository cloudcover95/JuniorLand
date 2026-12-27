# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
import unittest

from juniorland.blackbox_mce_bridge import (
    EXECUTION_LAYER,
    VIEWPORT_KEYS,
    audit_dfm_and_governor_blackbox,
    audit_kinematics_blackbox,
    build_goldend_bus_frame,
    evaluate_land_mce_envelope,
    project_land_web3node_viewports,
)


class TestLandBlackBoxMceBridge(unittest.TestCase):
    def test_kinematics_and_dfm_bms_blackbox_audits(self) -> None:
        kin = audit_kinematics_blackbox(max_ticks=60)
        self.assertTrue(kin["ok"])
        self.assertTrue(kin["deterministic"])
        self.assertTrue(kin["tamper_rejected"])
        self.assertEqual(kin["execution_layer"], EXECUTION_LAYER)

        dfm = audit_dfm_and_governor_blackbox()
        self.assertTrue(dfm["ok"])
        self.assertTrue(dfm["deterministic"])
        self.assertTrue(dfm["tamper_rejected"])

    def test_web3node_5viewports_and_goldend_bus_frame(self) -> None:
        vp1 = project_land_web3node_viewports([0.5, -0.5, 0.25, 0.75, -0.1, 0.3, -0.9, 0.2])
        vp2 = project_land_web3node_viewports([0.5, -0.5, 0.25, 0.75, -0.1, 0.3, -0.9, 0.2])
        self.assertEqual(vp1["close"], vp2["close"])
        self.assertEqual(tuple(vp1["viewports"].keys()), VIEWPORT_KEYS)
        self.assertFalse(vp1["mint"])
        self.assertEqual(vp1["junior_svd"], 0)

        frame = build_goldend_bus_frame("touring")
        self.assertEqual(frame["protocol"], "goldend-osai-omega/1")
        self.assertEqual(frame["bind"], "127.0.0.1")
        self.assertFalse(frame["mint"])

    def test_land_mce_envelope_nominal_and_veto(self) -> None:
        nom = evaluate_land_mce_envelope()
        self.assertTrue(nom["ok"])
        bad_host = evaluate_land_mce_envelope(bind_host="10.0.0.1")
        self.assertFalse(bad_host["ok"])
        bad_mint = evaluate_land_mce_envelope(mint=True)
        self.assertFalse(bad_mint["ok"])


if __name__ == "__main__":
    unittest.main()
