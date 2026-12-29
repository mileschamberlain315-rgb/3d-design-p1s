# Part 3 Self-Improving Ralph — Round 1 (`steady_badger_21`, `SPEC v001`, `cad_engineering`)

- **Topic / Question:** Engineer internal servo mount & jaw pivot plan for organic T-Rex (`v3.1` → `v3.2`).
- **Verdict:** `UPDATED`
- **Usefulness Score (0–5):** `4`
- **Decision Impact:** Shipped `build_trex_v3_2_organic.py` with widened rear chest hatch (`X=-50 → -38`), vented under-base Lemon Rx (`42×23 mm`) + 5A UBEC cassette, coaxial double-shear jaw clevis bosses aligned at `(X=2, Z=6)`, widened skull rear flare (`62.4%` width ratio per `TR-01`), and `manifold3d` boolean-unioned watertight `truss_stand`.

## Verified `v3.2` Engineering Summary
| Subsystem | Spec / Fix Applied | Watertight | Safe `<=240 mm` | Remaining Physical Step |
| :--- | :--- | :--- | :--- | :--- |
| **Upper Skull** (`140.5 × 87.7 × 61.0 mm`) | Rear temporal flare widened **`49.7% → 62.4%`** (`TR-01`), D-shaped premax + banana teeth (`TR-02`), outer jaw clevis bosses at `(X=2, Z=6)` | `True` | `True` | Boolean-cut `Ø3.7 mm` reamed pivot bore; keep teeth grouped in slicer |
| **Lower Mandible** (`122.8 × 85.4 × 29.3 mm`) | Widened rear ramus + matching inner clevis bosses at `(X=2, Z=6)` | `True` | `True` | Verify `MG90S` linkage arc (`0° → 40°` max) & `0–5°` idle boom crack |
| **Chest Shroud** (`71.8 × 93.9 × 89.9 mm`) | Deeper barrel chest (`TR-05`), rear access hatch widened **`X=-50 → -38`** | `True` | `True` | Confirm `DS3218MG` (`40×20×40.5 mm`) & `MG996R` (`40.7×19.7×42.9 mm`) ear spacing w/ calipers |
| **Truss Stand + Base** (`184.0 × 134.0 × 95.0 mm`) | Integrated vented under-base cassette for **Lemon Rx LM0080** (`42×23 mm`) + **5A UBEC**; **`manifold3d` boolean union** (`1,848 tris`, `239.47 cm³`) | `True` | `True` | Add snap-fit lid or cable tie-down slots if wall-adapter cord drags |
| **Neck Rib Sample** (`9.2 × 78.0 × 68.0 mm`) | Cloth-safe crown width **`9.2 mm` (`R=4.0 mm`)** (`TR-04`) | `True` | `True` | Sink `-0.5 mm` in Bambu Studio (or add flat land) for bed adhesion |

## Honest Friction & Process Improvement Caught
- **Friction 1:** `trimesh.util.concatenate` silently leaves overlapping struts non-manifold (`watertight=False`) — always run `trimesh.boolean.union(parts, engine='manifold')` on multi-strut frames.
- **Friction 2:** Physical caliper measurements for servo batches, cloth-sleeve thickness, and a first `coupon_varABC` print remain the **#1 blocker** preventing any design from leaving `UNTESTED`.
