# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["build123d==0.13.0", "trimesh>=4,<6"]
# ///
"""Folio / R3. Run via make.py.
Coordinates in use: X left to right, Y front to back, Z up. Millimeters.
The STL is turned onto the solid left end for printing. STEP is standing as used.
"""

import json
import sys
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
sys.path.insert(0, str(OUT.parent))
from layout import CENTERS, GAP, MIDDLE, PHONES, RELIEF, SOCKETS
from layout import DEPTH as D

L = 144
BASE = 62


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
            1.25,
        )
    return rail


def divider(a, b, h):
    # The slope uphill toward the right end stays below 45 degrees in print.
    # The front lip is low so the first screen stays visible.
    z = BASE + h
    valley = BASE + max(3, h - 32)
    v = min(h - 3, 32)
    rib = profile(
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
    if a == 0:
        return rib
    # A rear camera faces the next rib. Leave the first 42 mm open an
    # extra 3 mm, then taper back over 5 mm so the cut needs no support.
    assert b - a - RELIEF >= 2.5
    relief = Polygon(
        (-1, a - 1),
        (47, a - 1),
        (47, a),
        (42, a + RELIEF),
        (-1, a + RELIEF),
        align=None,
    )
    return rib.cut(Pos(0, 0, BASE - 1) * extrude(relief, amount=h + 2))


def make():
    # The solid left end is also the hub's mounting surface and print bed face.
    parts = [
        block(0, 4.8, 0, D, 0, BASE),
        block(0, L, 0, D, 56, BASE),
        block(0, 59, 0, D, 0, 4),
    ]
    for y in (0, D - 6):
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
        wall = Pos(0, y, 0) * extrude(Plane.XZ * face, amount=6, dir=(0, 1, 0))
        parts.append(wall)
    limits = [0] + [c + s * GAP / 2 for c in CENTERS for s in (-1, 1)] + [D]
    for a, b, h in zip(limits[::2], limits[1::2], (20, 42, 42, 57, 57, 42, 42, 35)):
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


def check(p):
    clear = {}

    def test(body, name):
        common = p.intersect(body)
        v = sum(abs(k.volume) for k in common) if common else 0
        assert v < 0.001, (name, v)
        clear[name] = round(v, 4)

    for j, y in enumerate(CENTERS):
        # Test a 10 mm body, positioned 1 mm toward the front. Also
        # check a 5.5 mm camera at the rear limit of a lined slot.
        test(block(-15.5, 159.5, y - 6, y + 4, 64, 149), f"phone {j + 1}")
        test(block(-15.5, 42, y + 4, y + 9.5, 64, 149), f"camera {j + 1}")
        # 7 x 12 mm plug, +/-2.5 mm port offsets and 24 mm grip.
        test(block(146.8, 170.8, y - 7, y + 5, 92, 113), f"device plug {j + 1}")
        if j == MIDDLE:
            test(block(-70.5, 214.5, y - 6, y + 4, 64, 254), "tablet")
        test(
            block(24.8, 64.8, SOCKETS[j] - 5, SOCKETS[j] + 5, 30, 44),
            f"hub plug {j + 1}",
        )
    for length, height, thickness in PHONES.values():
        assert length <= 175 and height <= 85 and thickness <= 8.9
        assert (
            72 - length / 2 + 40 + 4 < 42
        )  # 40 mm camera zone with 4 mm lengthwise shift
        assert 72 + length / 2 > L  # port protrudes past the frame
    return clear


if __name__ == "__main__":
    p = make()
    assert p.is_valid and len(p.solids()) == 1
    export_step(p, OUT / "Rack.step")
    assert import_step(OUT / "Rack.step").is_valid
    printing = Pos(BASE + 57, 0, 0) * p.rotate(Axis.Y, -90)
    export_stl(printing, OUT / "Rack.stl", tolerance=0.025, angular_tolerance=0.1)
    m = trimesh.load_mesh(OUT / "Rack.stl")
    assert m.is_volume and len(m.split(only_watertight=False)) == 1
    assert m.extents.round(3).tolist() == [119, D, L]
    report = {
        "Rack": {
            "mm_in_use": [round(v, 2) for v in p.bounding_box().size],
            "mm_on_bed": m.extents.round(3).tolist(),
            "watertight": bool(m.is_watertight),
            "triangles": len(m.faces),
        },
        "bare_phones_mm": PHONES,
        "overlap_mm3": check(p),
    }
    (OUT.parent / "Checks" / "fit.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)
