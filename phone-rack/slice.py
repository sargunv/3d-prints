"""Generate the two A1 mini projects in PLA and PETG, then reopen and slice each."""

import json
import subprocess
from pathlib import Path

base = Path("/Applications/BambuStudio.app/Contents")
profiles = base / "Resources/profiles/BBL"
root = Path(__file__).resolve().parent
work = root.parent / "slicer"
work.mkdir(exist_ok=True)


def preset(kind, name):
    path = next((profiles / kind).rglob(name + ".json"))
    data = json.loads(path.read_text())
    values = preset(kind, data.pop("inherits")) if "inherits" in data else {}
    for template in data.pop("include", []):
        values.update(preset(kind, template))
    return values | data


def save(kind, name, **overrides):
    path = work / (kind + ".json")
    path.write_text(json.dumps(preset(kind, name) | overrides))
    return path


def slice_plate(folder, model, *options):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / (model.stem + ".3mf")
    command = [
        base / "MacOS/BambuStudio",
        "--debug",
        "2",
        *options,
        "--slice",
        "0",
        "--outputdir",
        folder,
        "--export-3mf",
        target.name,
        model,
    ]
    with target.with_suffix(".log").open("w") as log:
        subprocess.run(
            command, cwd=folder, check=True, stdout=log, stderr=subprocess.STDOUT
        )
    result = json.loads((folder / "result.json").read_text())
    assert result["return_code"] == 0 and len(result["sliced_plates"]) == 1
    plate = result["sliced_plates"][0]
    assert len(plate["objects"]) == 1
    print(target, plate["warning_message"])
    return target


bed = "Textured PEI Plate"
machine = save("machine", "Bambu Lab A1 mini 0.4 nozzle", curr_bed_type=bed)
process = save(
    "process",
    "0.20mm Standard @BBL A1M",
    curr_bed_type=bed,
    sparse_infill_pattern="gyroid",
    sparse_infill_density="12%",
    enable_support="0",
    wall_loops="2",
)
for material in ("PLA", "PETG"):
    filament = save("filament", f"Generic {material} @BBL A1M")
    dest = root / "Print"
    if material == "PETG":
        dest /= "PETG"
    dest.mkdir(parents=True, exist_ok=True)
    for name in ("Gauge", "Rack"):
        folder = work / material / name
        project = slice_plate(
            folder,
            root / "CAD" / (name + ".stl"),
            "--load-settings",
            f"{machine};{process}",
            "--load-filaments",
            filament,
            "--orient",
            "0",
            "--arrange",
            "1",
        )
        slice_plate(folder / "reopen", project)
        (dest / project.name).write_bytes(project.read_bytes())
