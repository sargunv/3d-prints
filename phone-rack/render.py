import json
import math as m
import sys
from pathlib import Path

import bpy as b
from mathutils import Vector

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
from layout import CENTERS, EXAMPLE, HUB_START, MIDDLE, SOCKETS, TABLET

b.ops.wm.read_factory_settings(use_empty=True)
sc = b.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 12
sc.cycles.use_denoising = True
sc.render.resolution_x = 1600
sc.render.resolution_y = 1200
sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
sc.world = b.data.worlds.new("studio")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.9, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"


def material(name, col, rough=0.44, metal=0):
    ma = b.data.materials.new(name)
    ma.use_nodes = True
    n = ma.node_tree.nodes["Principled BSDF"]
    n.inputs["Base Color"].default_value = (*col, 1)
    n.inputs["Roughness"].default_value = rough
    n.inputs["Metallic"].default_value = metal
    return ma


pine = material("Deep pine", (0.024, 0.115, 0.118))
warm = material("Shell", (0.77, 0.675, 0.506))
orange = material("Ochre", (0.94, 0.224, 0.036))
black = material("Black", (0.013, 0.018, 0.021))
steel = material("Metal", (0.23, 0.27, 0.29), 0.27, 0.66)
glass = material("Glass", (0.012, 0.031, 0.047), 0.14, 0.31)
blue = material("Blue", (0.025, 0.19, 0.78))
floor = material("Ivory", (0.78, 0.765, 0.71))
group = {}


def obj(o, g, ma):
    group.setdefault(g, []).append(o)
    o.data.materials.append(ma)
    return o


def box(g, pos, dims, r, ma):
    b.ops.mesh.primitive_cube_add(size=1, location=pos)
    o = b.context.object
    o.dimensions = dims
    b.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if r:
        mod = o.modifiers.new("Soft edges", "BEVEL")
        mod.width = r
        mod.segments = 6
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return obj(o, g, ma)


def stl(name, loc, col):
    b.ops.wm.stl_import(filepath=str(root / "CAD" / (name + ".stl")))
    o = b.context.object
    o.location = loc
    mod = o.modifiers.new("Small edge", "BEVEL")
    mod.width = 0.27
    mod.segments = 3
    o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return obj(o, name, col)


def cable(g, pts, r, col):
    cv = b.data.curves.new("Lead", "CURVE")
    cv.dimensions = "3D"
    cv.bevel_depth = r
    cv.bevel_resolution = 5
    spl = cv.splines.new("POLY")
    spl.points.add(len(pts) - 1)
    for p, q in zip(spl.points, pts):
        p.co = (*q, 1)
    o = b.data.objects.new("wire", cv)
    sc.collection.objects.link(o)
    return obj(o, g, col)


def area(pos, power, size):
    b.ops.object.light_add(type="AREA", location=pos)
    o = b.context.object
    o.data.energy = power
    o.data.shape = "DISK"
    o.data.size = size
    o.rotation_euler = (
        (Vector((81, 50, 50)) - o.location).to_track_quat("-Z", "Y").to_euler()
    )


area((-225, -240, 510), 3100000, 360)
area((470, -140, 390), 1900000, 300)
area((80, 420, 370), 2200000, 260)
b.ops.object.camera_add()
cam = b.context.object
sc.camera = cam
cam.data.type = "ORTHO"
cam.data.clip_end = 5000


def shot(name, visible, target, vec, size):
    for g, items in group.items():
        for o in items:
            o.hide_render = g not in visible.split()
    cam.location = Vector(target) + Vector(vec) * 2
    cam.rotation_euler = (-Vector(vec)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size
    sc.render.filepath = str(root / "Images" / (name + ".png"))
    b.ops.render.render(write_still=True)


sand = material("Limestone", (0.62, 0.56, 0.44), 0.55)
obsidian = material("Charcoal", (0.048, 0.057, 0.063), 0.43)
rubber = material("Graphite", (0.023, 0.028, 0.03), 0.54)
lead = material("Cable", (0.021, 0.025, 0.03), 0.45)
led = material("LED", (0.02, 0.49, 0.96))
metal = material("Gunmetal", (0.10, 0.15, 0.16), 0.22, 0.64)
o = stl("Rack", (0, 0, 119), sand)
o.rotation_euler[1] = m.pi / 2
box("room", (65, 60, -5.04), (4000, 4000, 10), 0, floor)
box("hub", (15.8, HUB_START + 63.5, 24.5), (18, 127, 41), 2.6, obsidian)
for y in (HUB_START + 8, HUB_START + 119):
    box("hub", (6.3, y, 24.5), (1, 10, 35), 0.32, black)
for y in (HUB_START + 27.5, HUB_START + 99.5):
    box("hub", (5.8, y, 24.5), (2, 15, 25), 0.32, blue)
for y in SOCKETS:
    box("hub", (24.95, y, 37), (0.5, 4.2, 10), 0.2, black)
    box("hub", (25.2, y, 37), (0.5, 1.1, 7.5), 0.23, steel)
    box("hub", (25.08, y, 18), (0.9, 14, 19), 0.4, metal)
    box(
        "hub",
        (25.65, y, 19),
        (0.6, 1, 4),
        0.25,
        led,
    )
box("cable", (15, 152.5, 30), (7, 24, 12), 1.3, black)
cable(
    "cable",
    [
        (15, 150, 30),
        (15, 181, 30),
        (14, 194, 29),
        (10, 211, 28),
        (0, 240, 22),
        (-20, 275, 11),
        (-45, 316, 3),
        (-75, 390, 3),
        (-100, 620, 3),
        (-180, 980, 3),
    ],
    2.35,
    black,
)
ptslist = json.loads((root / "Checks/paths.json").read_text())


def device(g, dims, pts, col):
    length, height, thickness = dims
    y = pts[-1][1]
    z = 64 + height / 2
    cable(g + "wires", pts, 2.15, col)
    box(g + "wires", (36.8, pts[0][1], 37), (24, 6.5, 11.2), 1.7, col)
    box(g + "wires", (72 + length / 2 + 12, y, z), (24, 6.5, 11.2), 1.55, col)
    box(g, (72, y, z), (length, thickness, height), 3.8, metal)
    box(
        g,
        (72, y - thickness / 2 + 0.22, z),
        (length - 3, 0.54, height - 3),
        0.25,
        black,
    )
    box(
        g,
        (72, y - thickness / 2 - 0.05, z),
        (length - 7, 0.18, height - 7),
        0.08,
        glass,
    )
    if g != "tablet":
        box(
            g,
            (72 - length / 2 + 18, y + thickness / 2 + 1.4, z + height / 2 - 18),
            (29, 3, 28),
            1.3,
            steel,
        )
    for x in (49, 68):
        box(g, (x, y, 64 + height), (14, 2.8, 1.1), 0.5, steel)


for i, y in enumerate(CENTERS):
    groupname = "middle" if i == MIDDLE else "extras" if i % 2 else "phones"
    device(groupname, EXAMPLE[i], ptslist[str(i)], lead)
    for x in (23, 121):
        box("pads", (x, y - 1, 63), (12, 10, 2), 0.8, rubber)
    for x in (22, 120):
        box("pads", (x, y - 6.5, 71), (10, 1, 14), 0.32, rubber)
    for x in (51, 120):
        high = 8 if x == 51 else 28
        box(
            "pads",
            (x, y + 5.5, 64 + high / 2),
            (6 if x == 51 else 10, 3, high),
            0.55,
            rubber,
        )
device("tablet", TABLET, ptslist["tablet"], orange)
# Example lock screen
b.ops.object.text_add(
    location=(70, CENTERS[0] - 1 - EXAMPLE[0][2] / 2 - 0.18, 103.5),
    rotation=(m.pi / 2, 0, 0),
)
t = b.context.object
t.data.body = "09:41"
t.data.size = 22
t.data.align_x = "CENTER"
t.data.align_y = "CENTER"
obj(t, "phones", warm)
daily = "room Rack pads hub cable phones phoneswires"
full = daily + " extras extraswires"
shot("Seven", full + " middle middlewires", (98, 72, 71), (365, -490, 360), 354)
shot("Daily", daily, (94, 72, 74), (315, -490, 237), 350)
shot("Loaded", full + " tablet tabletwires", (95, 72, 112), (310, -490, 227), 436)
shot("Frame", "room Rack pads", (72, 72, 53), (360, -490, 335), 308)
shot(
    "Mount",
    "Rack hub cable phoneswires extraswires tabletwires",
    (104, 72, 42),
    (315, -48, -390),
    370,
)
shot("Tunnel", "Rack hub cable pads room", (72, 72, 53), (490, -48, 44), 272)
shot(
    "Lanes",
    "room Rack pads hub cable phoneswires extraswires middlewires",
    (95, 72, 65),
    (395, -520, 360),
    358,
)
