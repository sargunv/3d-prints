# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["build123d==0.13.0", "trimesh>=4,<6"]
# ///
"""Folio 5 | run with uv run folio.py. Millimetres. Front left table corner is (0,0,0).
Exports the parts in print orientation, assembly STEP and a mesh/geometry audit.
To tune fit, edit the five GAPS (14..18) then regenerate and reslice the STLs.
"""

from pathlib import Path
import json
import trimesh
from build123d import (
    Plane,
    Polygon,
    RectangleRounded,
    Pos,
    Compound,
    extrude,
    fillet,
    export_step,
    export_stl,
    import_step,
    Color,
    Axis,
)

ROOT = Path(__file__).resolve().parent
W, D, SEAT, DECK = 162, 160, 50, 6
CENTERS = (23, 52, 81, 110, 139)
GAPS = (16, 16, 16, 16, 16)
PINS = [(x, y) for x in (5.5, 156.5) for y in (13, 147)]
assert all(14 <= g <= 18 for g in GAPS)


def slab(x0, y0, x1, y1, z, h, r=1):
    sketch = RectangleRounded(x1 - x0, y1 - y0, r)
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, z) * extrude(sketch, amount=h)


def soften_top(s, r):
    return fillet(s.edges().group_by(Axis.Z)[-1], r)


def pin(x, y, z, cut=False):
    if cut:
        return slab(x - 2.9, y - 5.9, x + 2.9, y + 5.9, z - 1, DECK + 2, 2.7)
    return soften_top(slab(x - 2, y - 5, x + 2, y + 5, z, 4, 1.8), 0.8)


def bend_slot(x):
    # Round root and lead-in. Open above, so no connector has to fit the slot.
    p = Polygon(
        (x - 3, 14),
        (x + 3, 14),
        (x + 3, 46),
        (x + 7, 50),
        (x + 7, 53),
        (x - 7, 53),
        (x - 7, 50),
        (x - 3, 46),
        align=None,
    )
    p = fillet([v for v in p.vertices() if v.Y < 15], 2.95)
    return Pos(0, 8, 0) * extrude(Plane.XZ * p, amount=10, dir=(0, -1, 0))


def comb(w, h, centers, r):
    block = slab(0, 0, w, 6, 0, h, r).cut(*[bend_slot(x) for x in centers])
    # round both faces along the wire paths
    edges = [
        e
        for e in block.edges()
        if e.bounding_box().size.Y < 0.01
        and e.bounding_box().min.Z >= 13.9
        and e.center().Z < 49.99
        and any(abs(e.center().X - x) < 7 for x in centers)
    ]
    return fillet(edges, 1.2)


def tray():
    # Build a U-section with an open back. The side ribs end flush at the seat.
    floor = slab(0, 0, W, D, 0, 3.2, 7)
    slots = [slab(x - 4, 95, x + 4, 141, -1, 6, 3.9) for x in range(41, 122, 16)]
    slots += [slab(x - 4, 24, x + 4, 56, -1, 6, 3.9) for x in (18, 47, 76, 105, 134)]
    floor = floor.cut(*slots)
    # Round shell corners. Place the comb between two continuous corner posts.
    shell = slab(0, 0, W, D, 0, SEAT, 7) - slab(
        10.8, 6, W - 10.8, D + 10, -1, SEAT + 2, 3
    )
    shell -= slab(12, -5, W - 12, 10, -1, SEAT + 2, 0.5)
    front = Pos(11, 0, 0) * comb(140, SEAT, [x - 11 for x in CENTERS], 0.45)
    # Open side ventilation and finger grip between corner posts.
    shell = shell.cut(
        *[
            slab(x - 9, y - 4, x + 9, y + 4, 10, 44, 1)
            for x in (5, 157)
            for y in range(32, 129, 16)
        ]
    )
    parts = [shell, front] + [pin(x, y, SEAT) for x, y in PINS]
    # Clear pocket x=14..148, y=76..157. Rear and front lips only at corners.
    for left in (True, False):
        a, b = (7, 14) if left else (148, 155)
        for y in (79, 143):
            parts.append(slab(a, y, b, y + 11, 3.2, 11, 1))
        a, b = (9, 25) if left else (137, 153)
        for y in (73, 157):
            parts.append(slab(a, y, b, y + 3, 3.2, 7, 1))
    # Front stop inner face y=76
    return floor.fuse(*parts).clean()


def fin(a, b, h):
    # Each peak restrains the side of a device. A low waist gives finger access.
    outline = [
        (20, 6),
        (20, h - 13),
        (30, h),
        (48, h),
        (74, 19),
        (86, 19),
        (112, h),
        (130, h),
        (140, h - 13),
        (140, 6),
    ]
    face = Polygon(*outline, align=None)
    face = fillet([v for v in face.vertices() if v.Y > 6], 5)
    s = Pos(a, 0, 0) * extrude(Plane.YZ * face, amount=b - a, dir=(1, 0, 0))
    return fillet(
        [
            e
            for e in s.edges()
            if e.bounding_box().size.X < 0.001 and e.center().Z > 6.01
        ],
        2.8,
    )


def deck():
    top = slab(0, 0, W, D, 0, DECK, 7)
    cuts = [pin(x, y, 0, True) for x, y in PINS]
    cuts += [
        slab(x - 4, y, x + 4, y + length, -1, 9, 3.9)
        for x in CENTERS
        for y, length in ((9, 18), (61, 38), (133, 18))
    ]
    limits = (
        [0.8]
        + [x + s * g / 2 for x, g in zip(CENTERS, GAPS) for s in (-1, 1)]
        + [161.2]
    )
    rails = [
        fin(a, b, h)
        for a, b, h in zip(limits[::2], limits[1::2], (59, 59, 74, 74, 59, 59))
    ]
    return top.cut(*cuts).fuse(*rails).clean()


def hood():
    # Printed face down. Local X = width, Y = installed height, Z = depth.
    # Free-standing front screen. Leave an open 40 mm channel for the tablet.
    face = slab(0, 0, 162, 116, 0, 3, 7) - slab(61, 10, 101, 130, -1, 6, 5)
    shell = slab(0, 0, 162, 116, 0, 104, 7) - slab(3, -10, 159, 113, -1, 106, 4)
    shell -= slab(61, 80, 101, 130, -1, 106, 1)
    # The side walls stand on flat edges. A shallow bottom rail ties them together.
    rail = slab(2, 0, 160, 3, 0, 30, 1)
    runners = [slab(x, 0, x + 3, 10, 0, 104, 1) for x in (0, 159)]
    return face.fuse(shell, rail, *runners).clean()


def gauge():
    # Two separate pieces on one plate. Includes a clearance hole, gap and cord notch.
    base = slab(0, 0, 46, 28, 0, 3.2, 3)
    base = base.fuse(comb(46, 50, [23], 1), pin(7, 17, 3.2)).clean()
    cap = slab(0, 0, 46, 21, 0, 6, 2) - pin(7, 10, 0, True)
    cap = cap.fuse(
        *[soften_top(slab(x, 1, x + 6, 20, 6, 20, 2), 1.5) for x in (12, 34)]
    ).clean()
    return Compound(children=[base, Pos(0, 36, 0) * cap])


def test_assembly(lower, upper, screen):
    # Intersections of solids, not just axis-aligned bounding boxes.
    def clear(a, b, label):
        overlap = a.intersect(b)
        v = sum(abs(t.volume) for t in overlap) if overlap else 0
        assert v < 0.001, (label, v)
        return round(v, 4)

    out = {"deck vs tray": clear(lower, upper, "deck vs tray")}
    hub = slab(15, 77, 147, 156, 3.2, 31, 0.3)
    out["132 x 79 x 31 hub vs rack"] = clear(lower + upper, hub, "hub")
    for i, x in enumerate(CENTERS):
        length, height = (285, 190) if i == 2 else (175, 85)
        test = slab(x - 6.5, 80 - length / 2, x + 6.5, 80 + length / 2, 56, height, 0.5)
        out[f"13 mm device {i + 1} vs deck"] = clear(upper, test, i)
        out[f"device {i + 1} vs hood"] = clear(screen, test, i)
        plug = slab(75, 43, 87, 77, 8, 18, 0.3)
        offset = (-44, -29, 0, 29, 44)[i]
        out[f"USB plug {i + 1} vs tray"] = clear(lower, Pos(offset, 0, 0) * plug, i)
        wire = slab(x - 2.5, -10, x + 2.5, 25, 16, 5, 0.5)
        out[f"cord {i + 1} vs comb"] = clear(lower, wire, i)
    return out


if __name__ == "__main__":
    report = {}
    for name, make in [
        ("Gauge", gauge),
        ("Tray", tray),
        ("Deck", deck),
        ("Hood", hood),
    ]:
        print(name, flush=True)
        p = make()
        n = 2 if name == "Gauge" else 1
        assert p.is_valid and len(p.solids()) == n
        export_step(p, ROOT / (name + ".step"))
        assert import_step(ROOT / (name + ".step")).is_valid
        export_stl(p, ROOT / (name + ".stl"), tolerance=0.035, angular_tolerance=0.14)
        mesh = trimesh.load_mesh(ROOT / (name + ".stl"))
        assert mesh.is_volume and len(mesh.split(only_watertight=False)) == n
        assert max(mesh.extents) < 170
        report[name] = dict(
            mm=mesh.extents.round(2).tolist(),
            solids=n,
            watertight=bool(mesh.is_watertight),
            triangles=len(mesh.faces),
            cad_volume_cm3=round(p.volume / 1000, 2),
        )
        if name == "Tray":
            lower = p
        if name == "Deck":
            upper = Pos(0, 0, SEAT) * p
        if name == "Hood":
            screen = Pos(0, -118, 0) * p.rotate(Axis.X, 90).mirror(Plane.XZ)
    lower.label = "Cable tray"
    upper.label = "Device deck"
    lower.color = Color(0.16, 0.24, 0.26)
    upper.color = Color(0.83, 0.78, 0.67)
    export_step(Compound(children=[lower, upper]), ROOT / "Folio-5.step")
    screen.label = "Optional cover"
    screen.color = lower.color
    export_step(
        Compound(children=[lower, upper, screen]), ROOT / "Folio-5-covered.step"
    )
    report["intersection mm3"] = test_assembly(lower, upper, screen)
    print(report)
    (ROOT.parent / "Checks" / "geometry.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
