from build123d import *

def make_button() -> Part:
    """button.stl: rounded flange + stem with chamfered +Y tip (mm)."""
    # Flange: 4.7 x 0.5 x 2.6, vertical corners rounded R0.2, y from -2.0 to -1.5
    flange = Pos(0, -1.75, 0) * Box(4.7, 0.5, 2.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    flange = fillet(flange.edges().filter_by(Axis.Z), radius=0.2)

    # Stem: 2.7 wide, 2.6 tall, y from -1.5 to 1.5 with 0.4 chamfer on the +Y face edges
    stem = Pos(0, 0, 0) * Box(2.7, 3.0, 2.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tip_edges = stem.faces().sort_by(Axis.Y)[-1].edges()
    stem = chamfer(tip_edges, length=0.4)

    return flange + stem

if __name__ == "__main__":
    b = make_button()
    bb = b.bounding_box()
    print("volume", round(b.volume, 3))
    print("min", bb.min, "max", bb.max)