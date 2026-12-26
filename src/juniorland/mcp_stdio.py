# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""JSON-RPC 2.0 MCP Stdio Tool Server for `JuniorLand` (`Touring` & `piece:land-nav`)."""
from __future__ import annotations

import json
import sys
from typing import Any, Dict, List, Optional

from .hephaestus_cad import evaluate_deck_dfm_contract
from .host_envelope import evaluate_bms_thermal_governor, verify_t67_kinship_header
from .protocol import PROTOCOL_ID, RATE, LandReceiptChain, pack_trits_i2s
from .touring_sim import DT, Touring, run_overland_waypoint_mission

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "land_move",
        "description": "Step Touring craft N fixed 1/60s ticks with trit throttle/steer (+1=A=left) and emit Gaia receipt.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "throttle": {"type": "integer", "enum": [-1, 0, 1]},
                "steer": {"type": "integer", "enum": [-1, 0, 1]},
                "ticks": {"type": "integer", "minimum": 1, "maximum": 3600},
            },
        },
    },
    {
        "name": "land_get_pose",
        "description": "Read current Touring pose and speed.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "land_waypoint_mission",
        "description": "Run deterministic overland Touring multi-waypoint shoreline mission (`piece:land-nav`).",
        "inputSchema": {"type": "object", "properties": {"grade_enabled": {"type": "boolean"}}},
    },
    {
        "name": "land_cad_dfm_verify",
        "description": "Verify watertight binary STL Euler manifold & JuniorDeck PETG DFM (`launch=False`).",
        "inputSchema": {"type": "object", "properties": {"slot_wall_mm": {"type": "number"}}},
    },
    {
        "name": "land_bms_governor",
        "description": "Evaluate 48V VE.Direct BMS & 45W thermal duty envelope.",
        "inputSchema": {
            "type": "object",
            "properties": {"bus_voltage_v": {"type": "number"}, "soc_pct": {"type": "number"}, "temp_c": {"type": "number"}},
        },
    },
    {
        "name": "land_t67_kinship",
        "description": "Verify T67 16C1R header-only skill-pin kinship (Never body. Never fetch.).",
        "inputSchema": {"type": "object", "properties": {"hdr_hex": {"type": "string"}}},
    },
]


class JuniorLandMCPServer:
    def __init__(self) -> None:
        self.touring = Touring()
        self.receipts = LandReceiptChain("gaia_terrain")

    def dispatch(self, name: str, args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        a = dict(args or {})
        name_norm = name.replace(".", "_")
        if name_norm in ("land_move", "touring_move"):
            th = int(a.get("throttle", 1))
            st = int(a.get("steer", 0))
            ticks = int(a.get("ticks", 60))
            if not (1 <= ticks <= 3600):
                raise ValueError("ticks must be in 1..3600")
            for _ in range(ticks):
                self.touring.step(th, st, DT)
            data = {
                "vehicle": "Touring",
                "throttle": th,
                "steer": st,
                "pose": self.touring.pose.as_dict(),
                "speed": round(self.touring.speed, 6),
                "trit_hex": pack_trits_i2s([th, st]),
            }
            r = self.receipts.emit("land_move", data)
            return {**data, "receipt": r["close"]}
        if name_norm in ("land_get_pose", "touring_get_pose"):
            return {"vehicle": "Touring", "pose": self.touring.pose.as_dict(), "speed": round(self.touring.speed, 6), "tip": self.receipts.tip}
        if name_norm == "land_waypoint_mission":
            return run_overland_waypoint_mission(grade_enabled=bool(a.get("grade_enabled", True)))
        if name_norm == "land_cad_dfm_verify":
            return evaluate_deck_dfm_contract(slot_wall_mm=float(a.get("slot_wall_mm", 2.1)))
        if name_norm == "land_bms_governor":
            return evaluate_bms_thermal_governor(
                bus_voltage_v=float(a.get("bus_voltage_v", 51.4)),
                soc_pct=float(a.get("soc_pct", 84.0)),
                temp_c=float(a.get("temp_c", 29.0)),
            )
        if name_norm == "land_t67_kinship":
            return verify_t67_kinship_header(str(a.get("hdr_hex") or ("c" * 64)))
        raise ValueError(f"Unknown JuniorLand tool: {name}")

    def handle_rpc(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        method = msg.get("method", "")
        req_id = msg.get("id")
        if method.startswith("notifications/"):
            return None
        try:
            if method == "initialize":
                res: Dict[str, Any] = {
                    "protocolVersion": "2024-11-05",
                    "capabilities": {"tools": {}},
                    "serverInfo": {"name": "juniorland-mcp", "version": "0.1.1", "protocol": PROTOCOL_ID, "rate": RATE},
                }
            elif method == "tools/list":
                res = {"tools": TOOLS}
            elif method == "tools/call":
                p = msg.get("params") or {}
                out = self.dispatch(str(p.get("name", "")), p.get("arguments"))
                res = {"content": [{"type": "text", "text": json.dumps(out, sort_keys=True)}], "isError": False}
            else:
                return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Unknown method {method}"}}
            return {"jsonrpc": "2.0", "id": req_id, "result": res}
        except Exception as exc:
            return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True}}


def selftest() -> Dict[str, Any]:
    srv = JuniorLandMCPServer()
    r_list = srv.handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert r_list and len(r_list["result"]["tools"]) == 6
    r_mv = srv.handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "land_move", "arguments": {"throttle": 1, "steer": 1, "ticks": 60}}})
    assert r_mv and r_mv["result"]["isError"] is False
    mv_data = json.loads(r_mv["result"]["content"][0]["text"])
    assert mv_data["vehicle"] == "Touring" and mv_data["pose"]["yaw"] > 0 and mv_data["trit_hex"] == "05"
    assert srv.receipts.verify() is True
    return {"protocol": PROTOCOL_ID, "selftest": "PASS", "vehicle": "Touring", "tools_verified": 6, "tip": srv.receipts.tip}


def main(argv: Optional[List[str]] = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if "--selftest" in args:
        print(json.dumps(selftest(), indent=2))
        return 0
    srv = JuniorLandMCPServer()
    for raw in sys.stdin:
        if raw.strip():
            resp = srv.handle_rpc(json.loads(raw))
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
