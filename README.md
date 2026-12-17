# ZSWatch: build123d Models (work in progress)

Parametric [build123d](https://build123d.readthedocs.io) models of ZSWatch enclosure
parts, built from scratch (boxes, extrusions, fillets, chamfers, lines and arcs) and
validated against the reference STLs from
[ZSWatch/Watch-3D](https://github.com/ZSWatch/Watch-3D).

## Validation

Symmetric difference = |A − B| + |B − A|, where A is my model and B is the
reference STL. Curves are flat triangles in the STL, so a tiny residual is expected.

| Part | Symmetric difference (mm³) | % of volume |
|---|---|---|
| button | 0.0010 | 0.0037% |
| button_holder | 0.0158 | 0.0065% |
| insert | 0.1011 | 0.0099% |

Remaining parts (bottom_hr_center, bottom, bottom_hr, clock_housing) and the full
assembly are in progress.

## Run

```bash
pip install build123d trimesh manifold3d numpy shapely
git clone https://github.com/ZSWatch/Watch-3D.git
python3 verify.py
```
