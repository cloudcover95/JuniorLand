# Security Policy (`JuniorLand` · `goldend-osai-omega/1`)

- **Loopback Only:** `127.0.0.1` (`::1` / `localhost`) strictly enforced. Zero wildcard binds, zero container sockets, zero cloud telemetry.
- **Dry-Run CAD & Actuation Safety:** `ue5_launch = False`, `live_cnc_actuation = False`, `hid_on_equity = False`, `model_pull = False`, `rate = 0.05`.
- **Header-Only Kinship (`T67+` `16C1R`):** Skill-pin kinship filters inspect cryptographic headers only (*Never body. Never fetch.*).
- **Tamper-Evident Receipts:** Every mutating tool passes the 6-vote Flagstaff AND gate before sealing `close = sha256(prev || pack || note)[:16]`.
