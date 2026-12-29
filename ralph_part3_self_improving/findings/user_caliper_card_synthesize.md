# Part 3 Self-Improving Ralph — Synthesis (`bright_compass_53`, `SPEC v001`, `caliper_checklist`)

- **Topic / Question:** `user_caliper_card` — Produce a crisp, ultra-practical 1-page printable Caliper & First-Print Checklist Card for Miles covering every physical measurement, `varA/B/C` coupon print sequence, and pass/fail logging protocol currently blocking `UNTESTED → SHIP`.
- **Verdict:** `UPDATED`
- **Usefulness Score (0–5):** `5`
- **Good Finds (`hits`):** `6` (verified all 5 coupon STLs with live `trimesh` geometry checks + CAD source audit, exposing 4 shop-floor coupon traps that would have wasted Miles's first test session!)
- **Clean Printable Copy Saved:** `/home/antigravity/3d-design-p1s/idea-to-print/04_test_print/CALIPER_AND_FIRST_PRINT_CARD.md`

---

# Miles's 1-Page Caliper & First-Print Checklist Card (`UNTESTED → SHIP`)

> **Printer:** Bambu Lab P1S (`0.4 mm` stainless nozzle · Textured PEI washed w/ warm soap & water) · **Date:** `____-__-__` · **Ambient °C:** `____`
> **PLA Chamber Rule:** **Crack door OR prop top glass open (`<35–40 °C`)** — NEVER print PLA sealed! · **Filament:** PLA Orange (`AMS 1`) / PLA White (`AMS 2`) · `215–220 °C` nozzle / `55 °C` bed · **NO Support PLA / NO Grid infill.**

---

## 1. Physical Caliper Fill-In Table (`mm`) — Unblocks All 6 Catalog Designs

| # | Hardware / Item | Unlocks | Exact Measurement Needed | Current CAD Nominal (`mm`) | Measured Value (`mm` / spec) | Pass / Delta Note |
| :-: | :--- | :---: | :--- | :--- | :--- | :--- |
| **1** | **DS3218MG Servo** *(25T metal)* | `#006` | Body `L × W × H` + Ear total `L` + **Ear hole C-to-C `X × Y` & Ø** | Body `40.0×20.0×40.5` *(v4.2 bay `41.0×21.0×41.5`)* · Ear `54.0` *(typ. `49.5×10.0` C-C)* | `____ × ____ × ____` / Ear `____` / Holes `____ × ____` (`Ø____`) | `[ ] Match` `[ ] Patch` |
| **2** | **MG996R Servo** *(metal gear)* | `#006` | Body `L × W × H` + Ear total `L` + **Ear hole C-to-C `X × Y` & Ø** | Body `40.7×19.7×42.9` *(v4.2 bay `42.0×22.0×42.0`)* · Ear `54.0` *(typ. `49.5×10.0` C-C)* | `____ × ____ × ____` / Ear `____` / Holes `____ × ____` (`Ø____`) | `[ ] Match` `[ ] Patch` |
| **3** | **MG90S Micro Servo** *(metal gear)* | `#006` | Body `L × W × H` + Ear total `L` + **Ear hole C-to-C & Ø** | Body `22.8×12.2×28.5` · Ear `32.0` *(typ. `27.5–28.0` C-C, 2 holes)* | `____ × ____ × ____` / Ear `____` / Holes `____` (`Ø____`) | `[ ] Match` `[ ] Patch` |
| **4** | **2S LiPo Pack** *(incl. wire exit)* | `#006` | Pack `L × W × H` *(w/ lead bend)* + Pack weight (`g`) | `v4.2` belly sump `82.0 × 38.0 × 20.0` *(rear slide-in hatch)* | `____ × ____ × ____ mm` / `____ g` *(mAh: `____`)* | `[ ] Fits` `[ ] Resize` |
| **5** | **Spektrum DX8** *(lower grip & port)* | `#001` | **Lower rubber side-grip outer width** + grip thickness/radius + **bottom charge-port offset** (`X` from center, `Y` from rear, plug `Z`) | Inner riser span `118.0` *(outer `154.0`; unused var `cradle_w=162.0`!)* · Felt `1.5` | Width `____` / Grip `____` / Port `X:____ Y:____ Z:____` | `[ ] Match` `[ ] Patch` |
| **6** | **Heli Skid Tube** *(+ optional checker)* | `#005` | **Bare skid tube outer Ø** + skid C-to-C span + liner tape `t` *(optional: LiPo checker `L×W`)* | Bare `Ø8.4` *(`+1.2` liner → `Ø9.6` saddle, `88.0` C-C span)* · Checker `42×26` | Tube `Ø____` / Span `____` / Tape `____` *(Chk `____×____`)* | `[ ] Match` `[ ] Patch` |
| **7** | **Stretch Cloth Sleeve** *(4-way Lycra)* | `#006` | **GSM (`g/m²`)**, relaxed **thickness (`mm`)**, **unstretched Ø (`mm`)**, stretch feel | Tapered neck ribs `Ø64–86` (`R=3–4 mm` smooth crown) | `____ GSM` / `t=____ mm` / `Ø____ mm` / Stretch: `Low/Med/Hi` | `[ ] Smooth` `[ ] Snag` |
| **8** | **Desired `#004` US Ring Size** | `#004` | **Target US size** (`3–16`, `0.25` steps) + caliper finger/ring ID + band width + style/sketch | ASTM: W `4=14.88`, `6=16.51`, `7=17.32` · M `9=18.95`, `10=19.76`, `11=20.57 mm` | US `____` (`ID ____ mm`) / Width `____ mm` / Style: `________` | `[ ] Ready for 4g fit ring` |

---

## 2. Exact First-Print Coupon Sequence (`varA / varB / varC`) — Bambu Lab P1S

**Slice ALL 5 Coupons With:** `0.20 mm` Draft · `2` walls · `10–15% Gyroid` · **0 supports** · Brim off *(all 5 have `1,848–4,416 mm²` flat bed contact!)* · **Total filament: `~87.3 g`** *(`<9%` of 1 spool; print in priority order below or gang on 1 plate).*

| Order | Coupon STL Path (`outputs/...`) | Filament & Est. Mass | BBox (`mm`) | Exact `varA` / `varB` / `varC` Geometry | Physical ID & Dry-Fit Test | Winner (Circle) |
| :-: | :--- | :---: | :---: | :--- | :--- | :---: |
| **1** | `trex_v4_walker/trex_v4_00_coupon_varABC.stl` | **PLA Orange/White** · **`~10.4 g`** | `96×36×18` | Clevis slot `6.40` / `6.60` / `6.80 mm` (`+0.20/0.30/0.40`) · M3 bore `Ø3.50/3.60/3.70` | **NO NOTCHES — Sharpie `A/B/C`!** Narrowest (`6.4 mm`) = `A`; off-center tongue hole points to `C`. Test M3 bolt + free swing. *(Does NOT test servo pockets — calipers required!)* | `A` / `B` / `C` / `FAIL` |
| **2** | `002_rc_crawler_garage/002_garage_coupon_varABC.stl` | **PLA Orange** · **`~16.1 g`** | `96×28×12` | Square post bore `10.40` / `10.60` / `10.80 mm` (`+0.20/0.30/0.40`) · Pin `Ø3.40/3.50/3.60` | **`1 / 2 / 3` front notches.** Measure bore w/ calipers + slip-test M3 screw in horizontal pin hole *(no mating post on plate)*. | `A` / `B` / `C` / `FAIL` |
| **3** | `001_dx8_stand/001_dx8_coupon_varABC.stl` | **PLA Orange** · **`~20.1–20.6 g`** | `108×46×10` | Grip lip offset `0.5` / `1.5` / `2.5 mm` (`19.6/18.8/18.0 mm` slot) + `6.4×4.4` rail slot | **`1 / 2 / 3` rear notches.** Dry-fit against DX8 lower side grip + felt strip. **Tip:** co-print `001_dx8_accent_rails.stl` (`~1.4 g`) to test rail snap! | `A` / `B` / `C` / `FAIL` |
| **4** | `003_techdeck_obstacles/003_techdeck_coupon_varABC.stl` | **PLA White** · **`~15.5 g`** *(15.7 est.)* | `102×30×12` | Key socket `15.90` / `16.00` / `16.20 mm` (`+0.15/0.20/0.30` around `15.6` key) | **`1 / 2 / 3` front notches.** **Tip:** co-print 1 key from `003_dovetail_keys_4x.stl` (`~3.3 g` PLA Orange) to test hand-snug key insertion! | `A` / `B` / `C` / `FAIL` |
| **5** | `005_static_heli_rack/005_heli_coupon_varABC.stl` | **PLA Orange** · **`~25.2 g`** | `96×22×22` | Bare skid-tube saddle `Ø7.6` / `Ø8.4` / `Ø9.2 mm` (`±0.4 mm` steps) | **`1 / 2 / 3` front notches.** Snap heli skid bare AND wrapped w/ felt/TPU liner tape *(full `cradle_pair` adds `+1.2 mm` liner margin)*. | `A` / `B` / `C` / `FAIL` |

*Bonus `#004` Ring Step:* Once Row 8 US size is chosen, print the **`~4 g`** PLA White fit-test ring (`0.12 mm` Fine, `varA/B/C = -0.25 / 0 / +0.25` US size) before exporting metal-casting `.STL/.3MF/.STP`.

---

## 3. Pass / Fail Recording Protocol (Close the Loop into `TRACKER.md`)

1. **Photo Evidence → `reference_inputs/failed_prints/`** *(drop EVERY failed print AND any tight/loose fit test photo!)*
   - **Filename format:** `YYYY-MM-DD_<ID>_<var>_<outcome>.jpg` *(e.g. `2026-12-29_006_varB_pass.jpg`, `2026-12-29_001_varA_tight.jpg`, `2026-12-29_003_varC_loose.jpg`)*.
   - **What to capture in 1 frame:** Coupon + digital caliper screen showing actual mm (or hardware/bolt dry-fit) + close-up of any first-layer elephant foot, stringing, or sag.
2. **Log Winners → `idea-to-print/07_track/TRACKER.md`:**
   - Change `Print Status` from `UNTESTED` to:
     - **`COUPON_PASS (varX, Δ ±0.XX mm)`** → ready to patch CAD & print full plate (`Stage: 06_final_print` if calipers matched, or `05_revise` if calipers differed).
     - **`COUPON_FAIL (see failed_prints/<file>.jpg)`** → move `Stage` to `05_revise`; do NOT print the full model until patched!
   - Never jump straight to `SHIP` until BOTH the coupon winner AND one real full-plate test print pass inspection.
3. **Fast Handoff Back to Studio:** Snap a photo of this filled-in card (drop into `reference_inputs/failed_prints/`) OR reply with your 8 caliper rows + 5 winning letters (`e.g., 006=B, 002=B, 001=B, 003=B, 005=B`) so `worker_ralph` bakes your exact P1S tolerances into every final `.3MF`/`.STL`.

---

## Verification Notes & Friction Caught During Synthesis

- **Live `trimesh` Audit of All 5 Coupon STLs:** All `5/5` are `watertight=True`, `zmin=0.00`, zero-support, with generous flat bed adhesion (`trex_v4`: `3,456 mm²`, `1` shell; `002`: `2,015 mm²`, `3` shells; `001`: `4,416 mm²`, `3` shells; `003`: `1,929 mm²`, `3` shells; `005`: `1,848 mm²`, `3` shells).
- **4 Real Shop-Floor Coupon Traps Caught Before Printing:**
  1. `trex_v4_00_coupon_varABC.stl` has **zero tactile A/B/C notches** (unlike `001`/`002`/`003`/`005`) and tests **clevis/M3 clearances only** (no servo-body pockets!), making Sharpie marking + servo calipers mandatory.
  2. `002_garage_coupon_varABC.stl`, `003_techdeck_coupon_varABC.stl`, and `001_dx8_coupon_varABC.stl` print **female pockets without mating male keys/rails/posts** — co-printing `001_dx8_accent_rails.stl` (`~1.4 g`) and 1 `003` key (`~3.3 g`) avoids a second test run.
  3. `005_heli_coupon_varABC.stl` tests **bare** `Ø7.6/8.4/9.2 mm` saddles while `single_cradle` adds `+1.2 mm` for felt/TPU liner tape (`Ø9.6 mm` at nominal `8.4 mm`).
  4. **Minor metadata/doc friction:** `TRACKER.md` still references `#006 v4.1` (`~529.4 g`) and `#001 v1.2` (`~141 g`) while workspace CAD (`build_trex_v4_walker.py` `v4.2` & `001_dx8_transmitter_stand.scad` `v1.3`) has already been upgraded (`metrics.json` for `001` coupon = `20.1 g` vs `~20.6 g`, `003` coupon = `15.7 g` vs `~15.5 g`, `005` coupon = `25.2 g`).
