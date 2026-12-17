from build123d import *

def make_button_holder() -> Part:
    """button_holder.stl (mm): plate 8.7 x 13 x 3 with a through slot for the button,
    R1 on all vertical edges, 0.6 chamfer around the bottom edges."""
    # 1) Plate: x -4.35..4.35, y -10..3, z 0..3
    plate = Pos(0, -3.5, 0) * Box(8.7, 13, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # 2) Slot for the button stem: x -1.35..1.35, y -10..0, through the full height
    slot = Pos(0, -5.5, -1) * Box(2.7, 11, 5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # (the cutter overshoots -Y so the slot opens at the front face y = -10)
    holder = plate - slot

    # 3) R1 on every vertical edge (4 outer corners, 2 slot-mouth corners, 2 slot-end corners)
    holder = fillet(holder.edges().filter_by(Axis.Z), radius=1.0)

    # 4) 0.6 chamfer around every edge of the bottom face (z = 0)
    bottom_edges = holder.faces().sort_by(Axis.Z)[0].edges()
    holder = chamfer(bottom_edges, length=0.6)
    return holder

if __name__ == "__main__":
    h = make_button_holder()
    bb = h.bounding_box()
    print("volume", round(h.volume, 3))
    print("min", bb.min, "max", bb.max)