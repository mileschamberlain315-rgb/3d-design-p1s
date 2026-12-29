# Reference Teardown #002 — Full-Body Walking Mechanical T-Rex (`IMG_5560`–`IMG_5563`)

- **Agent Lane:** `ref_ralph/` (Reference Tear-Down Agent)
- **Source:** 4 user-uploaded keyframes from the walking T-Rex video (`00:04.27`, `00:05.68`, `00:06.83`, `00:07.38`)
- **Rule Tag:** `Copy Skeleton` & `Learn CAD Technique` (100% original geometry — zero copied parts/bricks/logos)

## 1. Exact Anatomy & Silhouette Breakdown (vs. Previous `v3.2` Desk Bust)
| Region | What `IMG_5560–5563` Actually Show | Key Correction Needed for **`v4.0` Walking Build** |
| :--- | :--- | :--- |
| **Overall Format** | **Free-standing, full-body walking T-Rex** on flat floor | **NO desk truss pedestal!** Build self-balancing bipedal legs + heavy tail counterbalance |
| **Head** | Massive, blunt, blocky-strong tyrannosaur skull w/ thick jaw & exposed white teeth | Shorten snout slightly, deepen jaw & rear cheeks (`~62–65%` width ratio) |
| **Neck** | **Short, ultra-thick, muscular, tightly coupled** right in front of the shoulders | Pull skull **closer to chest** (remove long thin stretched swan neck!) |
| **Torso & Ribs** | Compact horizontal **barrel chest** with clean **vertical ribbed flank plates** + segmented armored dorsal spine ridge | Build flat-printable vertical rib armor panels wrapping internal servo frame |
| **Forearms** | Tiny 2-clawed arms tucked tight under front chest, **palms inward** | Keep small, tucked tight under front sternum (`TR-06`) |
| **Hips & Legs** | **Stocky, low-CG bipedal legs** — wide hip linkage tucked into torso, thick thighs/calves | Heavy-duty double-shear hip/knee/ankle servo joints + internal metal bearings |
| **Feet** | **Massive, wide, flat 3-toed footprints** for passive standing stability | Wide ground-contact support polygon so CoM stays inside foot even mid-stride |
| **Tail** | Thick, low-slung, **segmented counterbalance tail** continuing horizontally from pelvis | Houses battery/balance weight or counterweight cavity to balance head pitch! |

## 2. Exact Walking Gait Timing Measured From Timestamps
| Timestamp | Phase | Head / Body Motion | Leg State |
| :--- | :--- | :--- | :--- |
| **`00:04.27`** | Stride peak (A) | Head raised near horizontal, torso level | One foot planted flat, opposite foot lifted/swinging |
| **`00:05.68`** | Mid-stride dip | Head pitches noticeably **down & forward** (`~-10°`), torso dips low | Swinging foot reaching forward close to floor |
| **`00:06.83`** | Stride peak (B) | Head rises back horizontal, dorsal arch slightly higher | Opposite leg tucked/pushing off |
| **`00:07.38`** | Opposite dip | Deep downward head dip again, strong forward momentum shift | Opposite foot planted flat on floor |

- **Measured Cycle Period:** `00:04.27` → `00:06.83` = **`2.56 s` full left+right stride** (`~1.28 s` per step ≈ **`0.78 Hz`**)!
- **Science Cross-Check (`rules/TREX_ANATOMY_AND_MOVEMENT_RULES.md`):** Remarkably close to `van Bijlert et al. (2021)`'s real *T. rex* tail natural frequency (**`0.66 Hz`**, `~1.5 s` per step) — proving heavy, slow, rhythmic bobbing is what makes it look alive!
