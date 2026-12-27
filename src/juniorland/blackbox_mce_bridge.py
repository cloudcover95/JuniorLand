# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Black-box kinematics/DFM/governor audit hooks, goldend/MCE bridge & Web3Node math for `JuniorLand`.

Execution layer: pure user-space (127.0.0.1 loopback only; no hardware actuation, mint=false).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from .hephaestus_cad import evaluate_deck_dfm_contract, make_watertight_box_stl, verify_binary_stl_manifold
from .host_envelope import evaluate_bms_thermal_governor, verify_t67_kinship_header
from .protocol import LAND_LEDGERS, PROTOCOL_ID, RATE, LandReceiptChain, pack_trits_i2s, winsor_p95_pack
from .touring_sim import run_overland_waypoint_mission

EXECUTION_LAYER = "user-space"
BIND_HOST = "127.0.0.1"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})
VIEWPORT_KEYS: Tuple[str, ...] = ("rotations", "state", "phase", "integrity", "match")
PHI = (1.0 + math.sqrt(5.0)) / 2.0
JUNIOR_SVD = 0


def _canonical_digest(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def padic_distance(a: int, b: int, p: int = 3) -> float:
    diff = abs(int(a) - int(b))
    if diff == 0:
        return 0.0
    v = 0
    while diff % p == 0:
        diff //= p
        v += 1
    return round(float(p) ** (-v), 8)


def log_phi_spectral_windows(vec: Sequence[float]) -> Dict[str, float]:
    n = len(vec) or 1
    bands: Dict[str, float] = {}
    for band_name, freqs in (("low_band", (1, 2)), ("mid_band", (3, 5)), ("high_band", (8, 13))):
        energy = 0.0
        for k in freqs:
            re_acc = sum(float(vec[i]) * math.cos(2.0 * math.pi * k * i / n) for i in range(n))
            im_acc = sum(float(vec[i]) * math.sin(2.0 * math.pi * k * i / n) for i in range(n))
            energy += math.sqrt(re_acc * re_acc + im_acc * im_acc) / n
        bands[band_name] = round(energy / len(freqs), 6)
    return bands


def _run_blackbox(name: str, fn: Callable[[Any], Any], nominal: Any, tampered: Any) -> Dict[str, Any]:
    out_a = fn(nominal)
    out_b = fn(nominal)
    out_t = fn(tampered)
    da = _canonical_digest(out_a)
    db = _canonical_digest(out_b)
    dt = _canonical_digest(out_t)
    det = da == db
    tamper_veto = dt != da
    chain = LandReceiptChain("themis_land")
    rec = chain.emit("blackbox_audit", {"name": name, "det": det, "tamper_veto": tamper_veto, "digest": da[:16]})
    return {
        "name": name,
        "ok": det and tamper_veto,
        "deterministic": det,
        "tamper_rejected": tamper_veto,
        "digest": da,
        "tampered_digest": dt,
        "close": rec["close"],
        "execution_layer": EXECUTION_LAYER,
        "protocol": PROTOCOL_ID,
    }


def audit_kinematics_blackbox(max_ticks: int = 120) -> Dict[str, Any]:
    """Black-box determinism and tamper-sensitivity audit for 1/60s Touring overland kinematics."""
    def _mission(waypoints: Sequence[Tuple[float, float]]) -> Dict[str, Any]:
        res = run_overland_waypoint_mission(waypoints=list(waypoints), max_ticks=max_ticks)
        return {k: v for k, v in res.items() if k != "elapsed_ms"}

    nominal_wp = [(0.0, -12.0), (8.0, -24.0)]
    tampered_wp = [(6.0, -12.0), (8.0, -24.0)]
    return _run_blackbox("touring_kinematics", _mission, nominal_wp, tampered_wp)


def audit_dfm_and_governor_blackbox() -> Dict[str, Any]:
    """Black-box audit of binary STL Euler DFM prover, 48V/45W BMS governor & T67 kinship filter."""
    def _eval(params: Dict[str, Any]) -> Dict[str, Any]:
        stl = make_watertight_box_stl(dx=params["dx"], dy=205.7, dz=16.0)
        mesh = verify_binary_stl_manifold(stl)
        dfm = evaluate_deck_dfm_contract()
        gov = evaluate_bms_thermal_governor(
            bus_voltage_v=params["v"],
            soc_pct=params["soc"],
            temp_c=params["temp"],
            load_ratio=params["load"],
        )
        hdr = hashlib.sha256(b"juniorland_t67_header").hexdigest()
        t67 = verify_t67_kinship_header(hdr, frame_fields=params.get("frame_fields"))
        return {
            "mesh_watertight": mesh.get("watertight", mesh.get("ok")),
            "dfm_ok": dfm.get("ok"),
            "gov_state": gov.get("governor_state"),
            "max_workers": gov.get("max_workers"),
            "t67_ok": t67.get("ok"),
        }

    nominal = {"dx": 252.0, "v": 50.4, "soc": 82.0, "temp": 48.0, "load": 0.35, "frame_fields": {}}
    tampered = {"dx": 252.0, "v": 44.0, "soc": 12.0, "temp": 88.0, "load": 0.95, "frame_fields": {"body": "forbidden"}}
    return _run_blackbox("dfm_bms_t67", _eval, nominal, tampered)


def project_land_web3node_viewports(telemetry_vec: Sequence[float]) -> Dict[str, Any]:
    """Project Land telemetry into the 5 canonical Web3Node I2_S viewports (JUNIOR_SVD=0, mint=False)."""
    base = [float(x) for x in telemetry_vec] or [math.sin((i + 1) * PHI) for i in range(32)]
    while len(base) < 32:
        base.append(math.sin((len(base) + 1) * PHI))
    base = base[:32]
    vp_inputs = {
        "rotations": [base[i] * math.cos((i + 1) * math.pi / 16.0) for i in range(32)],
        "state": base,
        "phase": [base[(i + 3) % 32] - base[i] / PHI for i in range(32)],
        "integrity": [abs(v) - 0.5 for v in base],
        "match": [base[i] * base[31 - i] for i in range(32)],
    }
    viewports: Dict[str, str] = {}
    fp_vals: List[int] = []
    for key in VIEWPORT_KEYS:
        pk = winsor_p95_pack(vp_inputs[key])
        viewports[key] = pk["i2s_hex"]
        fp_vals.append(sum((t + 1) * (3 ** (i % 5)) for i, t in enumerate(pk["trits"][:8])))
    p3_dist = padic_distance(fp_vals[0], fp_vals[1], p=3)
    bands = log_phi_spectral_windows(base)
    chain = LandReceiptChain("gaia_terrain")
    rec = chain.emit("web3node_5vp", {"viewports": viewports, "p3": p3_dist})
    return {
        "ok": True,
        "protocol": PROTOCOL_ID,
        "execution_layer": EXECUTION_LAYER,
        "junior_svd": JUNIOR_SVD,
        "paper_only": True,
        "mint": False,
        "padic_p3_distance": p3_dist,
        "log_phi_spectral_windows": bands,
        "viewports": viewports,
        "close": rec["close"],
    }


def build_goldend_bus_frame(domain: str = "touring", payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Build a goldend-osai-omega/1 cross-domain bus frame for JuniorLand -> goldend/JuniorHome."""
    body = payload or {"domain": domain, "ledgers": len(LAND_LEDGERS)}
    pk = winsor_p95_pack([float(len(json.dumps(body, sort_keys=True)) % 17) / 17.0, 0.5, -0.5, 0.0, 1.0, -1.0, 0.25, -0.25])
    chain = LandReceiptChain("chronos_land")
    rec = chain.emit("goldend_bus_frame", {"domain": domain, "i2s_hex": pk["i2s_hex"]})
    return {
        "protocol": PROTOCOL_ID,
        "wire": "junior://osai/golden",
        "job_kind": "sim",
        "domain": domain,
        "rate": RATE,
        "bind": BIND_HOST,
        "mint": False,
        "socket": False,
        "model_pull": False,
        "execution_layer": EXECUTION_LAYER,
        "i2s_hex": pk["i2s_hex"],
        "payload": body,
        "close": rec["close"],
    }


def evaluate_land_mce_envelope(bind_host: str = BIND_HOST, mint: bool = False) -> Dict[str, Any]:
    """Evaluate JuniorMCE (Mesh x Compute x Envelope) for JuniorLand."""
    bb_kin = audit_kinematics_blackbox(max_ticks=60)
    bb_dfm = audit_dfm_and_governor_blackbox()
    vp = project_land_web3node_viewports([0.4, -0.2, 0.9, 0.1, -0.8, 0.3, 0.5, -0.4])
    frame = build_goldend_bus_frame("touring", {"vp_close": vp["close"]})
    loopback_ok = (bind_host or "").strip().lower() in LOOPBACK_HOSTS
    mesh_ok = bool(frame["close"]) and len(LAND_LEDGERS) == 9
    compute_ok = bool(bb_kin["ok"] and bb_dfm["ok"]) and JUNIOR_SVD == 0
    envelope_ok = loopback_ok and (mint is False)
    ok = mesh_ok and compute_ok and envelope_ok
    chain = LandReceiptChain("themis_land")
    rec = chain.emit("land_mce_eval", {"ok": ok, "vp": vp["close"], "frame": frame["close"]})
    return {
        "ok": ok,
        "protocol": PROTOCOL_ID,
        "execution_layer": EXECUTION_LAYER,
        "bind": bind_host,
        "rate": RATE,
        "mesh": {"ok": mesh_ok, "land_ledgers": len(LAND_LEDGERS), "bus_close": frame["close"]},
        "compute": {"ok": compute_ok, "kinematics_ok": bb_kin["ok"], "dfm_bms_ok": bb_dfm["ok"], "junior_svd": JUNIOR_SVD},
        "envelope": {"ok": envelope_ok, "loopback_ok": loopback_ok, "mint": mint},
        "close": rec["close"],
    }


def _selftest() -> int:
    res = evaluate_land_mce_envelope()
    print(json.dumps({"ok": res["ok"], "execution_layer": EXECUTION_LAYER, "close": res["close"]}, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="JuniorLand black-box, goldend/MCE & Web3Node verifier")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    sys.exit(_selftest() if args.selftest else 0)
