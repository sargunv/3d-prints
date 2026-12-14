# Folio R2 · phone rack

Four phones stand on their long edges, with a taller middle slot for an occasional tablet. The rack prints in one piece. A [Sabrent OmniPort C7 (HB-CUP7)](https://sabrent.com/products/HB-CUP7) sits under the shelf, with short cables coming out on the right. Connect its host port to the laptop with the supplied USB-C cable. Leave the PD input empty.

The frame is 144 × 132 × 119 mm. Allow about 245 mm across for phones and their cables, up to 405 mm with a tablet, and room behind for the laptop lead.

**Prototype.** Five phones connected together in a short USB check with the laptop on AC. Four answered over wired ADB. Sustained charging, tablet use, physical fit and loaded stability are unverified.

## Build

Run one command in this directory with [uv](https://docs.astral.sh/uv/).

| Command | Output under `build/Folio R2/` |
| --- | --- |
| `uv run --python 3.13 make.py` | STEP models, print-oriented STLs, hub assembly and clearance checks |
| `uv run --python 3.13 make.py --slice` | Also builds and checks A1 mini projects with Bambu Studio on macOS |
| `uv run --python 3.13 make.py --full` | Also renders illustrations and writes the PDF, Markdown guide and a ZIP alongside the folder |

For slicing, install [Bambu Studio](https://bambulab.com/en/download/studio) in Applications. The full build also uses [Blender](https://www.blender.org/) on PATH and the macOS Arial and Andale Mono fonts. Tested with Studio 02.09.02.62 and Blender 5.2.1. The build runs locally and never sends a print. Use the same build option after edits so dependent files stay current.

## Fit and print

1. Start with `Print/Gauge.3mf`. Use Generic PLA or select your actual PLA profile. Both default projects use PLA. For PETG use the matching pair in `Print/PETG/`. For either material use an A1 mini, 0.4 mm nozzle, textured PEI, 0.20 mm Standard, two walls, 12% gyroid, no supports, 100% scale. Re-slice and inspect the preview.
2. Let the gauge cool. Hold the hub on its long edge with the feet against the back of the wide opening. Try both ends and the middle. Expect about 11 mm above it. Check each cased device by hand in the 16 mm gap. Keep hold of it and check buttons and camera bumps.
3. If everything clears, print `Print/Rack.3mf` on its solid left end with the same material and settings. For a different slot width, edit `GAPS` in [the model](CAD/rack.py) and rebuild. The gauge always tests 16 mm. Keep PLA away from heat and direct sun. Unload the rack if it softens, bows or rocks.

## Assembly

1. Face the low lip toward you. Slide the disconnected hub into the left opening. Aim the host end away from you, sockets right, switches below. Check the plugs and switches before adding tape.
2. Try four flexible 30.5 cm data leads and one 50 cm tablet lead. Count sockets from the front and try 1, 2, 4, 6 and 7 in order. Route the leads under the shelf. Leave the middle bay empty on phone-only days. Keep both ends of each lead free of sideways pull.
3. Keep the rubber feet. Fit two removable 15 × 25 mm strips **between** them, about 2 mm thick after pressing. See the [mounting instructions](Checks/Hub%20fit/Readme.md).
4. Add four non-slip feet under the frame and two 12 × 12 × 2 mm soft pads per bay, about 23 mm from each end. Keep buttons clear. Adjust felt on the dividers for about 2 mm total play. Test one device at a time, then adjacent pairs for contact. Hold each device while unplugging it.

![Underside of the C7 with the suggested strip positions in blue](Checks/Hub%20fit/placement.svg)

See the [design notes](Checks/Notes.md) for dimensions, power limits, cable choices and checks. The full build includes the illustrated guide as `Folio-R2.pdf` and `Build.md`.
