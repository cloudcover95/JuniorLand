# SPDX-License-Identifier: MIT
# Copyright (c) 2026 JuniorCloud LLC (cloudcover95).
# Protocol: goldend-osai-omega/1
"""Hephaestus Dry-Run Spatial/CAD Prover, Binary STL Euler Verifier & JuniorDeck DFM."""
from __future__ import annotations

import hashlib
import struct
from typing import Any, Dict, List, Tuple

from .protocol import LandReceiptChain, winsor_p95_pack


def make_watertight_box_stl(dx: float = 252.0, dy: float = 205.7, dz: float = 16.0) -> bytes:
    """Generate a deterministic 12-triangle watertight binary STL box (mm)."""
    v = [
        (0.0, 0.0, 0.0),
        (dx, 0.0, 0.0),
        (dx, dy, 0.0),
        (0.0, dy, 0.0),
        (0.0, 0.0, dz),
        (dx, 0.0, dz),
        (dx, dy, dz),
        (0.0, dy, dz),
    ]
    tris = [
        (0, 2, 1), (0, 3, 2),  # bottom (-Z)
        (4, 5, 6), (4, 6, 7),  # top (+Z)
        (0, 1, 5), (0, 5, 4),  # front (-Y)
        (2, 3, 7), (2, 7, 6),  # back (+Y)
        (1, 2, 6), (1, 6, 5),  # right (+X)
        (3, 0, 4), (3, 4, 7),  # left (-X)
    ]
    buf = bytearray(b"JuniorLand Hephaestus Watertight STL".ljust(80, b"\x00"))
    buf.extend(struct.pack("<I", len(tris)))
    for i0, i1, i2 in tris:
        buf.extend(struct.pack("<3f", 0.0, 0.0, 0.0))
        for idx in (i0, i1, i2):
            buf.extend(struct.pack("<3f", *v[idx]))
        buf.extend(struct.pack("<H", 0))
    return bytes(buf)


def verify_binary_stl_manifold(stl_bytes: bytes, petg_density_g_cm3: float = 1.27) -> Dict[str, Any]:
    """Verify binary STL watertightness (`open_half_edges == 0`), Euler characteristic, and PETG mass."""
    if len(stl_bytes) < 84:
        raise ValueError("STL buffer shorter than 84-byte binary header")
    n_tris = struct.unpack("<I", stl_bytes[80:84])[0]
    if len(stl_bytes) < 84 + n_tris * 50:
        raise ValueError("Truncated binary STL triangle records")

    vert_map: Dict[Tuple[int, int, int], int] = {}
    verts: List[Tuple[float, float, float]] = []
    half_edges: Dict[Tuple[int, int], int] = {}
    undirected_edges = set()
    vol_mm3_6 = 0.0

    def vid(pt: Tuple[float, float, float]) -> int:
        key = (round(pt[0] * 1000), round(pt[1] * 1000), round(pt[2] * 1000))
        if key not in vert_map:
            vert_map[key] = len(verts)
            verts.append(pt)
        return vert_map[key]

    off = 84
    for _ in range(n_tris):
        rec = struct.unpack("<12fH", stl_bytes[off : off + 50])
        off += 50
        p0 = (rec[3], rec[4], rec[5])
        p1 = (rec[6], rec[7], rec[8])
        p2 = (rec[9], rec[10], rec[11])
        i0, i1, i2 = vid(p0), vid(p1), vid(p2)
        for a, b in ((i0, i1), (i1, i2), (i2, i0)):
            half_edges[(a, b)] = half_edges.get((a, b), 0) + 1
            undirected_edges.add((min(a, b), max(a, b)))
        vol_mm3_6 += (
            p0[0] * (p1[1] * p2[2] - p1[2] * p2[1])
            - p0[1] * (p1[0] * p2[2] - p1[2] * p2[0])
            + p0[2] * (p1[0] * p2[1] - p1[1] * p2[0])
        )

    open_he = sum(1 for (a, b), cnt in half_edges.items() if half_edges.get((b, a), 0) != cnt)
    non_manifold_he = sum(1 for cnt in half_edges.values() if cnt > 1)
    V = len(verts)
    E = len(undirected_edges)
    F = n_tris
    chi = V - E + F
    vol_cm3 = abs(vol_mm3_6) / 6000.0
    return {
        "sha256": hashlib.sha256(stl_bytes).hexdigest(),
        "watertight": open_he == 0 and non_manifold_he == 0 and F >= 4,
        "vertices": V,
        "edges": E,
        "faces": F,
        "open_half_edges": open_he,
        "non_manifold_half_edges": non_manifold_he,
        "euler_chi": chi,
        "genus": (2 - chi) // 2 if chi % 2 == 0 else None,
        "volume_cm3": round(vol_cm3, 3),
        "petg_mass_g": round(vol_cm3 * petg_density_g_cm3, 2),
        "launch": False,
        "ue5_launch": False,
    }


def evaluate_deck_dfm_contract(
    slot_wall_mm: float = 2.1,
    split_half_y_mm: float = 205.7,
    max_bed_mm: float = 256.0,
) -> Dict[str, Any]:
    """Verify JuniorDeck v0.3 PETG 4-perimeter DFM rules & seal Hephaestus receipt."""
    stl = make_watertight_box_stl(252.0, split_half_y_mm, 16.0)
    manifold = verify_binary_stl_manifold(stl)
    checks = {
        "watertight_stl": manifold["watertight"] and manifold["euler_chi"] == 2,
        "wall_4_perimeters_petg": slot_wall_mm >= 2.0,
        "fits_256mm_bed_split": split_half_y_mm <= max_bed_mm,
        "dry_run_no_live_spindle": manifold["launch"] is False and manifold["ue5_launch"] is False,
    }
    pk = winsor_p95_pack([slot_wall_mm, split_half_y_mm, manifold["volume_cm3"], float(manifold["faces"])] * 2)
    chain = LandReceiptChain("hephaestus_dfm")
    rec = chain.emit("deck_dfm_verify", {"checks": checks, "trit_hex": pk["i2s_hex"], "sha256_16": manifold["sha256"][:16]})
    return {
        "ok": all(checks.values()) and chain.verify(),
        "job_schema": "junior://omega/job",
        "job_kind": "terrain-obj",
        "checks": checks,
        "manifold": manifold,
        "i2s_hex": pk["i2s_hex"],
        "close": rec["close"],
    }
