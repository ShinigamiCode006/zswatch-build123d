"""bottom_hr_center.stl (mm): sensor window insert, z -1.4 .. 1.0."""
from build123d import *

RISE = 0.7          # sloped pocket walls run from z = -0.5 to z = 0.2
Z0, Z1 = -0.5, 0.2


def box(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=Align.MIN)


def cyl(r, z0, z1):
    return Pos(0, 0, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def taper(bottom, top, z0, z1):
    """Ruled solid between two rectangles given as (x0, x1, y0, y1)."""
    def rect(r, z):
        x0, x1, y0, y1 = r
        return Wire.make_polygon([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], close=True)
    return loft([Face(rect(bottom, z0)), Face(rect(top, z1))], ruled=True)


def base_ring():
    """R9.7 flange with two R0.4-blended tabs and a 0.2 bottom chamfer."""
    face = (Circle(9.7) + Rectangle(2.0, 21.2)).face()
    face = fillet(face.vertices().filter_by(lambda v: abs(v.X) < 1.5 and abs(v.Y) > 9), radius=0.4)
    ring = extrude(Pos(0, 0, -1.4) * face, amount=1.0, dir=(0, 0, 1))
    return chamfer(ring.faces().sort_by(Axis.Z)[0].edges(), length=0.2)


def make_bottom_hr_center() -> Part:
    body = base_ring()
    body += cyl(11.0, -0.4, 0.0)
    boss = cyl(8.0, 0.0, 1.0)
    body += chamfer(boss.faces().sort_by(Axis.Z)[-1].edges(), length=0.5)

    body -= cyl(8.65, -1.4, -0.5)                       # underside bore

    # lower window: sloped walls, then vertical
    body -= taper((-2.8, 2.8, -4.455, -1.455), (-2.5, 2.5, -4.155, -1.455), Z0, Z1)
    body -= box(-2.5, 2.5, -4.155, -1.455, Z1, 1.0)

    # upper window: left and top walls slope like the lower one
    ym = 4.455 - 0.3 * (0.4 / RISE)                     # top wall position at z = -0.1
    xm = -2.8 + 0.3 * (0.4 / RISE)                      # left wall position at z = -0.1
    body -= taper((-2.8, 4.7, 1.455, 4.455), (xm, 4.7, 1.455, ym), Z0, -0.1)
    body -= taper((xm, 3.2, 1.455, ym), (-2.5, 2.5, 1.455, 4.155), -0.1, Z1)
    body -= box(-2.5, 2.5, 1.455, 4.155, Z1, 1.0)
    body -= box(2.5, 4.7, -1.145, 1.455, -0.5, -0.1)    # side leg

    body -= box(-1.325, 1.325, -1.455, 1.455, -0.5, -0.2)   # neck between windows
    body -= box(-0.925, 0.925, -1.225, 1.225, -0.2, 1.0)    # centre window

    # side pocket, clipped by the R8.65 bore circle
    body -= box(-7.5, -3.5, 4.2, 6.176, -0.5, -0.2) & cyl(8.65, -0.5, -0.2)
    return body


if __name__ == "__main__":
    p = make_bottom_hr_center()
    print("valid", p.is_valid, "solids", len(p.solids()), "volume", round(p.volume, 3))