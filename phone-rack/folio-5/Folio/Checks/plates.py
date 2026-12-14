"""Check saved Bambu Studio projects with Python 3.10+. No connection to the printer."""

from pathlib import Path
from zipfile import ZipFile
import json, re

root = Path(__file__).resolve().parent
report = {}
for name, height in [("Gauge", 50), ("Tray", 54), ("Deck", 74), ("Hood", 104)]:
    with ZipFile(root.parent / "Print" / (name + ".3mf")) as z:
        assert z.testzip() is None
        settings = json.loads(z.read("Metadata/project_settings.config"))
        plate = json.loads(z.read("Metadata/plate_1.json"))
        header = z.read("Metadata/plate_1.gcode")[:1000].decode(errors="ignore")
        assert settings["printer_model"] == "Bambu Lab A1 mini"
        assert (
            "A1 mini" in settings["machine_start_gcode"]
            and len(settings["machine_start_gcode"]) > 5000
        )
        assert settings["filament_type"] == ["PETG"]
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
        report[name] = dict(
            model_bounds_mm=[round(i, 2) for i in (x, y, u, v)],
            estimated_g=n,
            time=re.search("total estimated time: (.+)", header)[1],
            layers=int(re.search("layer number: (.+)", header)[1]),
            printer=settings["printer_model"],
            filament=settings["filament_settings_id"],
            plate=settings["curr_bed_type"],
            process=settings["print_settings_id"],
            version=header.splitlines()[1].strip("; "),
        )
(root / "plates.json").write_text(json.dumps(report, indent=2) + "\n")
print(report)
