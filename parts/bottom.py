"""bottom.stl (mm): watch back plate with strap lugs, USB ledge, bosses and pins."""
from build123d import *


def cyl(x, y, r, z0, z1):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def plate():
    """1.4 thick waisted outline with a 0.8 chamfer round the top."""
    a, b, c = (11.306, 21.64), (12.292, 20.807), (16.282, 10.567)
    edges = [
        Line((-a[0], a[1]), a),
        ThreePointArc(a, (11.952, 21.404), b),
        ThreePointArc(b, (13.763, 15.482), c),
        ThreePointArc(c, (19.407, 0), (c[0], -c[1])),
        ThreePointArc((c[0], -c[1]), (13.763, -15.482), (b[0], -b[1])),
        ThreePointArc((b[0], -b[1]), (11.952, -21.404), (a[0], -a[1])),
        Line((a[0], -a[1]), (-a[0], -a[1])),
        ThreePointArc((-a[0], -a[1]), (-11.952, -21.404), (-b[0], -b[1])),
        ThreePointArc((-b[0], -b[1]), (-13.763, -15.482), (-c[0], -c[1])),
        ThreePointArc((-c[0], -c[1]), (-19.407, 0), (-c[0], c[1])),
        ThreePointArc((-c[0], c[1]), (-13.763, 15.482), (-b[0], b[1])),
        ThreePointArc((-b[0], b[1]), (-11.952, 21.404), (-a[0], a[1])),
    ]
    solid = extrude(Face(Wire(edges)), amount=1.4, dir=(0, 0, 1))
    return chamfer(solid.faces().sort_by(Axis.Z)[-1].edges(), length=0.8)


def usb_ledge():
    side = [(-18.673, 0.9), (-21.34, 0.9), (-22.64, 1.81), (-22.64, 2.25), (-18.673, 2.25)]
    top = [(-7.5, -18.673), (7.5, -18.673), (7.5, -21.14), (6.0, -22.64),
           (-6.0, -22.64), (-7.5, -21.14)]
    profile = Face(Wire.make_polygon([(-7.5, y, z) for y, z in side], close=True))
    outline = Face(Wire.make_polygon([(x, y, 0) for x, y in top], close=True))
    return extrude(profile, amount=15, dir=(1, 0, 0)) & extrude(outline, amount=3, dir=(0, 0, 1))


def lug(x):
    """Arched strap lug, 3 thick, 0.5 chamfer on both faces, with a pin hole."""
    y0, y1 = 18.14, 21.14

    def p(dx, z):
        return (x + dx, y0, z)

    arch = Face(Wire([
        Line(p(2.5, 1.1), p(2.5, 2.85)),
        ThreePointArc(p(2.5, 2.85), p(0, 5.35), p(-2.5, 2.85)),
        Line(p(-2.5, 2.85), p(-2.5, 1.1)),
        Line(p(-2.5, 1.1), p(2.5, 1.1)),
    ]))
    body = extrude(arch, amount=y1 - y0, dir=(0, 1, 0))
    edges = [e for e in body.edges()
             if (abs(e.center().Y - y0) < 1e-6 or abs(e.center().Y - y1) < 1e-6)
             and e.center().Z > 1.11]
    body = chamfer(edges, length=0.5)
    hole = Pos(x, (y0 + y1) / 2, 2.85) * Cylinder(1.15, 5, rotation=(90, 0, 0))
    return body - hole


def pin(x, y):
    """R0.85 locating pin with a 45 degree lead-in on its -Y side."""
    post = cyl(x, y, 0.85, 1.4, 3.3)
    wedge = Face(Wire.make_polygon(
        [(x - 1, y - 0.85, 2.7), (x - 1, y - 0.25, 3.3), (x - 1, y - 0.25, 4),
         (x - 1, y - 2, 4), (x - 1, y - 2, 2.7)], close=True))
    return post - extrude(wedge, amount=2, dir=(1, 0, 0))


def make_bottom() -> Part:
    body = plate() + usb_ledge() + lug(-8.0) + lug(8.0)
    for x in (-13.5, 13.5):
        for y in (-8.791, 8.791):
            body += cyl(x, y, 1.5, 1.4, 2.3)
    for x, y in ((-17.0, 0.0), (9.314, 13.22), (7.914, -16.827)):
        body += pin(x, y)
    return body