# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Terrestrial Host Envelope: 48V VE.Direct BMS, 45W Thermal Governor, T67 16C1R & Sov.PIO."""
from __future__ import annotations

from typing import Any, Dict, Optional, Sequence

from .protocol import LandReceiptChain, pack_trits_i2s, winsor_p95_pack


def evaluate_bms_thermal_governor(
    bus_voltage_v: float = 51.4,
    soc_pct: float = 84.0,
    temp_c: float = 29.0,
    load_ratio: float = 0.15,
) -> Dict[str, Any]:
    """Hermetic 45W / 48V off-grid governor state machine."""
    if temp_c >= 84.0 or soc_pct < 20.0 or bus_voltage_v < 46.0:
        state = "LOW_POWER_SURVIVAL"
        max_workers = 1
        cad_allowed = False
    elif temp_c >= 72.0 or soc_pct < 35.0 or load_ratio >= 0.90:
        state = "THERMAL_GUARD"
        max_workers = 2
        cad_allowed = False
    else:
        state = "NOMINAL"
        max_workers = 4
        cad_allowed = True

    pk = winsor_p95_pack([bus_voltage_v / 56.0, soc_pct / 100.0, temp_c / 100.0, load_ratio, float(max_workers) / 4.0, 1.0, -1.0, 0.0])
    chain = LandReceiptChain("envelope_bms")
    rec = chain.emit(
        "bms_governor_eval",
        {
            "state": state,
            "max_workers": max_workers,
            "cad_allowed": cad_allowed,
            "trit_hex": pk["i2s_hex"],
        },
    )
    return {
        "ok": True,
        "governor_state": state,
        "max_workers": max_workers,
        "cad_allowed": cad_allowed,
        "telemetry": {
            "bus_voltage_v": round(bus_voltage_v, 3),
            "soc_pct": round(soc_pct, 2),
            "temp_c": round(temp_c, 2),
            "load_ratio": round(load_ratio, 4),
        },
        "i2s_hex": pk["i2s_hex"],
        "close": rec["close"],
    }


def verify_t67_kinship_header(
    hdr_hex: str,
    degree: int = 16,
    removal: int = 1,
    frame_fields: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """T67 `16C1R` header-only kinship filter (Never body. Never fetch.)."""
    clean = (hdr_hex or "").strip().lower()
    valid_hdr = len(clean) == 64 and all(c in "0123456789abcdef" for c in clean)
    has_body = bool(frame_fields and any(k in frame_fields for k in ("body", "skill_body", "raw_text", "fetch_url")))
    ok = valid_hdr and not has_body and degree == 16 and removal == 1
    chain = LandReceiptChain("kinship_t67")
    trit_hex = pack_trits_i2s([1 if ok else -1, 0, 1 if valid_hdr else -1, 0])
    rec = chain.emit("t67_16c1r_check", {"ok": ok, "hdr_16": clean[:16], "trit_hex": trit_hex})
    return {
        "ok": ok,
        "op": "sixteenth-cousins-once-removed",
        "degree": degree,
        "removal": removal,
        "body_included": has_body,
        "fetch": False,
        "close": rec["close"],
    }


def sov_pio_dampen_hid(raw_deltas: Sequence[float], deadzone: float = 0.2) -> Dict[str, Any]:
    """Sov.PIO deterministic integer/ternary HID kinematic dampener (`hid_on_equity=False`)."""
    trits = [1 if float(d) > deadzone else (-1 if float(d) < -deadzone else 0) for d in raw_deltas]
    hx = pack_trits_i2s(trits) if trits else "00"
    return {
        "ok": True,
        "trits": trits,
        "i2s_hex": hx,
        "active_axes": sum(1 for t in trits if t != 0),
        "hid_on_equity": False,
    }
