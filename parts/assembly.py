"""ZSWatch mechanical assembly: places each part where ZSWatch-Assembled.step has it (mm).
Placements were fitted from the STL to the matching STEP solid. Electronics, PCB and
wristband are not included."""
from build123d import Compound, Plane, export_step

from button import make_button
from button_holder import make_button_holder
from insert import make_insert
from bottom import make_bottom
from mesh_solids import make_clock_housing   # STAND-IN, not a model


def at(origin, x_dir, z_dir):
    """Placement given by where the part's origin, X axis and Z axis end up."""
    return Plane(origin=origin, x_dir=x_dir, z_dir=z_dir).location


# name: (builder, [placements])
PLACEMENTS = {
    "bottom": (make_bottom, [
        at((-0.616, -9.551, -0.033), (0, 0, 1), (0, 1, 0))]),
    "clock_housing": (make_clock_housing, [
        at((-0.640, -2.842, -0.015), (0, 0, 1), (0, -1, 0))]),
    "insert": (make_insert, [
        at((1.523, -0.349, 0.028), (0, 0, 1), (0, -1, 0))]),
    "button_holder": (make_button_holder, [
        at((11.249, -6.451, 16.940), (-0.86603, 0, 0.5), (0.5, 0, 0.86603))]),
    "button": (make_button, [
        at((-12.517, -5.888, -16.863), (0.81912, 0.00912, -0.57355), (-0.00747, 0.99996, 0.00523)),
        at((11.314, -3.288, -17.040), (-0.81912, 0.00833, -0.57356), (-0.00682, -0.99997, -0.00478)),
        at((11.117, -5.888, 16.863), (-0.81912, 0.00912, 0.57355), (0.00747, 0.99996, -0.00523)),
        at((-12.714, -3.288, 17.040), (0.81912, 0.00833, 0.57356), (0.00682, -0.99997, 0.00478))]),
}


def placed_parts():
    """Yield (name, shape) for every part instance in assembly position."""
    for name, (build, locations) in PLACEMENTS.items():
        shape = build()
        for i, loc in enumerate(locations):
            yield (f"{name}_{i + 1}" if len(locations) > 1 else name), shape.moved(loc)


def make_assembly() -> Compound:
    children = []
    for name, shape in placed_parts():
        shape.label = name
        children.append(shape)
    return Compound(label="ZSWatch", children=children)


if __name__ == "__main__":
    assembly = make_assembly()
    export_step(assembly, "zswatch_assembly.step")
    print("wrote zswatch_assembly.step with", len(assembly.children), "parts")