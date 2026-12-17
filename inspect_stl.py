import trimesh
from pathlib import Path

STL_DIR = Path("Watch-3D/stl")

print(f"{'part':<20}{'X':>8}{'Y':>8}{'Z':>8}{'volume':>12}{'tris':>8}  watertight")
print("-" * 75)
for f in sorted(STL_DIR.glob("*.stl")):
    m = trimesh.load(f)
    x, y, z = m.extents
    print(f"{f.stem:<20}{x:8.2f}{y:8.2f}{z:8.2f}{m.volume:12.2f}{len(m.faces):8d}  {m.is_watertight}")
    print(f"{'':<20}min={m.bounds[0].round(2)}  max={m.bounds[1].round(2)}  bodies={len(m.split(only_watertight=False))}")
