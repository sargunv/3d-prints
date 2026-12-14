# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy","scipy","trimesh","rtree"]
# ///
"""Ideal paths in mm. Cable length = distance between fitted shoulders, along the cable.
Checks a 1 mm sampling of cable centers against the printed surfaces and adjacent cables.
These are possible routes, not predictions of cable stiffness or where a hanging wire settles.
"""

from pathlib import Path
import json, math
import numpy as np
from scipy.spatial import cKDTree
import trimesh

ROOT = Path(__file__).resolve().parent


def path(i, length, width, cable, hub_y=79, r=25, turn=False):
    # Coordinates of ports estimated from Plugable photography. Flat cable fan inside the tray.
    x = [23, 52, 81, 110, 139][i]
    a = [37, 52, 81, 110, 125][i]
    z = 18.5
    start_z = z
    if turn:
        assert i == 2
        z += 22
    end_y = 80 - length / 2
    high = 58 + width / 2
    y = np.linspace(53, 7, 101)
    fan = np.array(
        [(x + (a - x) * (1 - math.cos(math.pi * (v - 7) / 46)) / 2, v, z) for v in y]
    )
    extra = np.linalg.norm(np.diff(fan, axis=0), axis=1).sum() - 46
    if turn:
        t = np.linspace(0, 2 * math.pi, 301)
        fan = np.array(
            [
                (
                    101 - 20 * math.cos(v),
                    30 - 20 * math.sin(v),
                    start_z + 22 * v / (2 * math.pi),
                )
                for v in t
            ]
        )
        extra = np.linalg.norm(np.diff(fan, axis=0), axis=1).sum()
    L = (cable - hub_y - extra - end_y - (high - z) - (math.pi - 2) * r) / 2
    assert L + end_y > 30, "Too little straight length at device"
    s = np.linspace(0, math.pi / 2, 81)
    points = np.array(
        [
            (a, hub_y, start_z),
            *fan,
            *[(x, -L - r * math.sin(t), z + r - r * math.cos(t)) for t in s],
            *[(x, -L - r * math.cos(t), high - r + r * math.sin(t)) for t in s],
            (x, end_y, high),
        ]
    )
    return points


def sample(points):
    points = np.asarray(points)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]
    return np.array(
        [np.interp(np.linspace(0, d[-1], math.ceil(d[-1]) + 1), d, c) for c in points.T]
    ).T


def routes(turn=False):
    return [
        path(i, l, w, 500 if i == 2 else 305, turn=turn and i == 2).tolist()
        for i, (l, w) in enumerate(
            [(152, 72), (160, 76), (258, 175), (150, 70), (166, 79)]
        )
    ]


if __name__ == "__main__":
    rack = []
    for name in ("Tray", "Deck", "Hood"):
        m = trimesh.load_mesh(ROOT.parent / "CAD" / (name + ".stl"))
        if name == "Deck":
            m.apply_translation([0, 0, 50])
        if name == "Hood":
            m.vertices = m.vertices[:, [0, 2, 1]] + [0, -118, 0]
        rack.append(m)
    mesh = trimesh.util.concatenate(rack)
    sets = {"illustration": routes(), "optional turn": routes(True)}
    work = ROOT.parents[1] / "work"
    (work / "lines.json").write_text(json.dumps(routes()))
    (work / "turn.json").write_text(json.dumps(routes(True)))
    for mode in ("small", "large", "short wide", "long narrow"):
        a, b = ((140, 65), (220, 130)) if mode == "small" else ((175, 85), (285, 190))
        if mode == "short wide":
            a, b = (140, 85), (220, 190)
        if mode == "long narrow":
            a, b = (175, 65), (285, 130)
        sets[mode + " turn"] = [
            path(i, *(b if i == 2 else a), 500 if i == 2 else 305, turn=i == 2)
            for i in range(5)
        ]
        sets[mode] = [
            path(i, *(b if i == 2 else a), 500 if i == 2 else 305) for i in range(5)
        ]
    checks = {}
    for name, curves in sets.items():
        clouds = [sample(p) for p in curves]
        gap = (
            min(
                cKDTree(a).query(b)[0].min()
                for j, a in enumerate(clouds)
                for b in clouds[j + 1 :]
            )
            - 4.5
        )
        assert gap > 0
        checks[name] = {"min cable gap conservative mm": round(float(gap), 2)}
        for i, cloud in enumerate(clouds):
            radius = 1.75 if i == 2 else 2.25
            # Closest surface to flexible jacket, exclude rigid ends
            wire = cloud[23:-27]
            d = trimesh.proximity.closest_point(mesh, wire)[1].min() - radius
            assert d > 0, (name, i, d)
            checks[name][i + 1] = dict(
                min_jacket_gap_mm=round(float(d), 2),
                forward_mm=round(float(-wire[:, 1].min() + radius), 1),
            )
    (ROOT / "routes.json").write_text(json.dumps(checks, indent=2) + "\n")
    print(checks)
