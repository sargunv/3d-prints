# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["build123d==0.13.0"]
# ///
"""Check the measured Sabrent case against the generated R3 files.
Run with uv run --python 3.13 test_fit.py from the Hub fit folder.
"""

import json
import sys
from pathlib import Path

from build123d import Box, Color, Compound, Pos, export_step, import_step

out = Path(__file__).resolve().parent
cad = out.parents[1] / "CAD"
sys.path.insert(0, str(cad.parent))
import itertools

from layout import HUB_START, SOCKETS

rack = import_step(cad / "Rack.step")


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(
        x1 - x0, y1 - y0, z1 - z0
    )


def overlap(a, b):
    common = a.intersect(b)
    return round(sum(abs(i.volume) for i in common), 5) if common else 0


def save(name, parts):
    target = out / name
    export_step(Compound(children=parts), target)
    check = import_step(target)
    assert check.is_valid and len(check.solids()) == len(parts)


# X from the wall toward the sockets, Y along the hub, Z up from the table.
wall, floor, start = 4.8, 4, HUB_START
length, height, thickness = 127, 41, 19
inset, foot_width, foot_height, foot_thickness = 3, 10, 35, 1
strip_offset, strip_width, strip_height = 20, 15, 25
end = start + length
assert height == 2 * inset + foot_height


def pair(x0, x1, offset, width, h):
    z = floor + (height - h) / 2
    return [
        box(x0, x1, y, y + width, z, z + h)
        for y in (start + offset, end - offset - width)
    ]


results = {}
for mount in [1, 1.5, 2, 3]:
    back = wall + mount
    face = back + thickness - foot_thickness
    case = box(back, face, start, end, floor, floor + height)
    feet = pair(back - foot_thickness, back, inset, foot_width, foot_height)
    strips = pair(wall, back, strip_offset, strip_width, strip_height)
    body = Compound(children=[case, *feet])
    assert all(
        abs(a - b) < 0.001 for a, b in zip(body.bounding_box().size, (19, 127, 41))
    )
    host = box(back + 1, face - 1, end, end + 40, 6, 43)
    plugs = [box(face, face + 40, y - 5, y + 5, 30, 44) for y in SOCKETS]
    # Bounding sweep of the unbonded hub, slid in through the open end.
    sweep = box(back - foot_thickness, face, -length, end, floor, floor + height)
    checks = {
        "body": overlap(rack, case),
        "feet": sum(overlap(rack, f) for f in feet),
        "strips": sum(overlap(rack, t) for t in strips),
        "strips_vs_feet": sum(overlap(f, t) for t in strips for f in feet),
        "adjacent_plug_overlap": [overlap(a, b) for a, b in itertools.pairwise(plugs)],
        "insertion": overlap(rack, sweep),
        "host_clear_zone": overlap(rack, host),
        "plug_zones": [overlap(rack, p) for p in plugs],
    }
    assert all(not any(v) if isinstance(v, list) else v == 0 for v in checks.values())
    gap = min(f.distance_to(t) for f in feet for t in strips)
    assert abs(gap - 7) < 0.001
    results[str(mount)] = {
        "face_x": face,
        "foot_clearance": mount - foot_thickness,
        "gap_between_feet": length - 2 * (inset + foot_width),
        "strip_to_foot": round(gap, 3),
        "overlap_mm3": checks,
    }
    if mount == 2:
        rack.label = "Folio R3 - seven bays"
        rack.color = Color(0.77, 0.68, 0.50)
        case.label = "C7 case 127 x 41 x 18"
        case.color = Color(0.35, 0.52, 0.54)
        for n, f in enumerate(feet, 1):
            f.label = f"Rubber foot {n} - 35 x 10 x 1"
            f.color = Color(0.06, 0.07, 0.08)
        for n, t in enumerate(strips, 1):
            t.label = f"Suggested mounting strip {n} - 25 x 15 x 2"
            t.color = Color(0.08, 0.45, 0.94)
        host.label = "Rear cable keep-clear zone - estimated"
        host.color = Color(0.4, 0.45, 0.55)
        for n, p in enumerate(plugs, 1):
            p.label = f"Lead {n} - estimated clearance zone"
            p.color = Color(0.88, 0.40, 0.18)
        save("C7-with-feet.step", [case, *feet])
        save("R3-hub-fit.step", [rack, case, *feet, *strips, host, *plugs])
(out / "fit-results.json").write_text(json.dumps(results, indent=2) + "\n")
print(results["2"])
