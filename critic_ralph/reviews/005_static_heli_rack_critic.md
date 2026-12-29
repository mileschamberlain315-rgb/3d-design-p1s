# Critic Audit — #005 Static RC Aircraft / Heli Bench Cradle (`v1.0`)

- **Lane:** `critic_ralph/` | **Rubric:** `RUBRIC_200_RULES.md` (100 pts) | **Print Status:** `UNTESTED`
- **Verdict:** **`DRAFT` (`55.0 / 100`)** *(safe static-only scope; CAD & STLs not built yet)*

| Section | Score | Evidence |
| :--- | :--- | :--- |
| 1. Originality & Category | 9.0 | Strictly **STATIC ONLY** — zero high-RPM flight-critical rotors (`SHOULD #5`). |
| 2. Buyer Appeal | 7.0 | Practical maintenance cradle for adult RC pilots. |
| 3. Mesh & CAD Integrity | **1.0** | **GAP:** No `.scad`/`.stl` generated yet. |
| 4. P1S Volume & Orient | 7.5 | Fits single P1S plate with 0 supports. |
| 5. Structural & Overhangs | 7.5 | 5 walls (`2.0 mm`), `25% Gyroid`. |
| 6. Tolerances & Fasteners | 5.5 | `±0.4 mm` skid notch coupon planned. |
| 7. Materials & Slicing | 7.5 | PLA Orange + White bench-safe indoor temp. |
| 8. Hardware Fit | 4.0 | **`PENDING CALIPER VERIFICATION`**: exact helicopter skid tube diameter & spacing. |
| 9. Visuals & Docs | 3.0 | Zero renders yet. |
| 10. Tracking & Tests | 3.0 | Tracked; `UNTESTED`. |

## Top 3 Next Fixes (`worker_ralph`)
1. Gather target RC heli/plane skid diameter & stance width.
2. Build parametric `.scad` cradle + `varA`/`varB`/`varC` notch coupon.
3. Add soft felt/TPU liner pocket to avoid scratching anodized skids.


---

## Round 2 Re-Audit (`v1.1` — `76.0 / 100` — Verdict: `REVISE / READY_FOR_COUPON`)
- **Fixes Verified:**
  - Strictly **static bench display only** — zero high-RPM flight-critical rotors!
  - Added **`1.2 mm` TPU/felt liner margin** inside skid saddles to protect anodized skids.
  - Added companion LiPo voltage checker & 3-slot hex-driver dock (`005_lipo_checker_dock.stl`).
  - **3 / 3 STLs verified `watertight=True` & `safe240=True`:**
    - `005_heli_coupon_varABC.stl`: `96.0 × 22.0 × 22.0 mm`, `~25.2 g`
    - `005_heli_cradle_pair.stl`: `132.0 × 70.0 × 56.0 mm`, `~185.6 g`
    - `005_lipo_checker_dock.stl`: `96.0 × 56.0 × 24.0 mm`, `~70.1 g`
- **Honest Print Cap:** Still **`UNTESTED`** physically + `PENDING CALIPER VERIFICATION` on heli skid diameter & LiPo checker pocket.
