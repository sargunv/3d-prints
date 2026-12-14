# Folio R2 / Engineering notes

See the [build instructions](../README.md) and [hub placement](Hub%20fit/Readme.md). The full build includes an illustrated PDF and step-by-step Markdown guide.

## Why this shape

Landscape slots put the plugs within reach and let the whole frame print as one piece. The low front lip covers the bottom corners of the first screen. Grip devices in the dips between the divider peaks, and leave space on the right for the exposed cable bends.

A covered design took about 162 × 278 mm and needed opening for each swap. With ports facing down, a 285 mm tablet above an 85 mm cable space would stand 370 mm high. Fixed plugs would also take the force of a tilted phone. With ports facing up, five leads would drape across the screens. This layout trades a little table width for easier access and supports each device on pads.

## Parts

Use four slim 30.5 cm [USB-C phone leads](https://media.startech.com/cms/pdfs/usb2cc1ftncbr_datasheet.pdf) and a 50 cm [tablet lead](https://media.startech.com/cms/pdfs/usb2cc50cm_datasheet.pdf). These examples support USB 2.0 data. Try one before buying a set. Use the correct device plug, a flexible jacket and USB-C on the hub end. Allow 250 g of filament for both prints plus extra for retries.

## What one cable can deliver

During a brief check with the laptop on AC and the hub PD input empty, the Mac saw all five phones together. Four Android devices replied over wired ADB and reported charging. The iPhone was full or charging on hold. This only confirms a short connection. Battery trends, a tablet, laptop battery operation and sleep or reconnect behavior remain untested.

* For example, [Apple](https://www.apple.com/macbook-pro/specs/) lists Thunderbolt 5. [Intel](https://www.intel.com/content/www/us/en/architecture-and-technology/thunderbolt/overview.html) specifies 15 W minimum PC accessory power for Thunderbolt 5. This is a planning reference. It says nothing about what a particular USB hub negotiates or how much reaches its peripherals.
* [USB Type-C specification 2.5, table 4-20](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25) describes different power levels. A device drawing 500 mA at 5 V takes 2.5 W. Four such devices draw 10 W and five draw 12.5 W. At 900 mA each, five need 22.5 W. A charging mode of 1.5 A per device would require 37.5 W. All of those figures exclude hub consumption and losses. Neither equal sharing nor a particular charging mode is assured.
* [Sabrent HB-CUP7](https://sabrent.com/products/HB-CUP7) has seven switched USB-C data ports and a separate optional input for extra power. Leave that input empty. The maker's powered charging claims require an external supply. They do not establish what this rack can deliver. A custom circuit could distribute a limited current differently but could not supply missing energy. An input rating for charging a laptop also tells you nothing about the laptop's output.
* The [four-port StarTech alternative](https://media.startech.com/cms/pdfs/hb30cm4ab_datasheet.pdf) explicitly rates up to 15 W shared, depending on the source. Its [drawing](https://media.startech.com/downloads/image/HB30CM4AB_Diagram.pdf) shows the sockets. It cannot connect five devices simultaneously. It has a short, fixed lead. Try that reach with the laptop in place. Its mounting surface is the flat side against the shelf.
* If stable power is essential, use your actual workload as the acceptance test. A phone can show “charging” while the battery still drains. A charger-free rack has no power of its own once unplugged. Host sleep behavior varies. The option to connect a wall supply is deliberately excluded from this build.

## Geometry and wire routing

All dimensions below are in mm. X points right from the left wall, Y back away from the low lip, Z up from the bottom before adding feet.

* The hub shelf runs from X 4.8 to 59. Its floor is at Z 4 and ceiling at Z 56. Both ends open for the host lead. The C7 measures 127 × 41 × 19 including two 1 mm feet. With a 2 mm mounting strip and the case resting on its long edge, the socket face is at X 24.8. The model uses a roughly 15 mm socket spacing and a socket row centered at Z 37. Allow loose placement before bonding. With the laptop end at the rear, positions 1, 2, 4, 6 and 7 line up roughly with the five lanes. Substitute a neighboring socket if needed, preserving order. If buttons reset each session, check access under the rack before committing to adhesive.
* The device centers are Y 16, 41, 66, 91 and 116. Seat height is 62 plus a 2 mm pad. The weight rests on two pads per device. Place the soft side strips toward the top of the divider peaks to limit leaning. Keep the strips clear of cameras. Check each pair at their worst inward lean. If the devices touch, adjust the felt or leave a gap. Keep the tablet centered. Test it alone, then one outer phone alone, before filling the rack. A sideways pull can overturn it. There is no rated load or tested drop resistance.
* The checks in `fit.json` include the rack against upright device blocks, two candidate hub envelopes, the cable exit and sample plug blocks. These tests check available room inside the rack. They cannot establish compatibility with a real case or actual socket locations. The raw printed surfaces do not include the felt shown in the pictures.
* The checks in `leads.json` model 305 mm between fitted plug shoulders for the phones and 490 mm for the tablet. The cable jacket is modeled as 4.5 mm across, sampled every 0.8 mm. The calculation checks the rack, adjacent cables and self-crossing. It uses a 22 mm bend radius outside the rack and an optional 20 mm radius tablet turn inside. The turn is skipped when it leaves under 28 mm straight at the tablet. This space may still be too little for your plug. Check the flexible sleeve by hand. If an end pushes sideways, use a gentler bend, move the device slightly left or choose a longer cable. Avoid pressing a connector into a tight bend.
* With the optional turn, the illustrated 258 × 174 mm tablet needs about 312 mm of table width. At the large end the turn may be too tight. Use the straight route with extra space instead. Values are calculated examples. Loose cords will sag. The paths exclude the laptop lead. Soft removable cord clips inside the tunnel are optional if the leads stray. Leave leads free to slide and keep them away from feet and switch faces.

## Reproducing the digital checks

Use the [build commands](../README.md). Generated models and reports are under `build/Folio R2/`. The STEP models stand as used. The rack STL rests on its solid left end. Edit the five values of `GAPS` from front to rear, between 14 and 18 mm, then rebuild and re-slice. The gauge retains its original 16 mm gap.

The [hub check](Hub%20fit/test_fit.py) imports the STEP files and tests both feet, strip placement, the insertion path, sample plugs and the host exit. The [cable check](leads.py) also supplies the paths for the illustrations. Socket positions and cable bends are estimates. A real case, stiff sleeve or off-center socket can change the fit.

The slicing step generates both materials using installed presets and reopens each 3MF. Studio 02.09.02.62 can warn that separate machine_full and process_full files are missing on reopen. The [plate check](plates.py) verifies the embedded printer, material, bed, support, infill, height and layer settings and compares the repeat slice. See `Checks/plates.json` for estimates. Inspect the preview for your own spool before printing.

## Optional test log

Repeat with the hub loose, then mounted. Use USB devices only when checking wired ADB. Turn off wireless debugging for the test if you might mistake a wireless connection for a cabled one. From the project folder, `python3 Checks/battery.py` runs read-only ADB queries and prints results locally. If the USB identifiers are missing, use the Android debugging guide and verify each physical connection manually.

| Device | Port in use | Battery start | 30 min | Remained visible | Reconnected | No strain or heat |
|---|---|---|---|---|---|---|
| Front | 1 | | | | | |
| Second | 2 | | | | | |
| Tablet | 4 | | | | | |
| Fourth | 6 | | | | | |
| Rear | 7 | | | | | |

[Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) · [ADB guide](https://developer.android.com/tools/adb) · [Bambu Studio](https://bambulab.com/en/download/studio)
