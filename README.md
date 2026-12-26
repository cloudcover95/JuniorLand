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
