# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = ["numpy","scipy","trimesh","rtree"]
# ///
"""Sample ideal paths in mm, including a loose turn for the tablet under the shelf.
This checks fit of circular cable jackets. It cannot predict sag or strain.
"""

import json
import math
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parent


def smooth(t):
    return (1 - np.cos(t * math.pi)) / 2


def path(i, length, height, turn=True, alt=False):
    y = [16, 41, 66, 91, 116][i]
    source = ([24, 52, 0, 80, 108] if alt else [16, 31, 61, 91, 106])[i]
    hub_x, start_z = (55, 16) if alt else (24.8, 37)
    x = 72 + length / 2
    z = 64 + height / 2
    n = 490 if i == 2 else 305
    r = 22
    p = [[hub_x, source, start_z]]
    if turn and i == 2:
        # One vertical turn inside its own lane. Shift sideways to avoid crossing itself.
        p.extend(
            [
                [
                    52 + 50 * t,
                    source + (62 - source) * smooth(t),
                    start_z + (50 - start_z) * smooth(t),
                ]
                for t in np.linspace(0, 1, 81)
            ]
        )
        p.extend(
            [
                [
                    102 + 20 * math.sin(t),
                    62 + 8 * smooth(t / (2 * math.pi)),
                    30 + 20 * math.cos(t),
                ]
                for t in np.linspace(0, 2 * math.pi, 181)[1:]
            ]
        )
        p.extend(
            [[102 + 48 * t, 70 - 4 * smooth(t), 50] for t in np.linspace(0, 1, 81)[1:]]
        )
    else:
        x0 = hub_x + 40
        p.extend(
            [
                [x0 + (137 - x0) * t, source + (y - source) * smooth(t), start_z]
                for t in np.linspace(0, 1, 101)
            ]
        )
    q, _, h = p[-1]
    used = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    # Solve for the length of the two straight pieces to either side of the bend.
    extra = (n - used - (x - q) - (z - h) - (math.pi - 2) * r) / 2
    if i == 2 and turn and extra < 28:
        return path(i, length, height, False)
    assert extra >= 25 and z - h >= 2 * r and x + extra > q, (i, length, height, extra)
    a = np.linspace(0, math.pi / 2, 61)
    p.extend([[x + extra + r * math.sin(t), y, h + r - r * math.cos(t)] for t in a])
    p.extend([[x + extra + r * math.cos(t), y, z - r + r * math.sin(t)] for t in a])
    p.append([x, y, z])
    return np.asarray(p), extra


def sample(p):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.array([np.interp(np.arange(0, d[-1], 0.8), d, c) for c in p.T]).T


def example():
    return [
        path(i, l, h)[0].tolist()
        for i, (l, h) in enumerate(
            [(157, 74), (166, 79), (258, 174), (150, 72), (160, 76)]
        )
    ]


if __name__ == "__main__":
    rack = trimesh.load_mesh(root.parent / "CAD" / "Rack.stl")
    rack.vertices = np.column_stack(
        (rack.vertices[:, 2], rack.vertices[:, 1], 119 - rack.vertices[:, 0])
    )
    (root / "paths.json").write_text(json.dumps(example()) + "\n")
    rows = {}
    for mode in ("C7", "C7 straight tablet", "four-port"):
        for case, phones, tablet in [
            ("example", (157, 74), (258, 174)),
            ("small", (140, 65), (220, 130)),
            ("large", (175, 85), (285, 190)),
            ("short wide", (140, 85), (220, 190)),
            ("long narrow", (175, 65), (285, 130)),
        ]:
            sets = []
            out = {}
            for i in range(5):
                if i == 2 and mode == "four-port":
                    continue
                wh = tablet if i == 2 else phones
                p, extra = path(i, *wh, turn=mode == "C7", alt=mode == "four-port")
                u = sample(p)
                sets.append(u)
                clearance = trimesh.proximity.closest_point(rack, u)[1].min() - 2.25
                assert clearance > 0, (mode, case, i, clearance)
                # A near self-crossing would be most likely in the tablet loop
                nearby = cKDTree(u).query_pairs(4.6)
                assert all(b - a < 12 for a, b in nearby)
                left = min(0, 72 - wh[0] / 2)
                out[i + 1] = {
                    "tablet_loop": bool(i == 2 and len(p) > 400),
                    "loaded_width_mm": round(float(p[:, 0].max() + 2.25 - left), 1),
                    "min_jacket_gap_mm": round(float(clearance), 2),
                    "straight_at_device_mm": round(float(extra), 1),
                }
            dist = min(
                cKDTree(a).query(b)[0].min()
                for j, a in enumerate(sets)
                for b in sets[j + 1 :]
            )
            assert dist > 4.6
            rows[mode + " " + case] = out
    (root / "leads.json").write_text(json.dumps(rows, indent=2) + "\n")
    for k, v in rows.items():
        print(k, v[1], v.get(3))
