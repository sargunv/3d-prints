"""Check ideal 4.5 mm cable paths at 0.8 mm intervals. Sag and strain need a real trial."""

import json
import math
import sys
from pathlib import Path

import numpy as np
import trimesh
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent))
from layout import CENTERS, EXAMPLE, MIDDLE, SOCKETS, TABLET


def smooth(t):
    return (1 - np.cos(t * math.pi)) / 2


def path(i, length, height, tablet=False, turn=True, offset=0):
    y = CENTERS[i] - 1 + offset
    source = SOCKETS[i]
    hub_x, start_z = 24.8, 37
    x = 72 + length / 2
    z = 64 + height / 2
    n = 490 if tablet else 305
    r = 22
    p = [[hub_x, source, start_z]]
    x0 = hub_x + 40
    if turn and tablet:
        assert i == MIDDLE
        # Take up excess length with a vertical turn in the center lane.
        p.extend(
            [
                [
                    x0 + (102 - x0) * t,
                    source - 4 * smooth(t),
                    start_z + (50 - start_z) * smooth(t),
                ]
                for t in np.linspace(0, 1, 81)
            ]
        )
        p.extend(
            [
                [
                    102 + 20 * math.sin(t),
                    source - 4 + 8 * smooth(t / (2 * math.pi)),
                    30 + 20 * math.cos(t),
                ]
                for t in np.linspace(0, 2 * math.pi, 181)[1:]
            ]
        )
        p.extend(
            [
                [102 + 48 * t, source + 4 + (y - source - 4) * smooth(t), 50]
                for t in np.linspace(0, 1, 81)[1:]
            ]
        )
    else:
        p.extend(
            [
                [x0 + (137 - x0) * t, source + (y - source) * smooth(t), start_z]
                for t in np.linspace(0, 1, 101)
            ]
        )
    q, _, h = p[-1]
    used = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    extra = (n - used - (x - q) - (z - h) - (math.pi - 2) * r) / 2
    if tablet and turn and extra < 28:
        return path(i, length, height, tablet=True, turn=False, offset=offset)
    assert extra >= 25 and z - h >= 2 * r and x + extra > q, (i, length, height, extra)
    a = np.linspace(0, math.pi / 2, 61)
    p.extend([[x + extra + r * math.sin(t), y, h + r - r * math.cos(t)] for t in a])
    p.extend([[x + extra + r * math.cos(t), y, z - r + r * math.sin(t)] for t in a])
    p.append([x, y, z])
    assert abs(np.linalg.norm(np.diff(p, axis=0), axis=1).sum() - n) < 0.01
    return np.asarray(p), extra


def sample(p):
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.array([np.interp(np.arange(0, d[-1], 0.8), d, c) for c in p.T]).T


if __name__ == "__main__":
    rack = trimesh.load_mesh(root.parent / "CAD" / "Rack.stl")
    rack.vertices = np.column_stack(
        (rack.vertices[:, 2], rack.vertices[:, 1], 119 - rack.vertices[:, 0])
    )
    rows = {}
    examples = {}
    # Vary plug center toward each wall for a closed foldable.
    for mode, phones, tablet, turn, offset in [
        ("seven", EXAMPLE, None, False, 0),
        ("tablet", EXAMPLE, TABLET, True, 0),
        ("straight", EXAMPLE, TABLET, False, 0),
        ("large", [(175, 85, 10)] * 7, (285, 190, 10), True, 0),
        ("wide bend", [(149, 68, 9)] * 7, (285, 130, 10), False, 0),
        ("forward", [(158.4, 72.8, 8.9)] * 7, None, False, -2.5),
        ("rearward", [(158.4, 72.8, 8.9)] * 7, None, False, 2.5),
    ]:
        sets = []
        out = []
        for i, phone in enumerate(phones):
            is_tablet = tablet is not None and i == MIDDLE
            l, h, _ = tablet if is_tablet else phone
            p, extra = path(i, l, h, is_tablet, turn, offset * (-1) ** i)
            if mode == "seven" or (mode == "tablet" and is_tablet):
                examples["tablet" if is_tablet else str(i)] = p.tolist()
            u = sample(p)
            sets.append(u)
            clearance = trimesh.proximity.closest_point(rack, u)[1].min() - 2.25
            assert clearance > 0, (mode, i, clearance)
            assert all(b - a < 12 for a, b in cKDTree(u).query_pairs(4.6))
            out.append(
                {
                    "tablet_loop": len(p) > 400,
                    "loaded_width_mm": round(
                        float(p[:, 0].max() + 2.25 - min(0, 72 - l / 2)), 1
                    ),
                    "min_jacket_gap_mm": round(float(clearance), 2),
                    "straight_at_device_mm": round(float(extra), 1),
                }
            )
        dist = min(
            cKDTree(a).query(b)[0].min()
            for j, a in enumerate(sets)
            for b in sets[j + 1 :]
        )
        assert dist > 4.6
        rows[mode] = {"bays": out, "between_jackets_mm": round(float(dist - 4.5), 2)}
        print(
            mode,
            min(r["min_jacket_gap_mm"] for r in out),
            rows[mode]["between_jackets_mm"],
            max(r["loaded_width_mm"] for r in out),
        )
    (root / "paths.json").write_text(json.dumps(examples) + "\n")
    (root / "leads.json").write_text(json.dumps(rows, indent=2) + "\n")
