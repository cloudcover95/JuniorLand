---

### B. `# JuniorLand/README.md`

```markdown
# JuniorLand

**Sovereign Land-Domain Touring Kinematics, Hephaestus STL/DFM & 48V/45W Host Envelope**  
Part of the [JuniorCloud LLC (`cloudcover95`)](https://github.com/cloudcover95) federation under umbrella hub [`JuniorHome`](https://github.com/cloudcover95/JuniorHome).

[![Protocol](https://img.shields.io/badge/protocol-goldend--osai--omega%2F1-8b1d3b.svg)](#protocol-invariants)
[![License: MIT](https://img.shields.io/badge/License-MIT-d4af37.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11%2B%20stdlib-2b6cb0.svg)](#quickstart)
[![MCP](https://img.shields.io/badge/MCP-6--tool%20stdio%20%7C%20127.0.0.1-1f8b4c.svg)](#architecture)
[![Envelope](https://img.shields.io/badge/envelope-48V%20BMS%20%7C%20%3C%3D45W-c05621.svg)](#protocol-invariants)

> **Tags:** `proto:goldend-osai-omega-1` · `math:winsor-p95-trit-i2s` · `tier:t0-stdlib` · `net:loopback-127-0-0-1` · `mesh:gaia-jsonl` · `pq:hashlib-now-mlkem-false` · `domain:land-hephaestus`

---

## Overview

`JuniorLand` implements the **Land** half of the `JuniorHome` Land × Sea federation. Built in pure Python stdlib (`T0`) for `<45 W` Apple Silicon and Linux 6.18 edge nodes, it unifies deterministic `1/60 s` `Touring` overland kinematics with LiDAR Time-to-Collision (TTC) emergency braking, watertight binary STL Euler-Poincaré manifold + `JuniorDeck` PETG DFM verification, 48V BMS / 45W thermal governance, `T67` `16C1R` header-only kinship filtering, and `Sov.PIO` input dampening across 9 Land Gaia ledgers.

---

## Architecture

```mermaid
graph LR
    subgraph Land["JuniorLand (Land Domain · 9 Gaia Ledgers)"]
        TS["touring_sim.py<br/>1/60 Touring Kinematics<br/>KeyA=+1 Yaw · LiDAR TTC Brake"]
        HC["hephaestus_cad.py<br/>Watertight STL Euler-Poincaré<br/>JuniorDeck 4-Perim PETG DFM"]
        HE["host_envelope.py<br/>48V BMS / 45W Governor<br/>T67 16C1R Kinship · Sov.PIO"]
        MCP["mcp_stdio.py & cli.py<br/>6-Tool Loopback MCP"]
    end

    SHIM["rover_sim.py<br/>(Additive Re-Export Shim)"] -.-> TS
    TS <-->|"VersusShorelineMatch<br/>coord_handoff (484 ticks)"| JS["JuniorSea (SeaCraft)"]
    TS --> MCP
    HC --> MCP
    HE --> MCP
    MCP -->|"LandxSea MCE Bridge<br/>127.0.0.1"| JH["JuniorHome<br/>GoldendComputeBus & Rail #13"]
Core ModulesPathResponsibilityLocked Boundarysrc/juniorland/touring_sim.pyDeterministic 1/60 s Touring terrain-grade kinematics, KeyA=+1 screen-left yaw law, LiDAR TTC emergency brake guard, overland shoreline mission runnerPure stdlib T0; launch=falsesrc/juniorland/rover_sim.pyAdditive backward-compatibility re-export shim pointing to touring_sim.pyZero deletions; landrover_hits = 0src/juniorland/hephaestus_cad.pyWatertight binary STL Euler-Poincaré manifold prover (0 open half-edges) & JuniorDeck 4-perimeter PETG DFM checkerHeadless; ue5_launch=falsesrc/juniorland/host_envelope.py48V BMS / 45W thermal duty governor, T67 sixteenth-cousins-once-removed header-only kinship (Never body. Never fetch.), Sov.PIO kinematic dampenerfetch=false, hid_on_equity=false, vmlinuz=false, iso=falsesrc/juniorland/cli.py & mcp_stdio.pyCLI runner + 6-tool JSON-RPC MCP stdio serverStrictly 127.0.0.1 / stdio9 Land Gaia LedgersPartitions receipts across the 9 canonical Land ledgers (Chronos, Mnemosyne, Themis, Hephaestus, Gaia, Envelope).Verified Test & Benchmark Data (Apple Silicon M4 Air)All figures are observed wall-clock measurements ($0/mo local-first, zero synthetic multipliers):CommitSuite / OperationTierObserved ResultCanonical Closeaa22353make gate + Touring 1/60 steppingT0 Python 3.15 stdlib2,233,276 steps/s (37,221.3x real-time, PASS)9331cd1343770a3a0a116f5Overland kinematics baseline vs Muse x86T0 Python 3.15 stdlib2,295,296 steps/s (7.75x Muse x86)b8718a5f9b90c55e0a116f5Watertight STL Euler-Poincaré + JuniorDeck DFMT0 Python 3.15 stdlib0.306 ms (0 open half-edges)b8718a5f9b90c55eaa22353Shoreline overland leg (VersusShorelineMatch)coord_handoff proof484 ticks (JuniorHome Rail #13: 9f3c0558c962a813)9331cd1343770a3aaa22353MCP stdio contract + hygiene audit6 tools6/6 tools PASS · landrover_hits = 09331cd1343770a3aProtocol InvariantsProtocol: goldend-osai-omega/1 · Network: 127.0.0.1 / stdio only (0.0.0.0 rejected, socket=false)Land Locks: launch=false, ue5_launch=false, vmlinuz=false, iso=false, JUNIOR_SVD=0Kinship & Storage: T67 16C1R header-only (fetch=false, download=false), .jsonl receipts (parquet=false), ml_kem=false in goldens, model_pull=falseGit Hygiene: Additive-only evolution (shims preserved, no destructive rewrites).QuickstartBashgit clone [https://github.com/cloudcover95/JuniorLand.git](https://github.com/cloudcover95/JuniorLand.git)
cd JuniorLand
make gate
python3 benchmarks/bench_juniorland.py
Roadmap[x] v0.1 (0a116f5): Overland 1/60 kinematics, LiDAR TTC guard, watertight STL Euler-Poincaré + JuniorDeck PETG DFM prover, 48V/45W host envelope, T67 16C1R, Sov.PIO, 9 Land ledgers, 6-tool MCP.[x] v0.2 (aa22353): Trademark-clean Touring canonicalization (touring_sim.py + additive rover_sim.py shim) and JuniorHome Engine Rail #13 + Equal-Swarm coordinator wiring.[ ] v0.3 — Pin-Driven Registry & JuniorEngrTools Truss FEA Bridge: Add .trit/pin_core.toml for live JuniorHome registry activation and couple hephaestus_cad.py with analytical 2D truss $AE/L$ stiffness + Elegoo Mars 5 MSLA DFM + JuniorDeck analog_ok() (±5 V CV, 2 Vpp, 10 kΩ, 48 kHz) gates.[ ] v0.4 — Thermal Guard Shedding Telemetry: Stream real-time THERMAL_GUARD ($\ge 72\,^\circ\text{C}$) CAD-shedding state directly into JuniorHome GoldendComputeBus and Temporal WAL workflows.[ ] v0.5 — JuniorGOOS Linux 6.18 ARM64 SBC Packaging: Validate Touring + hephaestus_cad standalone execution on arm64_rpi5 and arm64_asahi_m4 images.

# JuniorLand (`goldend-osai-omega/1`)

**Sovereign Terrestrial `Touring` Kinematics, Spatial CAD/DFM, 45W Off-Grid Host Envelope & 9-Ledger Land Domain.**

`JuniorLand` is the open-source terrestrial domain package of the JuniorCloud sovereign local-first ecosystem (`JuniorHome` × `goldend` × `JuniorLand` × `JuniorSea`). Built on zero external Python dependencies (`Python 3.9–3.15` stdlib, `127.0.0.1` loopback only, `rate = 0.05`).

## Core Capabilities

1. **Deterministic `1/60` Terrestrial `Touring` Kinematics (`juniorland.touring_sim`):**
   - Canonical yaw-rate controls law (`yaw = 0` faces `-Z`, `+yaw` CCW about `+Y`, `KeyA -> steer = +1` yaws nose screen-left in forward and reverse; never strafe).
   - Smooth ridge terrain grade resistance, LiDAR Time-to-Collision (`TTC`) emergency trit brake guard, `FixedLoop` `0.1 s` delta-cap accumulator, and overland multi-waypoint shoreline mission (`piece:land-nav`).
2. **Hephaestus Dry-Run Spatial CAD & `JuniorDeck` DFM (`juniorland.hephaestus_cad`):**
   - Pure-stdlib binary STL watertightness & Euler-Poincaré manifold prover (`V - E + F = 2 - 2g`, `open_half_edges == 0`, signed volume & PETG `1.27 g/cm³` mass) + `>= 2.0 mm` 4-perimeter PETG wall & `256 × 256 mm` split-bed DFM verification (`launch = False`, `ue5_launch = False`).
3. **45 W Thermal / 48 V BMS Envelope, `T67` `16C1R` Kinship & `Sov.PIO` (`juniorland.host_envelope`):**
   - Hermetic 48 V VE.Direct BMS & thermal duty governor (`NOMINAL` -> `THERMAL_GUARD` -> `LOW_POWER_SURVIVAL`), `T67` `16C1R` header-only kinship filter (*Never body. Never fetch.*), and `Sov.PIO` deterministic HID dampener (`hid_on_equity = False`).
4. **9 Land Gaia Ledgers & MCP Stdio Server (`juniorland.mcp_stdio`):**
   - `chronos_land`, `mnemosyne_land`, `themis_land`, `hephaestus_cad`, `hephaestus_dfm`, `gaia_terrain`, `envelope_thermal`, `envelope_bms`, `kinship_t67` — every mutating call passes the 6-vote Flagstaff AND gate and emits `close = sha256(prev || pack || note)[:16]`.

## Quickstart

```bash
make gate     # Run CLI selftest, MCP stdio selftest, unit tests, and benchmark gate
make bench    # Measure 200,000-step Touring throughput and binary STL Euler prover latency
```

## License

MIT License — Copyright (c) 2026 JuniorCloud LLC (`cloudcover95`).
