"""bottom_hr.stl (mm): back plate with the recess for the heart-rate sensor insert."""
from build123d import *

from bottom import make_bottom


def insert_seat():
    """R9.8 outline with two tabs: the insert's flange plus 0.1 clearance."""
    face = (Circle(9.8) + Rectangle(2.2, 21.33)).face()
    inner = face.vertices().filter_by(lambda v: abs(v.X) < 1.5 and 9 < abs(v.Y) < 10)
    face = fillet(inner, radius=0.3)
    outer = face.vertices().filter_by(lambda v: abs(v.X) < 1.5 and abs(v.Y) > 10.5)
    face = fillet(outer, radius=0.5)
    return extrude(Pos(0, 0, 0.4) * face, amount=1.0, dir=(0, 0, 1))


def make_bottom_hr() -> Part:
    disc = Cylinder(11.0, 0.4, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return make_bottom() - disc - insert_seat()