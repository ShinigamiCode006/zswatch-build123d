"""STAND-INS, NOT MODELS: converts the reference STL into a solid, facet by facet.
Comparing the result with the same STL says nothing about modelling accuracy."""
from pathlib import Path
import trimesh
from build123d import Solid
from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import (BRepBuilderAPI_MakePolygon, BRepBuilderAPI_MakeFace,
                                BRepBuilderAPI_Sewing, BRepBuilderAPI_MakeSolid)
from OCP.TopoDS import TopoDS
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SHELL

STL = Path(__file__).resolve().parent.parent / "Watch-3D" / "stl"


def from_stl(name):
    mesh = trimesh.load(STL / f"{name}.stl")
    sew = BRepBuilderAPI_Sewing(1e-5)
    for tri in mesh.triangles:
        a, b, c = (gp_Pnt(*map(float, p)) for p in tri)
        wire = BRepBuilderAPI_MakePolygon(a, b, c, True).Wire()
        sew.Add(BRepBuilderAPI_MakeFace(wire, True).Face())
    sew.Perform()
    shell = TopExp_Explorer(sew.SewedShape(), TopAbs_SHELL)
    to_shell = getattr(TopoDS, "Shell_s", getattr(TopoDS, "Shell", None))
    return Solid(BRepBuilderAPI_MakeSolid(to_shell(shell.Current())).Solid())


def make_bottom():
    return from_stl("bottom")


def make_bottom_hr():
    return from_stl("bottom_hr")


def make_clock_housing():
    return from_stl("clock_housing")