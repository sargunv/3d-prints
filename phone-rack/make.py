# /// script
# requires-python = ">=3.12,<3.15"
# dependencies = ["build123d==0.13.0", "trimesh>=4,<6", "rtree", "scipy", "numpy", "reportlab>=4", "pillow"]
# ///
"""Build a self-contained copy with CAD, optional plates and illustrated guide."""

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

root = Path(__file__).resolve().parent
out = root / "build" / "Folio R2"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument(
    "--slice",
    action="store_true",
    help="also generate both materials in Bambu Studio on macOS",
)
parser.add_argument(
    "--full",
    action="store_true",
    help="also slice, render in Blender and package the illustrated guide",
)
args = parser.parse_args()

# Run the same sources that ship in the archive. Keep slicer logs outside it.
sources = [
    "make.py",
    "slice.py",
    "render.py",
    "guide.py",
    "README.md",
    "CAD/rack.py",
    "Checks/battery.py",
    "Checks/leads.py",
    "Checks/plates.py",
    "Checks/Notes.md",
    "Checks/Hub fit/test_fit.py",
    "Checks/Hub fit/Readme.md",
    "Checks/Hub fit/placement.svg",
]
for name in sources:
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(root / name, target)


def run(script, *options):
    subprocess.run([sys.executable, script, *options], cwd=out, check=True)


run("CAD/rack.py")
run("Checks/Hub fit/test_fit.py")
run("Checks/leads.py")
if args.slice or args.full:
    run("slice.py")
    run("Checks/plates.py", "--compare")
if args.full:
    (out / "Images").mkdir(exist_ok=True)
    subprocess.run(
        [
            "blender",
            "--background",
            "--factory-startup",
            "--python-exit-code",
            "1",
            "--python",
            "render.py",
        ],
        cwd=out,
        check=True,
    )
    run("guide.py")
    outputs = [
        "Folio-R2.pdf",
        "Build.md",
        "Checks/fit.json",
        "Checks/leads.json",
        "Checks/paths.json",
        "Checks/plates.json",
        "Checks/Hub fit/fit-results.json",
        "Checks/Hub fit/R2-hub-fit.step",
        "Checks/Hub fit/C7-with-feet.step",
    ]
    for part in ("Gauge", "Rack"):
        outputs.extend(
            [
                f"CAD/{part}.step",
                f"CAD/{part}.stl",
                f"Print/{part}.3mf",
                f"Print/PETG/{part}.3mf",
            ]
        )
    for view in ("Daily", "Frame", "Lanes", "Loaded", "Mount", "Test", "Tunnel"):
        outputs.append(f"Images/{view}.png")
    files = sorted(sources + outputs)
    manifest = Path("SHA256SUMS.txt")
    (out / manifest).write_text(
        "".join(
            f"{hashlib.sha256((out / name).read_bytes()).hexdigest()}  {name}\n"
            for name in files
        )
    )
    with ZipFile(out.with_suffix(".zip"), "w", ZIP_DEFLATED) as archive:
        for name in files + [manifest]:
            archive.write(out / name, Path(out.name) / name)
print(out)
