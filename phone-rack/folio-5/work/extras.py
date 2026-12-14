import bpy as b, math as m, json, os
from mathutils import Vector
from pathlib import Path

root = Path.cwd()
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
    b.ops.wm.stl_import(filepath=str(root / "Folio/CAD" / (name + ".stl")))
    o = b.context.object
    o.location = loc
    if name == "Hood":
        o.rotation_euler[0] = m.pi / 2
        o.scale.z = -1

    o.modifiers.new("Normals", "WEIGHTED_NORMAL")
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


stl("Tray", (0, 0, 0), pine)
stl("Deck", (0, 0, 50), warm)
stl("Hood", (0, -118, 0), pine)
stl("Gauge", (0, 0, 0), pine)
box("room", (80, 0, -5.04), (4000, 4000, 10), 0, floor)
box("hub", (81, 117, 16), (127, 76.2, 25.4), 2, black)
box("hub", (81, 117, 28.8), (94, 58, 1.4), 0.65, black)
for x in (37, 52, 66.5, 81, 95.5, 110, 125):
    box("hub", (x, 78.8, 18.5), (6.8, 1, 14), 0.45, steel)
    box("hub", (x, 78.1, 18.5), (5.9, 1, 13.1), 0.35, black)
    box("hub", (x + 0.8, 77.5, 18.5), (1.9, 1, 11), 0.3, blue)
for x in (75, 108):
    box("hub", (x, 169, 16), (11, 30, 12), 2, black)
    cable(
        "hub",
        [
            (x, 181, 16),
            (x, 202, 16),
            (x + 2, 224, 15),
            (x + 8, 248, 12),
            (x + 22, 280, 8),
            (x + 42, 321, 3),
            (x + 190, 620, 3),
        ],
        2.5,
        black,
    )
for i, (x, l, w, pts) in enumerate(
    zip(
        [23, 52, 81, 110, 139],
        [152, 160, 258, 150, 166],
        [72, 76, 175, 70, 79],
        json.load(open("work/lines.json")),
    )
):
    g = "tablet" if i == 2 else "phones"
    col = orange if i == 2 else black
    a = pts[0][0]
    cable(
        "wires" + g,
        [p for p in pts if p[1] >= -35 and p[2] < 45] + [(pts[-1][0], -34, 18.5)],
        1.75 if i == 2 else 2.25,
        col,
    )
    box("wires" + g, (a, 67.6, 18.5), (8.2, 22.9, 15.3), 1.35, col)
    box("tip" + g, (x, 80 - l / 2 - 13.5, 58 + w / 2), (6.4, 27, 12), 1.4, col)
    box(g, (x, 80, 58 + w / 2), (9.5, l, w), 4.4, steel)
    box(g, (x + 4.54, 80, 58 + w / 2), (0.9, l - 5, w - 5), 0.4, glass)
    for yy in (40, 120):
        box("pads", (x, yy, 57), (12, 12, 2), 0.8, black)
        for side in (-1, 1):
            box("pads", (x + side * 7.2, yy, 80), (1.6, 14, 32), 0.65, black)
    for yy in (106, 118):
        box(g, (x, yy, 58 + w), (2.8, 9, 1), 0.45, steel)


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
            o.hide_render = g != "room" and g not in visible.split()
    cam.location = Vector(target) + Vector(vec) * 2
    cam.rotation_euler = (-Vector(vec)).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = size
    sc.render.filepath = str(root / "Folio/Images" / (name + ".png"))
    b.ops.render.render(write_still=True)


shot("Rack", "Tray Deck pads", (81, 80, 57), (310, -390, 320), 344)
shot("Routing", "Tray hub wiresphones wirestablet", (81, 75, 18), (0, -70, 410), 271)
for o in group["wirestablet"]:
    if o.type == "CURVE":
        group["hidden"] = [o]
pts = json.load(open("work/turn.json"))[2]
cable(
    "turn",
    [p for p in pts if p[1] >= -35 and p[2] < 45] + [(81, -34, 40.5)],
    1.75,
    orange,
)
shot("Slack", "Tray hub wiresphones wirestablet turn", (81, 75, 18), (0, -70, 410), 271)
for o in group["Deck"] + group["pads"]:
    o.location.z += 85
shot(
    "Assembly",
    "Tray hub wiresphones wirestablet turn pads Deck",
    (81, 73, 95),
    (260, -425, 300),
    412,
)
