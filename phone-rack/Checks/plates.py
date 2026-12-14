"""Check saved Bambu Studio projects with Python 3.10+. No connection to the printer."""

import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
report = {}


def check(project, material, height):
    with ZipFile(project) as z:
        assert z.testzip() is None
        settings = json.loads(z.read("Metadata/project_settings.config"))
        plate = json.loads(z.read("Metadata/plate_1.json"))
        header = z.read("Metadata/plate_1.gcode")[:1000].decode(errors="ignore")
        assert settings["printer_model"] == "Bambu Lab A1 mini"
        assert (
            "A1 mini" in settings["machine_start_gcode"]
            and len(settings["machine_start_gcode"]) > 5000
        )
        assert settings["filament_type"] == [material]
        assert settings["filament_settings_id"] == [f"Generic {material} @BBL A1M"]
        assert settings["wall_loops"] == "2"
        assert settings["curr_bed_type"] == "Textured PEI Plate"
        assert settings["enable_support"] == "0" and settings["layer_height"] == "0.2"
        assert (
            settings["sparse_infill_pattern"] == "gyroid"
            and settings["sparse_infill_density"] == "12%"
        )
        assert round(plate["nozzle_diameter"], 5) == 0.4
        x, y, u, v = plate["bbox_all"]
        assert min(x, y, 180 - u, 180 - v) > 5
        assert float(re.search(r"max_z_height: (\S+)", header)[1]) == height
        n = float(re.search(r"weight \[g\] : (\S+)", header)[1])
        assert n > 0
        return {
            "model_bounds_mm": [round(i, 2) for i in (x, y, u, v)],
            "estimated_g": n,
            "time": re.search("total estimated time: (.+)", header)[1],
            "layers": int(re.search("layer number: (.+)", header)[1]),
            "printer": settings["printer_model"],
            "filament": settings["filament_settings_id"],
            "plate": settings["curr_bed_type"],
            "process": settings["print_settings_id"],
            "version": header.splitlines()[1].strip("; "),
        }


for material, folder in [
    ("PLA", root.parent / "Print"),
    ("PETG", root.parent / "Print/PETG"),
]:
    report[material] = {}
    for name, height in [("Gauge", 12), ("Rack", 144)]:
        project = folder / (name + ".3mf")
        result = check(project, material, height)
        if "--compare" in sys.argv:
            reopened = (
                root.parents[1] / "slicer" / material / name / "reopen" / project.name
            )
            repeat = check(reopened, material, height)
            for key in ("layers", "printer", "filament", "plate", "process"):
                assert repeat[key] == result[key], (key, repeat, result)
            assert abs(repeat["estimated_g"] - result["estimated_g"]) < 0.1
        report[material][name] = result
(root / "plates.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
