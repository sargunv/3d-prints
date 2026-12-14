# /// script
# requires-python = ">=3.13,<3.14"
# dependencies = ["cadquery-ocp-novtk==8.0.1.1.0", "numpy", "trimesh", "lxml", "networkx"]
# ///
"""Build the Brick case in millimeters. Positive Z points toward the magnet."""

import itertools
from pathlib import Path

import numpy as np
import trimesh
from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import (
    BRepBuilderAPI_MakeEdge,
    BRepBuilderAPI_MakeFace,
    BRepBuilderAPI_MakePolygon,
    BRepBuilderAPI_MakeSolid,
    BRepBuilderAPI_MakeWire,
    BRepBuilderAPI_Sewing,
    BRepBuilderAPI_Transform,
)
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepLib import BRepLib
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.collections import Array1_gp_Pnt, Array2_gp_Pnt
from OCP.Geom import Geom_BezierCurve, Geom_BezierSurface
from OCP.gp import gp_Ax1, gp_Dir, gp_Pnt, gp_Trsf, gp_Vec
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_AsIs, STEPControl_Reader, STEPControl_Writer
from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopLoc import TopLoc_Location
from OCP.TopoDS import TopoDS

# Cavity based on a printed fit gauge. The two rim curves are estimates.
BUILD = Path(__file__).resolve().parent / "build"
HALF = 25.60
RELIEF = 0.55
WALL = 1.75
FACE = 0.8
FRONT = 2.6
SEAT = 14.0
REAR = 16.2
OUT = HALF + WALL
TRACK = 7.0  # half length of each slide
BOSS = 29.8
# Single-sided dovetail with an uninterrupted straight inner guide.
GUIDE = 26.46
RAIL = 28.90
THROAT = 27.98
GAP = 0.05  # Nominal clearance on each side of the key.
HANDLE = 10.5 / 16
CORNER = 16.0
H = 25.0
# All profiles use the same external seat and ledge. The inlet and tip
# vary together to test the uncertain shoulder shape of the actual Brick.
PROFILES = ((25.14, 23.08), (24.90, 22.84), (24.65, 22.60))
FLANGE = 26.25
STEP = 24.72
SHELF = 15.00
NOSE = 24.94


def outline(w, z):
    # Preserve the diagonal corner relief as the outline changes size.
    span = CORNER + (1 - 2**-0.5) / (0.125 + 0.375 * (1 - HANDLE)) * (w - H)
    a = w - span
    handle = span * HANDLE + RELIEF / (0.375 * 2**0.5)
    assert 0 < handle < span
    flat = np.array([[w, -a, z], [w, a, z]])
    corner = np.array([[w, a, z], [w, a + handle, z], [a + handle, w, z], [a, w, z]])
    return flat, corner


def patches(row):
    pair = [outline(*pt) for pt in row]
    rot = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]])
    for i in range(4):
        for q in zip(*pair):
            yield np.array(q) @ np.linalg.matrix_power(rot, i)


def cap(pt):
    wire = BRepBuilderAPI_MakeWire()
    for net in patches([pt]):
        pts = Array1_gp_Pnt(1, net.shape[1])
        for i, p in enumerate(net[0], 1):
            pts.SetValue(i, gp_Pnt(*p))
        wire.Add(BRepBuilderAPI_MakeEdge(Geom_BezierCurve(pts)).Edge())
    return BRepBuilderAPI_MakeFace(wire.Wire()).Face()


def patch_face(net):
    n, m, _ = net.shape
    poles = Array2_gp_Pnt(1, n, 1, m)
    for i, row in enumerate(net, 1):
        for j, p in enumerate(row, 1):
            poles.SetValue(i, j, gp_Pnt(*p))
    return BRepBuilderAPI_MakeFace(Geom_BezierSurface(poles), 1e-7).Face()


def triangulate(solid):
    BRepMesh_IncrementalMesh(solid, 0.006, False, 0.075, True)
    faces = TopExp_Explorer(solid, TopAbs_FACE)
    vertices, triangles = [], []
    while faces.More():
        f = TopoDS.Face(faces.Current())
        loc = TopLoc_Location()
        t = BRep_Tool.Triangulation_s(f, loc)
        start = len(vertices) - 1
        vertices.extend(
            t.Node(i).Transformed(loc.Transformation()).Coord()
            for i in range(1, t.NbNodes() + 1)
        )
        for j in range(1, t.NbTriangles() + 1):
            tri = t.Triangle(j).Get()
            if f.Orientation() == TopAbs_REVERSED:
                tri = tri[::-1]
            triangles.append(tuple(v + start for v in tri))
        faces.Next()
    model = trimesh.Trimesh(vertices, triangles)
    assert model.is_volume and model.is_watertight
    return model


def volume(s):
    p = GProp_GProps()
    BRepGProp.VolumeProperties_s(s, p, 1e-7)
    return p.Mass()


def skin(rows, cap_ends):
    sew = BRepBuilderAPI_Sewing(1e-6)
    for row in rows:
        for net in patches(row):
            sew.Add(patch_face(net))
    if cap_ends:
        for pt in [rows[0][0], rows[-1][-1]]:
            sew.Add(cap(pt))
    sew.Perform()
    assert sew.NbFreeEdges() == 0 and sew.NbMultipleEdges() == 0
    solid = BRepBuilderAPI_MakeSolid(TopoDS.Shell(sew.SewedShape())).Solid()
    assert BRepLib.OrientClosedSolid_s(solid) and BRepCheck_Analyzer(solid).IsValid()
    return solid


def across_y(points, width):
    polygon = BRepBuilderAPI_MakePolygon()
    for x, z in points:
        polygon.Add(gp_Pnt(x, -width / 2, z))
    polygon.Close()
    face = BRepBuilderAPI_MakeFace(polygon.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(0, width, 0)).Shape()


def only_solid(shape):
    solids = TopExp_Explorer(shape, TopAbs_SOLID)
    obj = TopoDS.Solid(solids.Current())
    solids.Next()
    assert not solids.More() and BRepCheck_Analyzer(obj).IsValid()
    return obj


def tray():
    # Support-free front shoulder, straight bore and a flared mouth.
    shoulder = [(OUT - 1.8, 0), (OUT - 0.72, 1.08), (OUT, 2.1), (OUT, 4.35)]
    inside = [
        (HALF, FACE + FRONT),
        (HALF, FACE + FRONT * (1 - HANDLE)),
        (HALF - FRONT * (1 - HANDLE), FACE),
        (HALF - FRONT, FACE),
    ]
    wall = [
        shoulder[-1],
        (OUT, SEAT - 0.5),
        (OUT - 0.5, SEAT),
        (HALF + 0.25, SEAT),
        (HALF, SEAT - 0.25),
        inside[0],
    ]
    body = skin([shoulder, *itertools.pairwise(wall), inside], True)
    # Keep the extra width near the rear. The toe of the ramp blends
    # into the side above the front curve. Both track ends stay open.
    boss = [
        (26.10, 3.8),
        (27.30, 3.8),
        (27.95, 4.95),
        (28.97, 6.26),
        (29.45, 7.05),
        (29.71, 7.75),
        (BOSS, 8.5),
        (BOSS, 13.6),
        (BOSS - 0.4, SEAT),
        (26.10, SEAT),
    ]
    slot = [
        (GUIDE, 8.6),
        (RAIL, 8.6),
        (RAIL, 11.8),
        (THROAT, 12.72),
        (THROAT, 14.5),
        (GUIDE, 14.5),
    ]
    for side in range(4):
        body = fuse(body, spin(across_y(boss, 2 * TRACK), side))
        # Cut only on the entry side beyond the latch, to clear the key
        # as it passes the rounded corner. Keep the exit end accessible.
        body = cut(body, spin(shift(across_y(slot, 27.25), -6.375), side))
        pocket = yz_prism(
            [(3.05, 8.65), (3.95, 7.75), (5.35, 7.75), (6.25, 8.65)], 26.52, 28.84
        )
        body = cut(body, spin(pocket, side))
    return body


def spin(shape, side):
    if not side:
        return shape
    turn = gp_Trsf()
    turn.SetRotation(gp_Ax1(gp_Pnt(0, 0, 0), gp_Dir(0, 0, 1)), side * np.pi / 2)
    return BRepBuilderAPI_Transform(shape, turn, True).Shape()


def shift(shape, dy):
    slide = gp_Trsf()
    slide.SetTranslation(gp_Vec(0, dy, 0))
    return BRepBuilderAPI_Transform(shape, slide, True).Shape()


def yz_prism(points, x0, x1):
    wire = BRepBuilderAPI_MakePolygon()
    for y, z in points:
        wire.Add(gp_Pnt(x0, y, z))
    wire.Close()
    face = BRepBuilderAPI_MakeFace(wire.Wire()).Face()
    return BRepPrimAPI_MakePrism(face, gp_Vec(x1 - x0, 0, 0)).Shape()


def fuse(a, b):
    op = BRepAlgoAPI_Fuse(a, b)
    op.SimplifyResult()
    return only_solid(op.Shape())


def cut(a, b):
    op = BRepAlgoAPI_Cut(a, b)
    op.SimplifyResult()
    return only_solid(op.Shape())


def ring(marks):
    inlet, tip = PROFILES[marks - 1]
    section = [
        (inlet, SEAT),
        (FLANGE, SEAT),
        (FLANGE, SHELF),
        (STEP, SHELF),
        (STEP, REAR - 0.2),
        (STEP - 0.2, REAR),
        (tip, REAR),
        (tip, 15.8),
        (inlet, SEAT),
    ]
    body = skin(list(itertools.pairwise(section)), False)
    # Notches in the outside edge identify the fit before assembly.
    for j in range(marks):
        y = (j - (marks - 1) / 2) * 2.4
        marker = yz_prism(
            [(y - 0.60, 13.8), (y + 0.60, 13.8), (y + 0.60, 15.4), (y - 0.60, 15.4)],
            25.90,
            27.0,
        )
        body = cut(body, marker)
    return body


def key():
    # The dovetail locks under the tray rail. The flat head overlaps the
    # ring ledge, with a short foot above the outside of the tray.
    slope = 11.8 - 0.6 * GAP
    section = [
        (GUIDE + GAP, 10.65),
        (RAIL - GAP, 10.65),
        (RAIL - GAP, slope),
        (THROAT - GAP, slope + RAIL - THROAT),
        (THROAT - GAP, 14.14),
        (THROAT, 14.14),
        (28.06, 14.08),
        (29.64, 14.08),
        (29.64, 15.10),
        (29.44, 15.58),
        (28.82, REAR),
        (NOSE + 0.14, REAR),
        (NOSE, REAR - 0.14),
        (NOSE, 15.10),
        (26.44, 15.10),
        (26.44, 14.14),
        (GUIDE + GAP, 14.14),
    ]
    tongue = shift(across_y(section, 15.2), -1)
    # The solid end is printed on the bed and stops against the outer rail.
    stop = [
        (GUIDE + 0.18, 8.6),
        (29.10, 8.6),
        (29.64, 9.14),
        (29.64, 14.14),
        (GUIDE + 0.18, 14.14),
    ]
    tongue = fuse(tongue, shift(across_y(stop, 1.6), -7.8))
    # Three recessed grooves for sliding the key out.
    for y in [-4.8, -2.8, -0.8]:
        groove = yz_prism(
            [(y - 0.50, 16.3), (y - 0.1, 15.9), (y + 0.1, 15.9), (y + 0.50, 16.3)],
            26.20,
            30.0,
        )
        tongue = cut(tongue, groove)
    # The locator flexes in the gap below the tongue. Its bump rests in
    # the floor pocket once the wide end meets the mouth of the rail.
    blade = [
        (-8.6, 8.9),
        (3.08, 8.9),
        (3.98, 8.0),
        (5.32, 8.0),
        (6.22, 8.9),
        (6.48, 8.9),
        (6.48, 9.76),
    ]
    blade.extend(
        [
            (-5.6 - 0.445 * np.sin(t), 10.205 - 0.445 * np.cos(t))
            for t in np.linspace(0, np.pi, 15)
        ]
    )
    blade.extend([(-5.6, 11), (-8.6, 11)])
    return fuse(tongue, yz_prism(blade, 26.76, 28.60))


def export(name, obj):
    path = BUILD / f"{name}.step"
    writer = STEPControl_Writer()
    writer.Transfer(obj, STEPControl_AsIs)
    assert writer.Write(str(path)) == IFSelect_RetDone
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    check = only_solid(reader.OneShape())
    mesh = triangulate(obj)
    print(name, mesh.bounds, mesh.volume, flush=True)
    assert abs(volume(check) - mesh.volume) < 0.002 * mesh.volume
    return mesh


def main():
    BUILD.mkdir(exist_ok=True)
    body = tray()
    slider = key()
    scene = trimesh.Scene()

    def add(mesh, name, x, y):
        center = mesh.bounds.mean(axis=0)
        offset = [x - center[0], y - center[1], -mesh.bounds[0, 2]]
        scene.add_geometry(
            mesh,
            geom_name=name,
            node_name=name,
            transform=trimesh.transformations.translation_matrix(offset),
        )

    add(export("tray", body), "Four-track tray", 58, 51)
    keys = [spin(slider, i) for i in range(4)]
    for part in keys:
        assert abs(volume(BRepAlgoAPI_Common(body, part).Shape())) < 1e-6

    for marks, (x, y) in enumerate([(122, 51), (58, 116), (122, 116)], 1):
        rim = ring(marks)
        for part in [body, *keys]:
            assert abs(volume(BRepAlgoAPI_Common(part, rim).Shape())) < 1e-6
        label = "1 notch" if marks == 1 else f"{marks} notches"
        add(export(f"ring-{marks}", rim), f"Ring - {label}", x, y)

    mesh = export("key", slider)
    mesh.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    for i in range(4):
        add(mesh.copy(), f"Key {i + 1}", 63 + 18 * i, 157)
    scene.units = "mm"
    scene.export(str(BUILD / "brick-case.3mf"))


if __name__ == "__main__":
    main()
