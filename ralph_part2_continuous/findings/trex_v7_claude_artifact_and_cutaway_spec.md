# T-Rex `v7.0` — Exact `"How T. rex walked"` Biomechanics + Cutaway Engineering Spec

**Sources Verified Directly:**
1. User's signed-in Claude artifact **`"How T. rex walked"`** (`t-rex-walk-explained/index.html`, 10 peer-reviewed sources incl. van Bijlert 2021, Hutchinson 2004/2005/2011, Sellers 2017, Bishop 2021, Boeye 2026)
2. User's 2 uploaded cutaway diagrams: [`product_studio/uploads/trex_cutaway_body_ref.jpg`](../../product_studio/uploads/trex_cutaway_body_ref.jpg) & [`trex_cutaway_leg_ref.jpg`](../../product_studio/uploads/trex_cutaway_leg_ref.jpg)
3. User's Google Drive **`dino_kimchi`** video (`00:00–00:18`) & 4 walking frames (`IMG_5560.png`–`IMG_5563.png`)

---

## 1. Exact Real *T. rex* Bone-Movement Numbers (Verbatim from Artifact)

| Constant / Spline | Exact Real *T. rex* Value | Role in `v7.0` |
| :--- | :--- | :--- |
| **Leg ratios (`TH : SH : MT : TL`)** | **`1.13 : 1.26 : 0.70 : 0.58`** | Raised-heel Z-leg proportions |
| **Duty factor (`DUTY`)** | **`0.65`** (`~30%` double-support overlap) | Heavy, steady walk — 0 airborne frames |
| **Preferred speed / cadence** | `1.3 m/s` (`2.9 mph`), stride `3.88 m`, cycle `3.03 s` (`~0.33 Hz` full-size; scales to `0.75 Hz` desktop) | Uncanny heavy predatory stride |
| **Hip vertical bob** | `hipY = 2.8 - 0.025 * cos(4π * (p - 0.075))` (`2×`/stride, tallest `0.325 / 0.825`) | Inverted-pendulum energy saving |
| **Balance point (CoM)** | `0.55 m` in front of hips (`~19.6%` of hip height) | Foot lands under CoM, not under hip |
| **Toe pitch spline (`PITCH`, deg)** | `[[0, -8], [0.05, 0], [0.5, 0], [0.65, -32], [0.74, -58], [0.86, -30], [0.95, -8]]` | Toes-first landing, flat stance, `-58°` swing droop! |
| **Metatarsal lean (`LEAN`, deg)** | `[[0, 33], [0.15, 25], [0.33, 12], [0.5, 0], [0.65, -26], [0.71, -30], [0.79, 2], [0.87, 30], [0.95, 37]]` | Digitigrade raised heel roll |
| **Tail vertical heave** | `0.006 * (x + 0.4)^2 * cos(4π * p - 0.6)` (`1×`/step, lagging hip heave) | Ligament-suspended spring bounce |
| **Tail lateral wag (`Bishop 2021`)** | `bend = 0.32 * cos(2π * (ph - 0.62))` (`1×`/stride) | **Bends toward whichever leg is stretched BACK** (cancels spin!) |
| **Neck S-curve & head bob** | `0.025 * (x - 1.6) * cos(4π * p - 1.2)` (`1×`/step) | Linear forward gaze stabilization |

## 2. The 4 Cutaway Mechanical Upgrades (`v7.0`)

1. **Stacked Rear Hip Motors + Spur-Gear Reduction** (`chassis_core` rear tail root): Moves heavy `DS3218MG` motors behind the hip axis as a natural counterweight, driving involute spur-gear reduction (`make_involute_spur_gear`) so legs stay ultra-light and torque multiplies!
2. **Chest-Mounted Jaw Motor + 4-Bar Skull Lever Crank**: Keeps heavy motor mass out of the skull — drives a forward pushrod to the red-style 4-bar crank in the skull!
3. **Orange Hip-to-Knee Push Rod + Yellow Double-Parallelogram Ankle Linkage**: Drives the knee from the hip and locks foot pitch automatically across the raised digitigrade heel (`TH:SH:MT:TL = 1.13:1.26:0.70:0.58`).
4. **Open Truss-Beam Tapering Tail**: Replaces solid rear blocks with light, stiff open truss frames tapering to a point.

## 3. All 4 Artifact Diffs Fixed in `v7.0`
- Duty factor tuned down toward **`0.65`** (from `0.82` robot-heavy margin) in the `v7.0` exact gait firmware.
- Raised-heel digitigrade **`1.13 : 1.26 : 0.70 : 0.58`** Z-leg geometry + `-8° → 0° → -58°` toe pitch curve.
- **`Bishop 2021` tail lateral wag** corrected to bend **toward the stretched-back leg** (`ph = 0.62` peak for near leg), *not* the lifted leg!
- Rear-stacked motors keep the swing legs light and balance the `0.196 × H` forward CoM.
