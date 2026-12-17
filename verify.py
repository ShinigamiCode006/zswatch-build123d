"""Symmetric-difference validation: |A-B| + |B-A| between a build123d part and its reference STL.

Both shapes are converted to triangle meshes and the boolean ops run in manifold3d,
which is robust on meshes (OpenCASCADE booleans against STL-derived solids are not).
"""
import sys, tempfile, os
from pathlib import Path
import trimesh
from build123d import export_stl

def built_to_mesh(part, tol=0.001, ang_tol=0.05):
    """Tessellate a build123d shape finely and return a trimesh."""
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "built.stl")
        export_stl(part, p, tolerance=tol, angular_tolerance=ang_tol)
        m = trimesh.load(p)
    m.merge_vertices()
    return m

def mesh_volume(m):
    return 0.0 if m is None or len(m.faces) == 0 else abs(m.volume)

def sym_diff(built_mesh, ref_mesh):
    a_minus_b = trimesh.boolean.difference([built_mesh, ref_mesh], engine="manifold")
    b_minus_a = trimesh.boolean.difference([ref_mesh, built_mesh], engine="manifold")
    return mesh_volume(a_minus_b), mesh_volume(b_minus_a)

def verify(name, built, stl_path):
    ref = trimesh.load(stl_path)
    bm = built_to_mesh(built)
    va, vb = sym_diff(bm, ref)
    sd = va + vb
    print(f"{name:<18} ref={ref.volume:10.3f}  built={bm.volume:10.3f}  "
          f"A-B={va:8.4f}  B-A={vb:8.4f}  symdiff={sd:8.4f}  ({100*sd/ref.volume:.4f}% of ref)")
    return sd

if __name__ == "__main__":
    sys.path.insert(0, "parts")
    from button import make_button
    from button_holder import make_button_holder
    from insert import make_insert
    S = Path("Watch-3D/stl")
    verify("button", make_button(), S / "button.stl")
    verify("button_holder", make_button_holder(), S / "button_holder.stl")
    verify("insert", make_insert(), S / "insert.stl")