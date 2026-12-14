import json, pathlib

P = pathlib.Path("/Applications/BambuStudio.app/Contents/Resources/profiles/BBL")
for category, name in [
    ("machine", "Bambu Lab A1 mini 0.4 nozzle"),
    ("process", "0.20mm Standard @BBL A1M"),
    ("filament", "Generic PETG @BBL A1M"),
]:

    def resolve(n):
        p = next((P / category).rglob(n + ".json"))
        d = json.loads(p.read_text())
        v = resolve(d.pop("inherits")) if "inherits" in d else {}
        for inc in d.pop("include", []):
            v.update(resolve(inc))
        return v | d

    d = resolve(name)
    if category == "process":
        d.update(
            curr_bed_type="Textured PEI Plate",
            sparse_infill_pattern="gyroid",
            sparse_infill_density="12%",
            enable_support="0",
        )
    if category == "machine":
        d.update(curr_bed_type="Textured PEI Plate")
    print(d["name"], d.get("filament_type"), len(str(d.get("machine_start_gcode"))))
    pathlib.Path("work/" + category + ".json").write_text(json.dumps(d, indent=2))
