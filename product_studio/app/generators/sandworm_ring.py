"""
Sculpted CSG 3D CAD Generator for the Sandworm Lattice Ring (from IMG_4325.jpeg).

Uses true Elliptical-Arch Dome Parameterization (alpha in [-pi/2, +pi/2]) so that:
1. ISOMETRIC VIEW:
   - The `OUTER LATTICEWORK CAGE` springs organically from the front and back border rims
     of the `INNER SOLID BAND` (zero detached gap, zero flat side cliffs).
   - Because lattice windows are parameterized by arch angle `alpha` rather than `z`,
     the carved diamond & boundary-triangle windows wrap all the way down the curved
     front, back, and side walls of the ring right to the crisp 1.10mm `INNER SOLID BAND` rim!
2. TOP VIEW (PLAN VIEW):
   - Flush, un-notched circular `SANDWORM MAW APERTURE` bezel collar with concentric groove.
   - Multi-tiered, razor-sharp Sandworm baleen/lancet teeth converging all the way into
     a deep dark conical vortex throat.
3. SECTION A-A:
   - True dual-wall architecture: `INNER BAND`, vaulted hollow gallery beneath the
     `OUTER LATTICEWORK CAGE`, and terraced parabolic `DEEP MAW APERTURE`.
"""

from __future__ import annotations
from typing import Dict, Any, List
import math
import numpy as np
import trimesh
import manifold3d as m3d
from app.sizing import get_ring_size_info, compute_wide_band_fit_relief_mm
from app.vision.relief_engine import build_inner_bore_engraving_cutter


def _manifold_to_trimesh(manifold_obj: m3d.Manifold) -> trimesh.Trimesh:
    m_mesh = manifold_obj.to_mesh()
    verts = np.asarray(m_mesh.vert_properties)[:, :3]
    faces = np.asarray(m_mesh.tri_verts)
    return trimesh.Trimesh(vertices=verts, faces=faces, process=False)


def _build_oriented_manifold(verts: np.ndarray, faces: np.ndarray) -> m3d.Manifold:
    """Ensure outward-facing normals (positive signed volume) before creating a Manifold."""
    v = np.asarray(verts, dtype=np.float32)
    f = np.asarray(faces, dtype=np.uint32)
    v0 = v[f[:, 0]]
    v1 = v[f[:, 1]]
    v2 = v[f[:, 2]]
    signed_vol6 = np.sum(np.einsum("ij,ij->i", v0, np.cross(v1, v2)))
    if signed_vol6 < 0:
        f = f[:, [0, 2, 1]]
    return m3d.Manifold(m3d.Mesh(vert_properties=v, tri_verts=f))


def _build_revolved_manifold_y(profile_ry: List[tuple], n_phi: int = 180) -> m3d.Manifold:
    """
    Revolve a closed 2D polygon [(r, y), ...] around the Y axis at high angular resolution.
    If the first and last profile points lie on the Y axis (`r <= 0.03`), connects the mesh cleanly
    to single shared bottom/top pole vertices `(0, y, 0)` so there is ZERO central pinhole or seam!
    """
    phis = np.linspace(0.0, 2.0 * np.pi, n_phi, endpoint=False, dtype=np.float32)
    cp = np.cos(phis)[:, None]
    sp = np.sin(phis)[:, None]
    n_p = len(profile_ry)
    if n_p >= 3 and float(profile_ry[0][0]) <= 0.03 and float(profile_ry[-1][0]) <= 0.03:
        interior = np.asarray(profile_ry[1:-1], dtype=np.float32)
        n_int = len(interior)
        r_c = np.maximum(0.025, interior[:, 0])[None, :]
        y_c = np.broadcast_to(interior[:, 1][None, :], (n_phi, n_int))
        verts_grid = np.stack([cp * r_c, y_c, sp * r_c], axis=-1).reshape((-1, 3))
        poles = np.array(
            [[0.0, float(profile_ry[0][1]), 0.0], [0.0, float(profile_ry[-1][1]), 0.0]],
            dtype=np.float32,
        )
        verts = np.vstack([verts_grid, poles])
        bot_pole_idx = len(verts_grid)
        top_pole_idx = bot_pole_idx + 1

        idx_i = np.arange(n_phi, dtype=np.uint32)
        idx_inext = (idx_i + 1) % n_phi
        b0 = idx_i * n_int
        b1 = idx_inext * n_int

        bot_faces = np.stack([np.full(n_phi, bot_pole_idx, dtype=np.uint32), b1, b0], axis=-1)
        top_faces = np.stack(
            [np.full(n_phi, top_pole_idx, dtype=np.uint32), b0 + (n_int - 1), b1 + (n_int - 1)],
            axis=-1,
        )
        if n_int > 1:
            j = np.arange(n_int - 1, dtype=np.uint32)[None, :]
            v00 = (b0[:, None] + j).ravel()
            v01 = v00 + 1
            v10 = (b1[:, None] + j).ravel()
            v11 = v10 + 1
            f1 = np.stack([v00, v10, v11], axis=-1)
            f2 = np.stack([v00, v11, v01], axis=-1)
            faces = np.vstack([bot_faces, f1, f2, top_faces])
        else:
            faces = np.vstack([bot_faces, top_faces])

        return _build_oriented_manifold(verts, faces)

    prof_arr = np.asarray(profile_ry, dtype=np.float32)
    r_c = np.maximum(0.025, prof_arr[:, 0])[None, :]
    y_c = np.broadcast_to(prof_arr[:, 1][None, :], (n_phi, n_p))
    verts = np.stack([cp * r_c, y_c, sp * r_c], axis=-1).reshape((-1, 3))

    idx_i = np.arange(n_phi, dtype=np.uint32)[:, None]
    idx_inext = ((np.arange(n_phi, dtype=np.uint32) + 1) % n_phi)[:, None]
    j = np.arange(n_p, dtype=np.uint32)[None, :]
    jn = ((np.arange(n_p, dtype=np.uint32) + 1) % n_p)[None, :]
    v00 = (idx_i * n_p + j).ravel()
    v01 = (idx_i * n_p + jn).ravel()
    v10 = (idx_inext * n_p + j).ravel()
    v11 = (idx_inext * n_p + jn).ravel()
    faces = np.vstack([np.stack([v00, v10, v11], axis=-1), np.stack([v00, v11, v01], axis=-1)])

    return _build_oriented_manifold(verts, faces)


def _build_sculpted_maw_tooth(
    phi_center: float,
    r_wall: float,
    y_wall: float,
    tooth_width_rad: float,
    tooth_height_mm: float,
    tooth_protrusion_mm: float,
    downward_drop_mm: float,
    r_maw_throat: float = 1.65,
    r_maw_rim_inner: float = 8.48,
    y_throat_base: float = 9.75,
    y_throat_top: float = 10.80,
    y_maw_top: float = 15.42,
    spiral_twist_rad: float = 0.0,
    tooth_arch_curvature: float = 1.0,
    tuck_under_bezel: bool = False,
) -> m3d.Manifold:
    """
    Create a sleek, non-overlapping, 3D-printable Sandworm baleen lancet blade:
    1) Fusiform gothic lancet profile (`sin(pi * t^0.72)`) that emerges flush from the
       funnel wall at `t=0` (ZERO bulbous 'matchstick head' knobs!) and tapers to a
       razor-sharp needle point at `t=1`.
    2) Strictly bounded angular width (`<= 0.19 * tooth_width_rad`) and radius-locked
       vortex sweep so interleaved Even/Odd angular lanes (`0.5 * d_phi` apart) never touch.
    3) 100% solid, continuous underside keel buried `0.34 mm` into the curved funnel
       wall (`y_funnel(r) - 0.34 mm`) with a >= 54° self-supporting print bevel at the throat.
    """
    n_seg = 24
    n_sides = 12  # Multiple of 4: j=3 (pi/2) is the sharp dorsal apex; ventral root buried in funnel wall
    angles = np.linspace(0.0, 2.0 * np.pi, n_sides, endpoint=False)
    cos_a = np.cos(angles)
    sin_a = np.sin(angles)

    # Cross-section shape:
    # - Upper half (`sin_a >= 0`): sharp gothic blade with subtle biomorphic lateral fluting (Step 13)
    #   tapering to a crisp dorsal crest at `sin_a = 1`
    # - Lower half (`sin_a < 0`): embedded root keel that sinks into the funnel wall underneath
    lateral_flute = 1.0 - 0.07 * (np.sin(2.0 * angles) ** 2) * (sin_a > 0.0)
    upper_taper = (1.0 - 0.64 * (np.maximum(0.0, sin_a) ** 1.10)) * lateral_flute
    lower_flare = 1.0 + 0.16 * (np.maximum(0.0, -sin_a) ** 0.80)
    profile_w = cos_a * np.where(sin_a >= 0.0, upper_taper, lower_flare)

    maw_span_y = max(0.5, (y_maw_top - 0.16) - y_throat_top)

    def funnel_wall_y_at_r(r_query: float) -> float:
        if r_query >= r_maw_throat:
            u_f = min(1.0, max(0.0, (r_query - r_maw_throat) / max(1e-4, r_maw_rim_inner - r_maw_throat))) ** (1.0 / 0.62)
            return y_throat_top + maw_span_y * u_f
        y_throat_anchor = max(y_throat_base - 0.10, y_wall - downward_drop_mm - (r_maw_throat - r_query) * 1.38)
        return y_throat_anchor + (r_maw_throat - r_query) * 1.38

    r_start = min(r_maw_rim_inner + 0.24, r_wall + 0.22)
    r_tip = max(0.34, r_wall - tooth_protrusion_mm)
    y_floor_start = funnel_wall_y_at_r(r_start)
    y_floor_tip = funnel_wall_y_at_r(r_tip)
    arch_scale = float(np.clip(tooth_arch_curvature, 0.35, 1.85))
    chord_exp = 1.05 + 0.38 * arch_scale

    rings = []
    prev_y_top = None
    for idx_t, t in enumerate(np.linspace(0.0, 1.0, n_seg)):
        # Linear radial progression from `r_start` down to `r_tip`
        r_t = (1.0 - t) * r_start + t * r_tip
        y_floor = funnel_wall_y_at_r(r_t)

        # 1) Pure Radius-Locked Vortex Curve (`phi_t` is a function of `r_t` ONLY):
        # Because `u_global` depends only on radius `r_t`, every tier at radius `r_t` rotates by the
        # exact same angle — keeping every interlocking tip 100% centered in the midpoint valley of
        # the tier below it while giving each spine a graceful, organic inward curve!
        u_global = float(np.clip((r_maw_rim_inner - r_t) / max(1e-4, r_maw_rim_inner - r_maw_throat), 0.0, 1.0))
        phi_t = phi_center + spiral_twist_rad * (u_global ** 1.28)
        cp, sp = math.cos(phi_t), math.sin(phi_t)
        tangent_phi = np.array([-sp, 0.0, cp], dtype=np.float64)

        # 2) Continuous C^infinity Sculpted Talon Dorsal Arch (`y_top`, Step 10 & Step 38):
        # At `t = 0`, `y_chord` starts 0.08 mm buried inside the solid funnel wall (`r_start`) so the
        # root cap is 100% hidden inside the funnel wall with zero blunt step or horizontal hump!
        y_chord = (1.0 - (t ** chord_exp)) * (y_floor_start - 0.08) + (t ** chord_exp) * (y_floor_tip + 0.03)
        talon_dome = (tooth_height_mm + 0.03) * (0.88 + 0.32 * arch_scale) * (math.sin(math.pi * (t ** 0.68)) ** 1.08)
        talon_arch_y = max(y_floor - 0.08 * ((1.0 - t) ** 3), y_chord + talon_dome)

        # Smooth soft-ceiling near `y_maw_top - 0.18` so outer-tier roots never clip to a flat shelf
        y_ceil = y_maw_top - 0.18
        if talon_arch_y > y_ceil - 0.15:
            excess = talon_arch_y - (y_ceil - 0.15)
            talon_arch_y = (y_ceil - 0.15) + 0.15 * math.tanh(excess / 0.15)
        y_top = talon_arch_y
        if prev_y_top is not None and t > 0.22:
            # Smooth monotonic downward-inward talon curve (zero upward hooks at tip)
            y_top = min(y_top, prev_y_top - 0.004)
            y_top = max(y_top, y_floor + 0.04 * (1.0 - t) + 0.02)
        prev_y_top = y_top

        # Ventral keel `y_bot`: buried 0.34 mm below `y_floor(r_t)` so the curved talon is 100% connected
        # underneath all the way along the funnel wall with zero overhang!
        throat_blend = float(np.clip((r_t - (r_maw_throat - 0.18)) / 0.55, 0.0, 1.0))
        throat_blend = throat_blend * throat_blend * (3.0 - 2.0 * throat_blend)
        y_bot = y_floor - (0.34 * throat_blend + 0.14 * (1.0 - throat_blend) * (1.0 - 0.45 * t))

        if y_top < y_bot + 0.13:
            y_top = y_bot + 0.13

        # Sleek fusiform lancet width profile:
        # Tapers smoothly at BOTH the buried root (`t = 0`) and the razor-sharp needle tip (`t = 1`),
        # strictly bounded (`<= 0.182 * d_phi`) so Tier `k` interlocks into Tier `k-1` with crisp dark valleys!
        local_half_w = max(0.016, r_t * tooth_width_rad * 0.182)
        root_swell = 0.06 + 0.94 * (math.sin(0.5 * math.pi * min(1.0, t / 0.28)) ** 0.84)
        tip_taper = max(0.04, (1.0 - max(0.0, (t - 0.16) / 0.84)) ** 0.76)
        w_t = local_half_w * root_swell * tip_taper

        # Map cross-section vertically on the disjoint cylindrical shell `r_ring = r_t`
        # so consecutive slices `t_i < t_{i+1}` (`r_t(i) > r_t(i+1)`) can NEVER cross or self-intersect!
        v_frac = np.where(
            sin_a >= 0.0,
            0.5 + 0.5 * (np.maximum(0.0, sin_a) ** 0.72),
            0.5 - 0.5 * (np.maximum(0.0, -sin_a) ** 0.85),
        )
        r_ring = np.full_like(v_frac, r_t)
        y_ring = y_bot + v_frac * (y_top - y_bot)
        w_ring = w_t * profile_w

        ring = np.column_stack([
            r_ring * cp + w_ring * tangent_phi[0],
            y_ring,
            r_ring * sp + w_ring * tangent_phi[2],
        ])
        rings.append(ring)

    verts = np.vstack(rings)
    start_idx = len(verts)
    end_idx = len(verts) + 1
    verts = np.vstack([verts, [rings[0].mean(axis=0), rings[-1].mean(axis=0)]]).astype(np.float32)

    faces = []
    for i in range(n_seg - 1):
        b0 = i * n_sides
        b1 = (i + 1) * n_sides
        for j in range(n_sides):
            jn = (j + 1) % n_sides
            faces.append([b0 + j, b0 + jn, b1 + jn])
            faces.append([b0 + j, b1 + jn, b1 + j])

    for j in range(n_sides):
        jn = (j + 1) % n_sides
        faces.append([start_idx, jn, j])

    last_b = (n_seg - 1) * n_sides
    for j in range(n_sides):
        jn = (j + 1) % n_sides
        faces.append([end_idx, last_b + j, last_b + jn])

    return _build_oriented_manifold(verts, np.asarray(faces, dtype=np.uint32))


def _build_arch_diamond_cutter(
    th_center: float,
    alpha_center: float,
    d_th: float,
    d_alpha: float,
    dome_point_fn,
    r_min_band: float,
    lattice_style: str = "diamond_arch",
    cell_seed: int = 0,
    cut_depth_in: float = -1.16,
    boundary_side: int = 0,
    solid_core_infill: bool = False,
) -> m3d.Manifold:
    """
    Create a surface-conformal window cutter parameterized in `(theta, alpha)` where `alpha` in
    `[-pi/2, +pi/2]` sweeps along the elliptical dome arch from the back inner-band rim
    over the crown to the front inner-band rim.

    When `solid_core_infill=True`, the cutter carves a hygienic, self-draining diamond relief pocket
    with 45° flared sidewalls and a smooth, dome-conformal solid backing floor so zero water, soap,
    or lotion can ever enter or get trapped underneath the lattice struts.
    """
    n_corners = 24  # Multiple of 4 & 6 for symmetric, ultra-smooth filleted diamond & triangle corners
    angles = np.linspace(0.0, 2.0 * np.pi, n_corners, endpoint=False)
    inner_ring = []
    mid_ring = []
    outer_ring = []

    style = (lattice_style or "diamond_arch").strip().lower()
    max_alpha = 0.5 * math.pi * 0.89
    taper_in = 0.78 if solid_core_infill else 0.90

    if boundary_side != 0:
        # Arch-border triangular / half-diamond window along `±max_alpha`
        b_sgn = -1.0 if boundary_side < 0 else 1.0
        al_base = b_sgn * (max_alpha - 0.03 * d_alpha)
        al_apex = b_sgn * (max_alpha - 1.05 * d_alpha)
        th_half = 0.78 * d_th
        tri_pts = [
            np.array([th_center - th_half * b_sgn, al_base], dtype=np.float64),
            np.array([th_center + th_half * b_sgn, al_base], dtype=np.float64),
            np.array([th_center, al_apex], dtype=np.float64),
        ]
        th_c_ref = th_center
        al_c_ref = (2.0 * al_base + al_apex) / 3.0
        perim_th_al = []
        f_c = 0.18
        for k in range(3):
            pa = tri_pts[(k - 1) % 3]
            pb = tri_pts[k]
            pc = tri_pts[(k + 1) % 3]
            e_in = (1.0 - f_c) * pb + f_c * pa
            e_out = (1.0 - f_c) * pb + f_c * pc
            e_next_in = (1.0 - f_c) * pc + f_c * pb
            for s in np.linspace(0.0, 1.0, 4, endpoint=False):
                perim_th_al.append(((1.0 - s) ** 2) * e_in + 2.0 * (1.0 - s) * s * pb + (s ** 2) * e_out)
            for s in np.linspace(0.0, 1.0, 4, endpoint=False):
                perim_th_al.append((1.0 - s) * e_out + s * e_next_in)

        for th_pt, al_pt in perim_th_al:
            ca_eff = (th_pt - th_c_ref) / max(1e-4, d_th)
            up_ca = max(0.0, ca_eff * math.cos(th_c_ref)) * max(0.0, math.sin(th_c_ref))
            roof_bevel_th = (0.08 if solid_core_infill else 0.14) * d_th * up_ca
            th_in = th_c_ref + (th_pt - th_c_ref) * taper_in + roof_bevel_th
            th_out = th_pt - roof_bevel_th * (1.35 / max(0.5, abs(cut_depth_in)))
            al_in = al_c_ref + (al_pt - al_c_ref) * taper_in
            p_in = dome_point_fn(float(th_in), float(al_in), depth_offset=cut_depth_in, r_floor=r_min_band)
            p_mid = dome_point_fn(
                float(0.5 * (th_c_ref + th_in)),
                float(0.5 * (al_c_ref + al_in)),
                depth_offset=cut_depth_in,
                r_floor=r_min_band,
            )
            p_out = dome_point_fn(float(th_out), float(al_pt), depth_offset=+1.35, r_floor=r_min_band)
            inner_ring.append(p_in)
            mid_ring.append(p_mid)
            outer_ring.append(p_out)
    else:
        th_c_ref = th_center
        al_c_ref = alpha_center
        for a in angles:
            ca, sa = math.cos(a), math.sin(a)
            if style == "voronoi_cellular":
                harmonic = 1.0 + 0.06 * math.cos(3.0 * a + cell_seed * 1.7) + 0.04 * math.sin(5.0 * a - cell_seed * 1.1)
                rho = (0.73 * harmonic) / (0.74 * (abs(ca) + abs(sa)) + 0.26)
            elif style == "hex_honeycomb":
                # Staggered-grid-safe 6-sided honeycomb cell so diagonal neighbors never collide or sever struts
                rho = 0.75 / (0.76 * (abs(ca) + abs(sa)) + 0.24 - 0.05 * math.cos(6.0 * a))
            elif style == "gothic_lancet":
                pointed = 1.0 / (0.68 * abs(ca) + 0.52 * abs(sa) + 0.20)
                rho = 0.85 * pointed
            else:
                # Straight-sided diamond (`|cos a| + |sin a|`) with rounded corner fillet
                # and `0.78` scale so adjacent windows never touch or pinch on the lower shank!
                rho = 0.78 / (0.82 * (abs(ca) + abs(sa)) + 0.18)

            th_pt = th_center + d_th * rho * ca
            al_raw = alpha_center + d_alpha * rho * sa
            al_pt = float(np.clip(al_raw, -max_alpha, max_alpha))

            # Step 47 & Step 63: Self-supporting pointed-arch window roof bevel + castable strut draft
            up_ca = max(0.0, ca * math.cos(th_center)) * max(0.0, math.sin(th_center))
            roof_bevel_th = (0.08 if solid_core_infill else 0.15) * d_th * up_ca
            th_in = th_center + (th_pt - th_center) * taper_in + roof_bevel_th
            th_out = th_pt - roof_bevel_th * (1.35 / max(0.5, abs(cut_depth_in)))
            al_in = alpha_center + (al_pt - alpha_center) * taper_in

            p_in = dome_point_fn(th_in, al_in, depth_offset=cut_depth_in, r_floor=r_min_band)
            p_mid = dome_point_fn(
                float(0.5 * (th_center + th_in)),
                float(0.5 * (alpha_center + al_in)),
                depth_offset=cut_depth_in,
                r_floor=r_min_band,
            )
            p_out = dome_point_fn(th_out, al_pt, depth_offset=+1.35, r_floor=r_min_band)
            inner_ring.append(p_in)
            mid_ring.append(p_mid)
            outer_ring.append(p_out)

    if solid_core_infill:
        # Smooth 2-ring dome-conformal pocket floor so the solid backing inside every diamond
        # follows the exact signet dome curvature without flat chordal facets
        p_center_in = dome_point_fn(float(th_c_ref), float(al_c_ref), depth_offset=cut_depth_in, r_floor=r_min_band)
        verts = np.vstack([inner_ring, mid_ring, outer_ring])
        in_center = len(verts)
        out_center = len(verts) + 1
        verts = np.vstack([
            verts,
            [p_center_in, np.mean(outer_ring, axis=0)],
        ]).astype(np.float32)

        j = np.arange(n_corners, dtype=np.uint32)
        jn = (j + 1) % n_corners
        v_in0, v_in1 = j, jn
        v_mid0, v_mid1 = n_corners + j, n_corners + jn
        v_out0, v_out1 = 2 * n_corners + j, 2 * n_corners + jn
        faces = np.vstack([
            # Sidewall between inner_ring and outer_ring
            np.stack([v_in0, v_in1, v_out1], axis=-1),
            np.stack([v_in0, v_out1, v_out0], axis=-1),
            # Conformal pocket floor outer annulus (inner_ring to mid_ring)
            np.stack([v_mid0, v_in1, v_in0], axis=-1),
            np.stack([v_mid0, v_mid1, v_in1], axis=-1),
            # Conformal pocket floor inner fan (in_center to mid_ring)
            np.stack([np.full(n_corners, in_center, dtype=np.uint32), v_mid1, v_mid0], axis=-1),
            # Outer cap
            np.stack([np.full(n_corners, out_center, dtype=np.uint32), v_out0, v_out1], axis=-1),
        ])
        return _build_oriented_manifold(verts, faces)

    verts = np.vstack([inner_ring, outer_ring])
    in_center = len(verts)
    out_center = len(verts) + 1
    verts = np.vstack([
        verts,
        [np.mean(inner_ring, axis=0), np.mean(outer_ring, axis=0)],
    ]).astype(np.float32)

    j = np.arange(n_corners, dtype=np.uint32)
    jn = (j + 1) % n_corners
    v00, v01 = j, jn
    v10, v11 = n_corners + j, n_corners + jn
    faces = np.vstack([
        np.stack([v00, v01, v11], axis=-1),
        np.stack([v00, v11, v10], axis=-1),
        np.stack([np.full(n_corners, in_center, dtype=np.uint32), v01, v00], axis=-1),
        np.stack([np.full(n_corners, out_center, dtype=np.uint32), v10, v11], axis=-1),
    ])

    return _build_oriented_manifold(verts, faces)


def generate_sandworm_lattice_ring(params: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """
    Generate the sculpted Sandworm Lattice Ring 3D model matching IMG_4325.jpeg,
    extended with selectable Shank Profiles, Lattice Topologies, Gemstone Seats,
    and custom 2D-to-3D displacement/cutout hooks.
    """
    p = params or {}
    us_size = float(p.get("us_size", 9.0))
    size_info = get_ring_size_info(us_size)
    r_inner = size_info["inner_radius_mm"]

    scale_ref = r_inner / 9.475
    # Step 7: Size-invariant visual proportion scaling (guarantee castable floors even at Women's US 4)
    strut_thickness = max(0.90, float(p.get("strut_thickness_mm", 1.05)))
    inner_band_thickness = max(1.05, float(p.get("inner_band_thickness_mm", 1.20)))
    bottom_width = float(p.get("bottom_width_mm", max(5.2, 6.2 * (0.65 + 0.35 * scale_ref))))
    maw_ratio = float(p.get("maw_diameter_ratio", 1.0))

    shank_profile = str(p.get("shank_profile", "classic_signet")).strip().lower()
    lattice_style = str(p.get("lattice_style", "diamond_arch")).strip().lower()
    gemstone_mode = str(p.get("gemstone_mode", "none")).strip().lower()
    bezel_border_style = str(p.get("bezel_border_style", "smooth_step")).strip().lower()
    comfort_fit_mm = float(np.clip(float(p.get("comfort_fit_mm", 0.28)), 0.0, 0.65))
    inner_engraving_text = str(p.get("inner_engraving_text", "") or "").strip()[:28]
    solid_core_infill = bool(p.get("solid_core_infill", False))
    infill_recess_depth_mm = float(np.clip(float(p.get("infill_recess_depth_mm", 0.82)), 0.35, 1.50))

    eff_bottom_width = bottom_width * (1.36 if shank_profile == "cigar_band" else 1.0)

    bezel_outer_radius = float(
        p.get("bezel_outer_radius_mm", (10.15 * (0.74 + 0.26 * scale_ref)) * maw_ratio)
    )
    top_width = max(eff_bottom_width + 3.4, bezel_outer_radius * 2.15)
    wide_band_relief_mm = compute_wide_band_fit_relief_mm(top_width, comfort_fit_mm)

    crown_height = float(p.get("crown_height_mm", 5.95 * (0.75 + 0.25 * scale_ref)))
    bezel_top_y = r_inner + crown_height
    bottom_shell_thickness = float(p.get("bottom_thickness_mm", 1.90))

    teeth_tiers = int(np.clip(int(p.get("teeth_tiers", 6)), 0, 9))
    teeth_per_tier = int(np.clip(int(p.get("teeth_per_tier", 36)), 8, 52))
    tooth_length_scale = float(p.get("tooth_length_scale", 1.25))
    tooth_arch_curvature = float(np.clip(float(p.get("tooth_arch_curvature", 1.0)), 0.35, 1.85))
    vortex_swirl_deg = float(np.clip(float(p.get("vortex_swirl_deg", 6.3)), -18.0, 18.0))
    finishing_allowance_mm = float(np.clip(float(p.get("finishing_allowance_mm", 0.0)), 0.0, 0.15))
    lattice_density = int(np.clip(int(p.get("lattice_density", 16)), 6, 26))
    lattice_rows = int(np.clip(int(p.get("lattice_rows", 4)), 2, 5))
    open_throat = bool(p.get("open_throat", False))

    outer_disp_strip = p.get("_outer_displacement_strip")
    custom_window_mask_fn = p.get("_custom_window_mask_fn")

    # -------------------------------------------------------------------------
    # 1. SMOOTH C^2 ELLIPTICAL-ARCH SIGNET DOME ENVELOPE (`alpha` in [-pi/2, +pi/2])
    # -------------------------------------------------------------------------
    n_theta = 240  # High-density circumferential tessellation + vectorized NumPy build (< 2.0s)
    n_phi_rev = 240
    thetas = np.linspace(0.0, 2.0 * np.pi, n_theta, endpoint=False)
    r_band_outer = r_inner + inner_band_thickness + finishing_allowance_mm

    n_u = lattice_density * 2
    n_v = (lattice_rows + 1) * 2
    u_step = (2.0 * np.pi) / n_u
    alpha_span = 0.5 * math.pi * 0.88
    alpha_min, alpha_max = -alpha_span, alpha_span
    alpha_step = (alpha_max - alpha_min) / max(2, n_v)

    def half_width_at_theta(th: float) -> float:
        s = max(0.0, 0.5 * (1.0 + math.sin(th)))
        exp_w = 1.15 if shank_profile == "cathedral_arch" else 1.38
        base_hw = 0.5 * (eff_bottom_width + (top_width - eff_bottom_width) * (s ** exp_w))
        # Step 5: Inter-finger webbing clearance saddle contouring at lateral contact zones (`th = 0°` and `180°`)
        webbing_saddle = 0.16 * (math.cos(th) ** 4) * max(0.0, 1.0 - abs(math.sin(th)) * 1.4)
        return max(2.2, base_hw - webbing_saddle)

    def crown_lift_at_theta(th: float) -> float:
        """
        Smooth C^1/C^2 signet shoulder envelope with zero derivative kinks or side ledges:
        - Lower band (`sin(th) <= 0`): tapers smoothly from `bottom_shell_thickness` at -90° to `x_eq` at 0°.
        - Upper signet shoulder (`sin(th) > 0`): smoothly blends from the Cartesian signet shoulder taper
          into the upper crown arch so there is zero sharp crease at `th_rim`!
        """
        s_th = math.sin(th)
        c_th = abs(math.cos(th))
        x_eq = r_inner + bottom_shell_thickness + (0.95 if shank_profile == "cathedral_arch" else 0.65)
        r_bot = r_inner + bottom_shell_thickness

        if s_th <= 0.0:
            r_target = r_bot + (x_eq - r_bot) * (c_th ** 1.38)
            # Task 5: Enhanced lower-quarter anti-spin palm counter-poise mass balancing (`th ~ -45° / -135°`)
            anti_spin_poise = 0.34 * (abs(s_th) ** 1.15) * (math.sin(2.0 * th) ** 2)
            base_lift = (r_target - r_inner) + anti_spin_poise
        else:
            x_rim = bezel_outer_radius + 0.06
            r_rim = math.hypot(x_rim, bezel_top_y)
            s_rim = bezel_top_y / r_rim
            # Smooth C^2 shoulder curve calibrated so `r_target(s_rim) == r_rim` exactly at `y = bezel_top_y`,
            # making the signet shoulder meet the circular Maw Bezel rim 100% flush with zero side step!
            u_sh = s_th / max(0.25, s_rim)
            if u_sh <= 1.0:
                r_target = x_eq + (r_rim - x_eq) * (u_sh ** 1.46)
            else:
                du = u_sh - 1.0
                slope_rim = 1.46 * (r_rim - x_eq)
                r_target = r_rim + slope_rim * (du / (1.0 + 1.2 * du))
            base_lift = r_target - r_inner

        if shank_profile == "euro_shank" and s_th < 0.15:
            lower_weight = np.clip((0.15 - s_th) / 1.15, 0.0, 1.0)
            euro_flare = 1.15 * (lower_weight ** 1.2) * (math.sin(2.0 * th) ** 2)
            base_lift += euro_flare
        return base_lift

    def dome_rz_at(th: float, alpha: float, depth_offset: float = 0.0, r_floor: float | None = None) -> tuple[float, float]:
        """
        Compute smooth, un-notched `(r, z)` on the elliptical dome arch at circumferential
        angle `th` and arch angle `alpha` in `[-pi/2, +pi/2]`.
        """
        hw = half_width_at_theta(th)
        c_lift = crown_lift_at_theta(th) - inner_band_thickness
        ca = math.cos(alpha)
        sa = math.sin(alpha)

        c0 = 0.012 ** 0.27
        s0 = 0.008 ** 0.32
        ca_s = (((max(0.0, ca) ** 2 + 0.012) ** 0.27) - c0) / (1.0 - c0)
        sa_s = math.copysign((((sa * sa + 0.008) ** 0.32) - s0) / (1.0 - s0), sa)

        arch_r = max(0.2, c_lift + depth_offset) * ca_s
        if shank_profile == "split_shank" and depth_offset >= -0.2:
            shoulder_mask = max(0.0, math.cos(th) ** 2) * max(0.0, 1.0 - max(0.0, math.sin(th)) * 0.75)
            split_groove = 1.10 * shoulder_mask * math.exp(-((alpha / 0.28) ** 2))
            arch_r = max(0.2, arch_r - split_groove)
        arch_z = max(0.4, hw + depth_offset * 0.76) * sa_s
        min_r = r_floor if r_floor is not None else (r_inner + 0.4)
        r_val = max(min_r, r_band_outer + arch_r)
        return r_val, arch_z

    def dome_point_3d(th: float, alpha: float, depth_offset: float = 0.0, r_floor: float | None = None) -> List[float]:
        r_val, z_val = dome_rz_at(th, alpha, depth_offset=depth_offset, r_floor=r_floor)
        return [r_val * math.cos(th), r_val * math.sin(th), z_val]

    # -------------------------------------------------------------------------
    # 2. DUAL-WALL SIGNET BODY (INNER SOLID BAND + HOLLOW GALLERY + OUTER DOME)
    # -------------------------------------------------------------------------
    outer_shell_wall = max(0.98, strut_thickness * 0.92)

    body_verts = []
    n_alpha_steps = 89  # High-resolution arch tessellation for mirror-smooth signet shoulders & bezel rim
    u_al = np.linspace(-1.0, 1.0, n_alpha_steps)[1:-1]
    alphas_prof = 0.5 * math.pi * np.sin(0.5 * math.pi * u_al)
    relief_depth_param = float(p.get("relief_depth_mm", 1.6))

    for ti_idx, th in enumerate(thetas):
        c, s = math.cos(th), math.sin(th)
        hw = half_width_at_theta(th)
        width_frac = float(np.clip((2.0 * hw - eff_bottom_width) / max(1.0, top_width - eff_bottom_width), 0.0, 1.0))
        r_bore_apex = r_inner
        court_arch_mm = comfort_fit_mm * (0.76 + 0.44 * width_frac) + wide_band_relief_mm * width_frac
        ch_rim = 0.34
        prof_rz = []

        # Back proximal rim 8-step C^2 bullnose entry bevel (-hw to -hw + ch_rim)
        for ang_c in np.linspace(0.0, 0.5 * math.pi, 8, endpoint=False):
            r_b = (r_bore_apex + court_arch_mm + 0.05) + ch_rim * (1.0 - math.sin(ang_c))
            z_b = -hw + ch_rim * (1.0 - math.cos(ang_c))
            prof_rz.append((min(r_band_outer - 0.12, r_b), z_b))

        # Continuous 11-point elliptical court comfort-fit curve across the inner bore (-hw + ch_rim to +hw - ch_rim)
        for u_bore in np.linspace(-1.0, 1.0, 11):
            z_b = u_bore * (hw - ch_rim)
            asym_flare = 0.05 * max(0.0, -u_bore) ** 2
            r_b = r_bore_apex + court_arch_mm * (u_bore * u_bore) + asym_flare
            prof_rz.append((min(r_band_outer - 0.14, r_b), z_b))

        # Front distal rim 8-step C^2 bullnose bevel (+hw - ch_rim to +hw)
        for ang_c in np.linspace(0.0, 0.5 * math.pi, 8)[1:]:
            r_b = (r_bore_apex + court_arch_mm) + ch_rim * (1.0 - math.cos(ang_c))
            z_b = hw - ch_rim * (1.0 - math.sin(ang_c))
            prof_rz.append((min(r_band_outer - 0.12, r_b), z_b))

        # Step 46: Micro-beveled Inner Solid Band front rim
        prof_rz.append((r_band_outer - 0.06, hw))
        prof_rz.append((r_band_outer, hw - 0.04))
        # Elliptical outer dome from front rim (+pi/2) over apex (0) to back rim (-pi/2)
        for ai_idx, al in enumerate(reversed(alphas_prof)):
            disp_off = 0.0
            if outer_disp_strip is not None:
                disp_off = float(outer_disp_strip[ti_idx % outer_disp_strip.shape[0], ai_idx % outer_disp_strip.shape[1]]) * relief_depth_param * 0.72
            rv, zv = dome_rz_at(th, al, depth_offset=disp_off)
            prof_rz.append((rv, zv))
        # Step 46: Micro-beveled Inner Solid Band back rim
        prof_rz.append((r_band_outer, -hw + 0.04))
        prof_rz.append((r_band_outer - 0.06, -hw))

        prof_np = np.asarray(prof_rz, dtype=np.float32)
        body_verts.append(np.column_stack([prof_np[:, 0] * c, prof_np[:, 0] * s, prof_np[:, 1]]))

    n_bprof = len(prof_rz)
    body_verts_arr = np.vstack(body_verts)
    bi = np.arange(n_theta, dtype=np.uint32)[:, None]
    binext = ((np.arange(n_theta, dtype=np.uint32) + 1) % n_theta)[:, None]
    bj = np.arange(n_bprof, dtype=np.uint32)[None, :]
    bjn = ((np.arange(n_bprof, dtype=np.uint32) + 1) % n_bprof)[None, :]
    bv00 = (bi * n_bprof + bj).ravel()
    bv01 = (bi * n_bprof + bjn).ravel()
    bv10 = (binext * n_bprof + bj).ravel()
    bv11 = (binext * n_bprof + bjn).ravel()
    body_faces_arr = np.vstack([
        np.stack([bv00, bv10, bv11], axis=-1),
        np.stack([bv00, bv11, bv01], axis=-1),
    ])

    solid_signet_body = _build_oriented_manifold(body_verts_arr, body_faces_arr)

    r_maw_rim_outer = bezel_outer_radius
    r_maw_rim_inner = bezel_outer_radius * 0.835
    r_maw_throat = 0.36
    r_throat_collar = 0.54
    y_band_top_outer = r_inner + inner_band_thickness
    y_maw_bottom = (r_inner - 0.5) if open_throat else (y_band_top_outer + 0.05)
    y_maw_top = bezel_top_y

    # Keep the 1.20 mm INNER SOLID BAND 100% intact across the crown (`y >= r_band_outer + 0.04`)
    y_abyss_apex = (r_band_outer + 0.04) if not open_throat else (r_inner - 1.2)
    y_throat_base = (r_band_outer + 0.18) if not open_throat else (r_inner - 1.2)
    y_throat_top = y_throat_base + 0.42
    if solid_core_infill and not open_throat:
        # Smooth, flush central mouth floor with zero narrow pinhole dimple at the center
        y_abyss_apex = y_throat_top - 0.04
        y_throat_base = y_throat_top - 0.02
    funnel_wall_thickness = 0.96

    # Smooth C^2 revolved crown cap envelope:
    crown_cap_profile = [
        (0.0, -30.0),
        (30.0, -30.0),
        (30.0, y_maw_top - 0.82),
    ]
    for s_cap in np.linspace(0.0, 1.0, 20):
        y_c = (y_maw_top - 0.76) + 0.76 * s_cap
        r_c = r_maw_rim_outer + 1.45 * ((1.0 - s_cap) ** 1.8)
        crown_cap_profile.append((r_c, y_c))
    crown_cap_profile.append((0.0, y_maw_top))
    crown_cap_envelope = _build_revolved_manifold_y(crown_cap_profile, n_phi=n_phi_rev)
    sculpted_outer_body = solid_signet_body ^ crown_cap_envelope

    # Smooth, uniform-wall internal hollow gallery between the Inner Solid Band and the Outer Lattice Cage
    gal_verts = []
    n_gal_alpha = 45
    max_gal_alpha = 0.5 * math.pi * 0.93
    gal_alphas = np.linspace(-max_gal_alpha, max_gal_alpha, n_gal_alpha)

    for th in thetas:
        c, s = math.cos(th), math.sin(th)
        _, z_end = dome_rz_at(th, max_gal_alpha, depth_offset=-outer_shell_wall)
        g_prof = [
            (r_band_outer + 0.04, -z_end * 0.98),
            (r_band_outer + 0.04, z_end * 0.98),
        ]
        for al in reversed(gal_alphas):
            rv, zv = dome_rz_at(th, al, depth_offset=-outer_shell_wall, r_floor=r_band_outer + 0.08)
            g_prof.append((rv, zv))

        g_np = np.asarray(g_prof, dtype=np.float32)
        gal_verts.append(np.column_stack([g_np[:, 0] * c, g_np[:, 0] * s, g_np[:, 1]]))

    n_gprof = len(g_prof)
    gal_verts_arr = np.vstack(gal_verts)
    gj = np.arange(n_gprof, dtype=np.uint32)[None, :]
    gjn = ((np.arange(n_gprof, dtype=np.uint32) + 1) % n_gprof)[None, :]
    gv00 = (bi * n_gprof + gj).ravel()
    gv01 = (bi * n_gprof + gjn).ravel()
    gv10 = (binext * n_gprof + gj).ravel()
    gv11 = (binext * n_gprof + gjn).ravel()
    gal_faces_arr = np.vstack([
        np.stack([gv00, gv10, gv11], axis=-1),
        np.stack([gv00, gv11, gv01], axis=-1),
    ])

    internal_gallery_raw = _build_oriented_manifold(gal_verts_arr, gal_faces_arr)
    # Task 4: Self-supporting conical gothic vault gallery cap (>= 50° slope, <= 40° overhang from vertical,
    # capped at y_maw_top - 0.42 inside the solid bezel collar so zero top-surface slivers ever form!)
    gallery_cap_profile = [
        (0.0, -30.0),
        (30.0, -30.0),
        (30.0, y_maw_top - 16.0),
        (r_maw_rim_outer + 3.2, y_maw_top - 3.4),
        (r_maw_rim_inner + 0.90, y_maw_top - 0.42),
        (0.0, y_maw_top - 0.42),
    ]
    gallery_cap_envelope = _build_revolved_manifold_y(gallery_cap_profile, n_phi=180)
    internal_gallery_manifold = internal_gallery_raw ^ gallery_cap_envelope

    # -------------------------------------------------------------------------
    # 3. ARCH-PARAMETERIZED SURFACE LATTICE WRAPPING DOWN TO THE INNER BAND RIM
    # -------------------------------------------------------------------------
    rib_angle_pad = (strut_thickness * 0.36) / (r_inner + 3.4)
    rib_alpha_pad = (strut_thickness * 0.34) / (top_width * 0.52)

    d_th_window = max(0.042, u_step - rib_angle_pad)
    d_alpha_window = max(0.058, alpha_step - rib_alpha_pad)

    def bezel_limit_r_at_y(y_val: float, is_boundary: bool = False) -> float:
        """Height-dependent bezel collar & funnel boundary so upper-arch windows wrap cleanly."""
        if y_val <= 0.0:
            return 0.0
        s_tf = float(np.clip((y_val - y_throat_top) / max(0.5, (y_maw_top - 0.16) - y_throat_top), 0.0, 1.0))
        r_f_sh = r_maw_throat + (r_maw_rim_inner - r_maw_throat) * (s_tf ** 0.62) + funnel_wall_thickness
        if is_boundary:
            collar_blend = float(np.clip((y_val - (y_maw_top - 0.72)) / 0.48, 0.0, 1.0))
            return (r_f_sh * 0.78) * (1.0 - collar_blend) + (r_maw_rim_inner + 1.08) * collar_blend
        collar_blend = float(np.clip((y_val - (y_maw_top - 0.92)) / 0.62, 0.0, 1.0))
        return (r_f_sh * 0.92) * (1.0 - collar_blend) + (r_maw_rim_inner + 1.12) * collar_blend

    window_cutters: List[m3d.Manifold] = []
    if lattice_style != "solid_signet":
        for ui in range(n_u):
            th_c = ui * u_step
            for vi in range(1, n_v):
                if (ui + vi) % 2 != 0:
                    continue
                al_c = alpha_min + vi * alpha_step
                if abs(al_c) > alpha_span - 0.03:
                    continue

                # Deterministic organic jitter for Voronoi cellular mode
                cell_seed = ui * 37 + vi * 13
                th_eff = th_c
                al_eff = al_c
                if lattice_style == "voronoi_cellular" and 1 < vi < n_v - 1:
                    th_eff += 0.07 * u_step * math.sin(cell_seed * 1.9)
                    al_eff = float(np.clip(al_c + 0.07 * alpha_step * math.cos(cell_seed * 2.3), -alpha_span * 0.88, alpha_span * 0.88))

                # Step 48: Keep a clean 3.5 mm solid jeweler's sprue/sizing bridge pad at the bottom center of the palm shank
                if math.sin(th_eff) < -0.92 and abs(al_eff) < 0.30:
                    continue

                hw_local = half_width_at_theta(th_eff)
                aspect_comp = float(np.clip(0.88 + 0.20 * ((2.0 * hw_local - eff_bottom_width) / max(1.0, top_width - eff_bottom_width)), 0.86, 1.08))

                chk_offsets = (
                    (0.0, 0.0),
                    (0.76, 0.0), (-0.76, 0.0), (0.0, 0.76), (0.0, -0.76),
                    (0.46, 0.46), (0.46, -0.46), (-0.46, 0.46), (-0.46, -0.46),
                )
                scale_candidates = (1.0, 0.88)

                fitted_scale = None
                for cand_scale in scale_candidates:
                    ok_scale = True
                    d_th_cand = d_th_window * cand_scale * aspect_comp
                    d_al_cand = d_alpha_window * cand_scale
                    for c_th, c_al in chk_offsets:
                        th_chk = th_eff + c_th * d_th_cand
                        al_chk = float(np.clip(al_eff + c_al * d_al_cand, -alpha_span, alpha_span))
                        pt_out = dome_point_3d(th_chk, al_chk, depth_offset=0.0)
                        r_out = math.hypot(pt_out[0], pt_out[2])
                        if (
                            pt_out[1] > (y_maw_top - 0.50)
                            or (pt_out[1] > 0.0 and r_out < (r_maw_rim_outer + 0.14))
                        ):
                            ok_scale = False
                            break
                    if ok_scale:
                        fitted_scale = cand_scale
                        break
                if fitted_scale is None:
                    continue

                w_scale = fitted_scale
                if callable(custom_window_mask_fn):
                    w_scale *= float(custom_window_mask_fn(th_eff, al_eff))
                    if w_scale < 0.22:
                        continue

                # Clamp `cut_depth_in` inside the hollow gallery cavity (`-(outer_shell_wall + 0.18)`)
                # or at `-infill_recess_depth_mm` when `solid_core_infill=True` (hygienic solid backing core!)
                eff_cut_depth = -infill_recess_depth_mm if solid_core_infill else -(outer_shell_wall + 0.18)
                eff_r_min_band = (r_band_outer + 0.16) if solid_core_infill else (r_band_outer + 0.28)
                window_cutters.append(
                    _build_arch_diamond_cutter(
                        th_center=th_eff,
                        alpha_center=al_eff,
                        d_th=d_th_window * w_scale * aspect_comp,
                        d_alpha=d_alpha_window * w_scale,
                        dome_point_fn=dome_point_3d,
                        r_min_band=eff_r_min_band,
                        lattice_style=lattice_style,
                        cell_seed=cell_seed,
                        cut_depth_in=eff_cut_depth,
                        boundary_side=0,
                        solid_core_infill=solid_core_infill,
                    )
                )

    # Iteration #2 Task 1: Start pedestal cone below the inner band (`y_ped_cone_base = r_inner - 1.65`)
    # and intersect with `sculpted_outer_body` so the flat base disc is 100% clipped away by the inner bore
    # and the self-supporting 40° conical vault (`dr/dy <= 0.86`, `ny >= -0.65`) rises directly from the curved INNER BAND!
    y_ped_cone_base = (r_inner - 1.65) if not open_throat else (r_inner - 1.80)
    r_ped_cone_base = 3.45
    r_collar_wall = r_maw_rim_inner + 1.12
    y_collar_wall = y_maw_top - 0.26

    bezel_shield_profile = [
        (0.0, y_ped_cone_base),
        (r_ped_cone_base + 0.04, y_ped_cone_base),
    ]
    for s_tf in np.linspace(0.06, 0.96, 20):
        y_sf = y_ped_cone_base + (y_collar_wall - y_ped_cone_base) * s_tf
        r_cone_s = r_ped_cone_base + (r_collar_wall - r_ped_cone_base) * s_tf
        u_f_s = max(0.0, (y_sf - y_throat_top) / max(0.5, (y_maw_top - 0.16) - y_throat_top))
        r_f_s = (r_throat_collar + 0.24) + (r_maw_rim_inner - (r_throat_collar + 0.24)) * (u_f_s ** 0.64) + funnel_wall_thickness
        shield_r = (r_f_s + 0.12) if solid_core_infill else (max(r_cone_s, r_f_s) + 0.02)
        bezel_shield_profile.append((shield_r, y_sf))
    bezel_shield_profile.extend([
        (r_maw_rim_inner + 1.14, y_maw_top - 0.26),
        (r_maw_rim_inner + 1.16, y_maw_top + 2.0),
        (0.0, y_maw_top + 2.0),
    ])
    bezel_shield_manifold = _build_revolved_manifold_y(bezel_shield_profile, n_phi=n_phi_rev)

    # -------------------------------------------------------------------------
    # 4. FLUSH SANDWORM MAW BEZEL COLLAR & SELF-SUPPORTING VAULTED PEDESTAL
    # -------------------------------------------------------------------------
    housing_profile_ry = [
        (0.0, y_ped_cone_base),
        (r_ped_cone_base, y_ped_cone_base),
    ]
    for h_tf in np.linspace(0.06, 0.96, 20):
        y_hf = y_ped_cone_base + (y_collar_wall - y_ped_cone_base) * h_tf
        r_cone = r_ped_cone_base + (r_collar_wall - r_ped_cone_base) * h_tf
        u_f_h = max(0.0, (y_hf - y_throat_top) / max(0.5, (y_maw_top - 0.16) - y_throat_top))
        r_f_min = (r_throat_collar + 0.24) + (r_maw_rim_inner - (r_throat_collar + 0.24)) * (u_f_h ** 0.64) + funnel_wall_thickness
        housing_profile_ry.append((max(r_cone, r_f_min), y_hf))
    housing_profile_ry.extend([
        (r_maw_rim_inner + 1.16, y_maw_top - 0.26),
        (r_maw_rim_inner + 1.16, y_maw_top),
        # Multi-stepped concentric circular bezel collar (2 sharp V-grooves + 3 satin rings matching IMG_4325.jpeg!)
        (r_maw_rim_inner + 1.12, y_maw_top),
        (r_maw_rim_inner + 1.00, y_maw_top - 0.26),  # Outer concentric engraved bezel groove (Step 42)
        (r_maw_rim_inner + 0.88, y_maw_top),
        (r_maw_rim_inner + 0.54, y_maw_top),
        (r_maw_rim_inner + 0.42, y_maw_top - 0.26),  # Inner concentric engraved bezel groove (Step 42)
        (r_maw_rim_inner + 0.30, y_maw_top - 0.02),
        (r_maw_rim_inner + 0.08, y_maw_top - 0.04),
        (r_maw_rim_inner, y_maw_top - 0.18),
        (0.0, y_maw_top - 0.18),
    ])
    bezel_housing_manifold = _build_revolved_manifold_y(housing_profile_ry, n_phi=n_phi_rev) ^ sculpted_outer_body

    if solid_core_infill:
        # Solid Core Infill (Hygienic No-Cavity): Do NOT subtract internal_gallery_manifold!
        # Carve only the shallow, self-draining diamond relief pockets on the outside of the solid signet body.
        if window_cutters:
            raw_windows_union = m3d.Manifold.batch_boolean(window_cutters, m3d.OpType.Add)
            trimmed_windows = raw_windows_union - bezel_shield_manifold
            lattice_ring_body = (sculpted_outer_body - trimmed_windows) + bezel_housing_manifold
        else:
            lattice_ring_body = sculpted_outer_body + bezel_housing_manifold
    else:
        if window_cutters:
            raw_windows_union = m3d.Manifold.batch_boolean(window_cutters, m3d.OpType.Add)
            trimmed_windows = raw_windows_union - bezel_shield_manifold
            all_shell_cutters = [internal_gallery_manifold, trimmed_windows]
            combined_shell_cutters = m3d.Manifold.batch_boolean(all_shell_cutters, m3d.OpType.Add)
        else:
            combined_shell_cutters = internal_gallery_manifold

        lattice_ring_body = (sculpted_outer_body - combined_shell_cutters) + bezel_housing_manifold

    cutter_profile_ry = [
        # Steeply plunging conical shadow-trap pit with true pole `(0.0, y_abyss_apex)`
        (0.0, y_abyss_apex),
        (r_maw_throat * 0.45, y_abyss_apex + (y_throat_base - y_abyss_apex) * 0.42),
        (r_maw_throat, y_throat_base),
        (r_throat_collar, y_throat_top),
    ]
    r_funnel_start = r_throat_collar
    # Smooth parabolic upper funnel up to the inner bezel lip (no horizontal terrace step reflections!)
    n_funnel_pts = 72
    t_f = np.linspace(0.0, 1.0, n_funnel_pts)
    for tf in t_f[1:]:
        r_f = r_funnel_start + (r_maw_rim_inner - r_funnel_start) * (tf ** 0.62)
        y_f = y_throat_top + (y_maw_top - 0.16 - y_throat_top) * tf
        cutter_profile_ry.append((r_f, y_f))
    cutter_profile_ry.extend([
        (r_maw_rim_inner + 0.06, y_maw_top + 0.03),
        (r_maw_rim_inner + 0.34, y_maw_top + 0.03),
        (r_maw_rim_inner + 0.44, y_maw_top - 0.24),  # Inner concentric engraved bezel V-groove
        (r_maw_rim_inner + 0.54, y_maw_top + 0.03),
        (r_maw_rim_inner + 0.94, y_maw_top + 0.03),
        (r_maw_rim_inner + 1.04, y_maw_top - 0.24),  # Outer concentric engraved bezel V-groove
        (r_maw_rim_inner + 1.14, y_maw_top + 0.03),
        (r_maw_rim_inner + 1.14, y_maw_top + 3.0),
        (0.0, y_maw_top + 3.0),
    ])

    maw_cavity_cutter = _build_revolved_manifold_y(cutter_profile_ry, n_phi=n_phi_rev)
    carved_body = lattice_ring_body - maw_cavity_cutter

    # -------------------------------------------------------------------------
    # 5. LONG, 3D-PRINTABLE SANDWORM BALEEN SPINES (100% CONNECTED UNDERNEATH)
    # -------------------------------------------------------------------------
    maw_parts: List[m3d.Manifold] = [carved_body]
    y_throat_pit = y_throat_top - 0.20
    y_abyss_floor = y_throat_base
    maw_height = (y_maw_top - 0.16) - y_throat_pit

    if teeth_tiers > 0:
        tooth_parts: List[m3d.Manifold] = []
        n_locked = max(18, min(30, int(round(teeth_per_tier * 0.66))))
        if n_locked % 2 != 0:
            n_locked += 1
        d_phi = (2.0 * np.pi) / n_locked

        # Long, sleek, overlapping concentric baleen tiers (v55 sculptural lancets reaching into the abyssal throat)
        n_concentric_tiers = int(np.clip(round(teeth_tiers * 0.68), 3, 5))
        r_tier_min = 2.65
        r_tier_max = r_maw_rim_inner - 0.08
        tier_radii = np.linspace(r_tier_min, r_tier_max, n_concentric_tiers)
        dr_step = (r_tier_max - r_tier_min) / max(1, n_concentric_tiers - 1) if n_concentric_tiers > 1 else 2.5

        reach_factor = float(np.clip(1.62 + 0.26 * tooth_length_scale, 1.50, 2.02))

        for tier_idx, r_wall in enumerate(tier_radii):
            u_f = ((r_wall - r_funnel_start) / max(1e-4, r_maw_rim_inner - r_funnel_start)) ** (1.0 / 0.62)
            y_wall = y_throat_top + ((y_maw_top - 0.16) - y_throat_top) * u_f
            phi_offset = (tier_idx % 2) * (0.5 * d_phi)

            if tier_idx == 0:
                base_protrusion = r_wall - 0.36
                blade_h = 0.62 * (0.88 + 0.12 * tooth_length_scale)
            else:
                max_safe_reach = (r_wall - tier_radii[tier_idx - 2] - 0.14) if tier_idx >= 2 else (r_wall - 0.52)
                base_protrusion = min(max_safe_reach, dr_step * reach_factor)
                blade_h = (0.64 + 0.16 * (tier_idx / max(1, n_concentric_tiers - 1))) * (0.88 + 0.12 * tooth_length_scale)

            for ti in range(n_locked):
                phi_base = phi_offset + ti * d_phi
                if tier_idx == 0:
                    if ti % 4 == 0:
                        stagger_backoff = 0.00
                    elif ti % 4 == 2:
                        stagger_backoff = 0.22
                    else:
                        stagger_backoff = 0.42
                    protrusion_i = base_protrusion - stagger_backoff
                else:
                    harm_mod = 1.0 + 0.055 * math.cos(math.pi * ti) + 0.025 * math.sin(0.5 * math.pi * ti + tier_idx)
                    max_safe_i = (r_wall - tier_radii[tier_idx - 2] - 0.12) if tier_idx >= 2 else (r_wall - 0.48)
                    protrusion_i = min(max_safe_i, base_protrusion * harm_mod)
                tooth_parts.append(
                    _build_sculpted_maw_tooth(
                        phi_center=phi_base,
                        r_wall=float(r_wall),
                        y_wall=float(y_wall),
                        tooth_width_rad=d_phi,
                        tooth_height_mm=blade_h,
                        tooth_protrusion_mm=float(protrusion_i),
                        downward_drop_mm=dr_step * 1.4,
                        r_maw_throat=r_funnel_start,
                        r_maw_rim_inner=r_maw_rim_inner,
                        y_throat_base=y_throat_base,
                        y_throat_top=y_throat_top,
                        y_maw_top=y_maw_top,
                        spiral_twist_rad=math.radians(vortex_swirl_deg),
                        tooth_arch_curvature=tooth_arch_curvature,
                    )
                )

        maw_parts.extend(tooth_parts)

    # 5B. BEZEL RIM ARCHITECTURAL BORDER SCULPTING (`bezel_border_style`)
    halo_gems: List[Dict[str, Any]] = []
    r_border_ring = r_maw_rim_inner + 0.56
    y_border_ring = y_maw_top - 0.04

    if bezel_border_style == "royal_millgrain":
        n_beads = 64
        bead_sphere = m3d.Manifold.sphere(radius=0.26, circular_segments=16)
        for bi in range(n_beads):
            phi_b = bi * (2.0 * np.pi / n_beads)
            maw_parts.append(
                bead_sphere.translate([
                    r_border_ring * math.cos(phi_b),
                    y_border_ring,
                    r_border_ring * math.sin(phi_b),
                ])
            )
    elif bezel_border_style == "twisted_rope":
        n_strands = 48
        strand_blob = m3d.Manifold.sphere(radius=0.34, circular_segments=16).scale([1.45, 0.78, 0.85])
        for si in range(n_strands):
            phi_s = si * (2.0 * np.pi / n_strands)
            deg_s = -math.degrees(phi_s) + 38.0
            maw_parts.append(
                strand_blob.rotate([0.0, deg_s, 18.0]).translate([
                    r_border_ring * math.cos(phi_s),
                    y_border_ring + 0.04,
                    r_border_ring * math.sin(phi_s),
                ])
            )
    elif bezel_border_style == "biomech_ribbed":
        n_ribs = 32
        rib_arch = m3d.Manifold.sphere(radius=0.40, circular_segments=16).scale([1.65, 0.82, 0.58])
        for ri in range(n_ribs):
            phi_r = ri * (2.0 * np.pi / n_ribs)
            deg_r = -math.degrees(phi_r)
            maw_parts.append(
                rib_arch.rotate([0.0, deg_r, -14.0]).translate([
                    (r_border_ring + 0.08) * math.cos(phi_r),
                    y_border_ring - 0.02,
                    (r_border_ring + 0.08) * math.sin(phi_r),
                ])
            )
    elif bezel_border_style == "halo_pave_seats":
        n_halo = 24
        prong_bead = m3d.Manifold.sphere(radius=0.20, circular_segments=14)
        for hi in range(n_halo):
            phi_h = hi * (2.0 * np.pi / n_halo)
            phi_next = (hi + 0.5) * (2.0 * np.pi / n_halo)
            # Shared pavé beads between adjacent halo stones
            maw_parts.append(
                prong_bead.translate([
                    (r_border_ring - 0.16) * math.cos(phi_next),
                    y_border_ring + 0.10,
                    (r_border_ring - 0.16) * math.sin(phi_next),
                ])
            )
            maw_parts.append(
                prong_bead.translate([
                    (r_border_ring + 0.18) * math.cos(phi_next),
                    y_border_ring + 0.08,
                    (r_border_ring + 0.18) * math.sin(phi_next),
                ])
            )
            halo_gems.append({
                "center_xyz": [
                    round(r_border_ring * math.cos(phi_h), 3),
                    round(y_border_ring + 0.09, 3),
                    round(r_border_ring * math.sin(phi_h), 3),
                ],
                "radius_mm": 0.32,
                "color_hex": "#f8fafc",
            })

    # Optional Gemstone Collet / Talon Prong Seat
    gemstone_spec: Dict[str, Any] = {
        "enabled": bool(halo_gems),
        "mode": "none",
        "halo_gems": halo_gems,
    }
    if gemstone_mode == "maw_abyss_pearl":
        r_gem = round(min(2.15, r_maw_rim_inner * 0.31), 2)
        y_gem = round(y_throat_pit + r_gem * 0.82, 2)
        collet_prof = [
            (0.025, y_abyss_floor),
            (r_gem * 1.12, y_abyss_floor),
            (r_gem * 1.18, y_throat_pit + 0.65),
            (r_gem * 0.92, y_throat_pit + 0.72),
            (r_gem * 0.78, y_throat_pit + 0.25),
            (0.025, y_throat_pit + 0.25),
        ]
        maw_parts.append(_build_revolved_manifold_y(collet_prof, n_phi=120))
        gemstone_spec = {
            "enabled": True,
            "mode": "maw_abyss_pearl",
            "label": "Deep Maw Abyss Sphere (Spice Amber / Obsidian)",
            "center_xyz": [0.0, y_gem, 0.0],
            "radius_mm": r_gem,
            "color_hex": "#ff5e1a",
            "halo_gems": halo_gems,
        }
    elif gemstone_mode == "crown_cabochon_bezel":
        r_gem = round(r_maw_rim_inner * 0.56, 2)
        y_gem = round(y_maw_top - 0.85, 2)
        collet_prof = [
            (0.025, y_throat_pit),
            (r_gem * 1.12, y_throat_pit),
            (r_gem * 1.10, y_maw_top - 0.35),
            (r_gem * 0.96, y_maw_top - 0.35),
            (r_gem * 0.92, y_maw_top - 1.25),
            (0.025, y_maw_top - 1.25),
        ]
        maw_parts.append(_build_revolved_manifold_y(collet_prof, n_phi=120))
        gemstone_spec = {
            "enabled": True,
            "mode": "crown_cabochon_bezel",
            "label": "Crown Bezel Cabochon Collet",
            "center_xyz": [0.0, y_gem, 0.0],
            "radius_mm": r_gem,
            "color_hex": "#e11d48",
            "halo_gems": halo_gems,
        }
    elif gemstone_mode == "talon_6_prong":
        r_gem = round(r_maw_rim_inner * 0.44, 2)
        y_gem = round(y_maw_top - 0.95, 2)
        for pi in range(6):
            phi_p = pi * (2.0 * np.pi / 6.0)
            maw_parts.append(
                _build_sculpted_maw_tooth(
                    phi_center=phi_p,
                    r_wall=r_gem * 1.48,
                    y_wall=y_maw_top - 1.10,
                    tooth_width_rad=0.45,
                    tooth_height_mm=1.85,
                    tooth_protrusion_mm=r_gem * 0.62,
                    downward_drop_mm=-0.75,  # Curves upward like a talon claw!
                )
            )
        gemstone_spec = {
            "enabled": True,
            "mode": "talon_6_prong",
            "label": "6-Claw Biomechanical Talon Setting",
            "center_xyz": [0.0, y_gem, 0.0],
            "radius_mm": r_gem,
            "color_hex": "#10b981",
            "halo_gems": halo_gems,
        }

    with_teeth = m3d.Manifold.batch_boolean(maw_parts, m3d.OpType.Add)

    # -------------------------------------------------------------------------
    # 6. HIGH-RES ASTM US RING BORE + COMFORT-FIT + ENGRAVING CUT
    # -------------------------------------------------------------------------
    bore_cutter = m3d.Manifold.cylinder(
        height=top_width * 3.0,
        radius_low=r_inner - 0.025,
        radius_high=r_inner - 0.025,
        circular_segments=n_theta,
        center=True,
    )
    solid_ring = with_teeth - bore_cutter

    if inner_engraving_text:
        engrave_cutter = build_inner_bore_engraving_cutter(
            text=inner_engraving_text,
            r_inner=r_inner,
            band_half_width_z=eff_bottom_width * 0.5,
            orient_fn=_build_oriented_manifold,
            engrave_depth_mm=0.38,
        )
        if engrave_cutter is not None:
            solid_ring = solid_ring - engrave_cutter

    mesh = _manifold_to_trimesh(solid_ring)
    try:
        com = [round(float(v), 3) for v in mesh.center_mass]
    except Exception:
        com = [0.0, 0.0, 0.0]
    anti_spin_ratio = round(float(np.clip(1.0 - (com[1] / max(1.0, bezel_top_y * 0.82)), 0.0, 1.0)), 3)

    return {
        "mesh": mesh,
        "manifold": solid_ring,
        "generator": "sandworm_lattice_ring",
        "design_title": f"Sandworm Lattice Ring ({shank_profile.replace('_', ' ').title()} • {lattice_style.replace('_', ' ').title()})",
        "gemstone_spec": gemstone_spec,
        "parameters": {
            "us_size": us_size,
            "inner_diameter_mm": size_info["inner_diameter_mm"],
            "iso_eu_size": size_info.get("iso_eu_size"),
            "uk_size": size_info.get("uk_size"),
            "jp_size": size_info.get("jp_size"),
            "wide_band_relief_mm": wide_band_relief_mm,
            "center_of_mass_mm": com,
            "anti_spin_balance_ratio": anti_spin_ratio,
            "bezel_outer_diameter_mm": round(bezel_outer_radius * 2.0, 2),
            "crown_height_mm": round(crown_height, 2),
            "bottom_width_mm": round(bottom_width, 2),
            "strut_thickness_mm": round(strut_thickness, 2),
            "inner_band_thickness_mm": round(inner_band_thickness, 2),
            "teeth_tiers": teeth_tiers,
            "teeth_per_tier": teeth_per_tier,
            "tooth_length_scale": round(tooth_length_scale, 2),
            "tooth_arch_curvature": round(tooth_arch_curvature, 2),
            "vortex_swirl_deg": round(vortex_swirl_deg, 2),
            "lattice_density": lattice_density,
            "lattice_rows": lattice_rows,
            "open_throat": open_throat,
            "solid_core_infill": solid_core_infill,
            "infill_recess_depth_mm": round(infill_recess_depth_mm, 2),
            "maw_diameter_ratio": round(maw_ratio, 2),
            "shank_profile": shank_profile,
            "lattice_style": lattice_style,
            "gemstone_mode": gemstone_mode,
            "bezel_border_style": bezel_border_style,
            "comfort_fit_mm": round(comfort_fit_mm, 2),
            "finishing_allowance_mm": round(finishing_allowance_mm, 3),
            "patina_undercut_depth_mm": round(outer_shell_wall, 2),
            "polishing_strut_clearance_mm": round(max(0.95, d_th_window * (r_inner + 2.5)), 2),
            "polishing_spine_clearance_mm": round(max(0.46, (2.0 * math.pi / max(18, teeth_per_tier)) * 2.2 * 0.63), 2),
            "finish_zones": {
                "high_polish_collar": "Stepped Bezel Rim & Inner Comfort Bore",
                "satin_arch_shoulder": "Outer Elliptical Lattice Cage & Arch Borders",
                "oxidized_patina_recess": "Deep Maw Funnel, Interlocking Spines & Internal Vaulted Gallery",
            },
            "inner_engraving_text": inner_engraving_text,
            "gemstone_spec": gemstone_spec,
        },
    }
