# Folio R3 · seven-bay phone rack

Park seven bare phones, or put a tablet in bay 4 and keep six phones connected. On four-phone days use 1, 3, 5 and 7 for finger space. Number the bays and the [Sabrent OmniPort C7](https://sabrent.com/products/HB-CUP7) sockets from the front. Each cable goes to the same number.

The frame is 144 × 144 × 119 mm. The extra two bays add 12 mm to the depth of [the five-bay version](https://github.com/sargunv/3d-prints/tree/d1fc7530ca252bc5a5af04f31c31fde51ef9f2af/phone-rack). Allow about 245 mm across with phone cables or up to 405 mm with a tablet, plus room behind for the laptop lead.

**One cable to the laptop.** Use the supplied host lead and leave the PD input empty. Five phones connected in a short check. Seven simultaneous connections and sustained charging remain untested. Switch on only the sockets in use. The hub and bare devices fit the earlier 16 mm test piece. The new 14 mm slots, camera recesses and fully loaded rack have only been checked digitally.

## Build

Run one command in this directory with [uv](https://docs.astral.sh/uv/).

| Command | Output under `build/Folio R3/` |
| --- | --- |
| `uv run --python 3.13 make.py` | STEP models, print-oriented STLs, hub assembly and clearance checks |
| `uv run --python 3.13 make.py --slice` | Also builds and checks A1 mini projects with Bambu Studio on macOS |
| `uv run --python 3.13 make.py --full` | Also renders illustrations and writes the PDF, Markdown guide and a ZIP alongside the folder |

For slicing, install [Bambu Studio](https://bambulab.com/en/download/studio) in Applications. The full build also uses [Blender](https://www.blender.org/) on PATH and the macOS Arial and Andale Mono fonts. Tested with Studio 02.09.02.62 and Blender 5.2.1. The build runs locally and never sends a print. Use the same build option after edits so dependent files stay current.

## Print one part

Open `Print/Rack.3mf` in Bambu Studio. Select your PLA spool, then re-slice at 100% with the solid left end down. Use an A1 mini, 0.4 mm nozzle, textured PEI, 0.20 mm Standard, two walls, 12% gyroid and no supports. For PETG use `Print/PETG/Rack.3mf`. Let the rack cool and stand it upright. Check for rocking, sharp edges and cracks. Keep PLA away from direct sun and heat.

## Assembly

1. Face the low lip toward you. Add four 5 × 12 mm non-slip feet under the corners. Set the disconnected hub on its long edge against the left wall, sockets facing right, switches below. Point the host end toward the rear, about 3.5 mm in from the edge.
2. Try seven slim, flexible 30.5 cm data cables. For a tablet swap lead 4 for a 50 cm cable. Fit plugs and set switches with the hub loose. Feed the leads through the open underside toward the right. Check access and slack before using two removable strips between the rubber feet. See [hub placement](Checks/Hub%20fit/Readme.md).
3. Add two soft 12 × 10 × 2 mm pads per bay about 23 mm from each end, clear of buttons. Face screens toward you, ports right and cameras left. Start with 1 mm felt on the screen side and 3 mm behind. Leave the first 47 mm on the camera side bare. See [lining and dimensions](Checks/Notes.md).
4. Start with one phone and add its neighbors. Check for camera contact, sideways cable pull and phones leaning into each other. Keep the Fold7 shut in an inner slot. Hold the phone and pull the plug straight out before lifting at the dip in the dividers.

![Underside of the C7 with suggested strip positions in blue](Checks/Hub%20fit/placement.svg)

The full build includes `Folio-R3.pdf` and `Build.md` with the parts list, wiring pictures and optional battery check.
