# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["build123d==0.13.0", "trimesh>=4,<6"]
# ///
"""Folio / R2. Run uv run --python 3.13 rack.py.
Coordinates in use: X left to right, Y front to back, Z up. Millimeters.
The STL is turned onto the solid left end for printing. STEP is standing as used.
"""

import json
from pathlib import Path

import trimesh
from build123d import (
    Axis,
    Box,
    Plane,
    Polygon,
    Pos,
    export_step,
    export_stl,
    extrude,
    fillet,
    import_step,
)

OUT = Path(__file__).resolve().parent
D = 132
L = 144
BASE = 62
CENTERS = (16, 41, 66, 91, 116)
GAPS = (16, 16, 16, 16, 16)
assert all(14 <= g <= 18 for g in GAPS)


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def profile(outline, y, w, radius, round_outer=True):
    face = Polygon(*outline, align=None)
    if radius:
        face = fillet(
            [v for v in face.vertices() if v.X > 0.1 and v.Y > BASE + 1], radius
        )
    rail = Pos(0, y, 0) * extrude(Plane.XZ * face, amount=w, dir=(0, 1, 0))
    if round_outer:
        rail = fillet(
            [
                e
                for e in rail.edges()
                if e.bounding_box().size.Y < 0.001
                and e.center().Z > BASE + 0.1
                and e.center().X > 0.01
            ],
            2.2,
        )
    return rail


def divider(a, b, h):
    # The slope uphill toward the right end stays below 45 degrees in print.
    # The front lip is low so the first screen stays visible.
    z = BASE + h
    valley = BASE + max(3, h - 32)
    v = min(h - 3, 32)
    return profile(
        [
            (0, BASE),
            (0, z - 7),
            (15, z),
            (26, z),
            (26 + v * 1.18, valley),
            (L - 26 - v * 1.18, valley),
            (L - 26, z),
            (L - 15, z),
            (L, z - 7),
            (L, BASE),
        ],
        a,
        b - a,
        4 if h < 25 else 7,
    )


def make():
    # The solid left end is also the hub's mounting surface and print bed face.
    parts = [
        block(0, 4.8, 0, D, 0, BASE),
        block(0, L, 0, D, 56, BASE),
        block(0, 59, 0, D, 0, 4),
    ]
    for y in (0, D - 7):
        # open ends for the hub. Two sloping edges meet without a horizontal roof.
        face = Polygon(
            (0, 0),
            (L, 0),
            (L, 62),
            (0, 62),
            (0, 56),
            (59, 56),
            (89, 30),
            (59, 4),
            (0, 4),
            align=None,
        )
        face = fillet([v for v in face.vertices() if abs(v.X - 59) < 0.1], 10)
        wall = Pos(0, y, 0) * extrude(Plane.XZ * face, amount=7, dir=(0, 1, 0))
        parts.append(wall)
    limits = [0] + [c + s * g / 2 for c, g in zip(CENTERS, GAPS) for s in (-1, 1)] + [D]
    for a, b, h in zip(limits[::2], limits[1::2], (18, 41, 57, 57, 41, 30)):
        parts.append(divider(a, b, h))
    p = parts[0].fuse(*parts[1:]).clean()
    # ease the foot edges at the two far corners
    p = fillet(
        [
            e
            for e in p.edges().filter_by(Axis.Y)
            if e.center().X > L - 0.01 and e.center().Z < 0.01
        ],
        5,
    )
    return p


def gauge():
    # a cross section of the hub opening with a sample gap above it
    return (
        block(0, 59, 0, 12, 0, 4)
        .fuse(
            block(0, 4.8, 0, 12, 0, 62),
            block(0, 59, 0, 12, 56, 62),
            block(0, 6, 0, 12, 62, 78),
            block(22, 28, 0, 12, 62, 78),
        )
        .clean()
    )


def check(p):
    clear = {}

    def test(body, name):
        common = p.intersect(body)
        v = sum(abs(k.volume) for k in common) if common else 0
        assert v < 0.001, (name, v)
        clear[name] = round(v, 4)

    test(block(6, 30, -7, 139, 5, 54), "oversize bar 146 x 49 x 24")
    test(block(6, 56, -1.5, 133.5, 6, 26), "StarTech 135 x 50 x 20")
    test(block(8, 29, 125, 165, 17, 39), "host cable exit")
    for j, y in enumerate(CENTERS):
        a, b = (285, 190) if j == 2 else (175, 85)
        test(
            block(72 - a / 2, 72 + a / 2, y - 6.5, y + 6.5, 64, 64 + b),
            f"device {j + 1}",
        )
        test(block(24, 56, y - 6, y + 6, 28, 44), f"hub plug {j + 1}")
    return clear


if __name__ == "__main__":
    report = {}
    for name, fn in [("Gauge", gauge), ("Rack", make)]:
        p = fn()
        assert p.is_valid and len(p.solids()) == 1
        export_step(p, OUT / (name + ".step"))
        assert import_step(OUT / (name + ".step")).is_valid
        printing = p.rotate(Axis.Y, -90)
        printing = (
            Pos(BASE + 57, 0, 0) * printing
            if name == "Rack"
            else Pos(0, 78, 0) * p.rotate(Axis.X, 90)
        )
        export_stl(
            printing, OUT / (name + ".stl"), tolerance=0.025, angular_tolerance=0.1
        )
        m = trimesh.load_mesh(OUT / (name + ".stl"))
        assert (
            m.is_volume
            and len(m.split(only_watertight=False)) == 1
            and max(m.extents) < 165
        )
        report[name] = {
            "mm_in_use": [round(v, 2) for v in p.bounding_box().size],
            "mm_on_bed": m.extents.round(3).tolist(),
            "watertight": bool(m.is_watertight),
            "triangles": len(m.faces),
        }
        if name == "Rack":
            report["overlap_mm3"] = check(p)
    (OUT.parent / "Checks" / "fit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
