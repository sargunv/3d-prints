"""Run from the project directory after generating the STLs. Uses the installed macOS Bambu Studio profiles."""

import json
import subprocess
import zipfile
from pathlib import Path

base = Path("/Applications/BambuStudio.app/Contents")
profiles = base / "Resources/profiles/BBL"
work = Path("build").resolve()
work.mkdir(parents=True, exist_ok=True)


def resolve(kind, name):
    data = json.loads((profiles / kind / (name + ".json")).read_text())
    settings = resolve(kind, data["inherits"]) if "inherits" in data else {}
    for template in data.get("include", []):
        settings.update(resolve(kind, template))
    settings.update(data)
    for k in ("inherits", "include"):
        settings.pop(k, None)
    return settings


for kind, name in [
    ("machine", "Bambu Lab A1 mini 0.4 nozzle"),
    ("process", "0.20mm Standard @BBL A1M"),
    ("filament", "Bambu PLA Basic @BBL A1M"),
]:
    settings = resolve(kind, name)
    if kind == "filament":
        settings.update(
            filament_colour=["#FFFFFF"], default_filament_colour=["#FFFFFF"]
        )
    if kind == "process":
        settings.update(
            enable_support="0",
            brim_type="no_brim",
            curr_bed_type="High Temp Plate",
            elefant_foot_compensation="0.12",
        )
    (work / (kind + ".json")).write_text(json.dumps(settings, indent=2))

# Separate inputs keep the three sizes independently selectable in Studio.
plates = {
    "One-of-each": ["Bin-1x2", "Bin-2x2", "Bin-2x4"],
    "Pins-2x4": ["Pins-2x4"],
    "With-pins": ["With-pins"],
    "Other-row": ["Other-row"],
}

for name, inputs in plates.items():
    out = work / name
    out.mkdir(exist_ok=True)
    project = f"{name}-V5.3-A1-mini.3mf"
    cmd = [
        str(base / "MacOS/BambuStudio"),
        "--load-settings",
        f"{work}/machine.json;{work}/process.json",
        "--load-filaments",
        f"{work}/filament.json",
        "--orient",
        "0",
        "--arrange",
        "1",
        "--slice",
        "0",
        "--outputdir",
        str(out),
        "--export-3mf",
        project,
        *(f"parts/{part}.stl" for part in inputs),
    ]
    with (out / "log").open("w") as log:
        subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True)
    result = json.loads((out / "result.json").read_text())
    assert result["return_code"] == 0 and len(result["sliced_plates"]) == 1
    plate = result["sliced_plates"][0]
    assert len(plate["objects"]) == len(inputs)
    print(project, plate["warning_message"])
    with zipfile.ZipFile(out / project) as z:
        assert z.testzip() is None
        config = json.loads(z.read("Metadata/project_settings.config"))
        print(
            *(
                config[k]
                for k in [
                    "printer_model",
                    "filament_settings_id",
                    "curr_bed_type",
                    "nozzle_diameter",
                    "enable_support",
                ]
            )
        )
        print("\n".join(z.read("Metadata/plate_1.gcode").decode().splitlines()[2:8]))
    Path(project).write_bytes((out / project).read_bytes())
