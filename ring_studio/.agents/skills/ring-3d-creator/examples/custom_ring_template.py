"""
Example Template for Writing Custom Procedural 3D Ring Generators with Manifold3D.
Guarantees 100% watertight 2-manifold CSG output calibrated to any ASTM US Ring Size.
"""

import numpy as np
import trimesh
import manifold3d as m3d
from app.sizing import get_ring_size_info


def generate_custom_ring(us_size: float = 9.0, band_width_mm: float = 6.0, wall_mm: float = 1.8) -> trimesh.Trimesh:
    size_info = get_ring_size_info(us_size)
    r_inner = size_info["inner_radius_mm"]
    r_outer = r_inner + wall_mm

    outer_cyl = m3d.Manifold.cylinder(
        height=band_width_mm,
        radius_low=r_outer,
        radius_high=r_outer,
        circular_segments=96,
        center=True,
    )
    bore_cutter = m3d.Manifold.cylinder(
        height=band_width_mm * 2.0,
        radius_low=r_inner,
        radius_high=r_inner,
        circular_segments=96,
        center=True,
    )

    ring_manifold = outer_cyl - bore_cutter
    m_mesh = ring_manifold.to_mesh()
    return trimesh.Trimesh(
        vertices=np.asarray(m_mesh.vert_properties)[:, :3],
        faces=np.asarray(m_mesh.tri_verts),
        process=False,
    )
