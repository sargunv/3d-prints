# Folio R3 · fit and wiring

[Build instructions](../README.md) · [Mounting the hub](Hub%20fit/Readme.md) · [Dimensions used by the model](../layout.py)

## Bare phone sizes

Published body dimensions in millimeters. The Moto examples are the two 2024 models used in the earlier USB check. The illustrated lineup repeats two sizes to show seven occupied slots.

| Phone | Length | Width | Thickness |
| --- | ---: | ---: | ---: |
| [Moto G 5G (2024)](https://www.gsmarena.com/motorola_moto_g_(2024)-12866.php) | 164.4 | 75 | 8.2 |
| [Moto G Play (2024)](https://www.gsmarena.com/motorola_moto_g_play_(2024)-12798.php) | 163.8 | 75 | 8.3 |
| [Pixel 8](https://support.google.com/pixelphone/answer/7158570?hl=en) | 150.5 | 70.8 | 8.9 |
| [iPhone 16 Pro](https://support.apple.com/en-us/121031) | 149.6 | 71.5 | 8.25 |
| [Galaxy Z Fold7, closed](https://www.samsung.com/uk/business/smartphones/galaxy-z/galaxy-z-fold7-blue-shadow-256gb-sm-f966bdbbeub/) | 158.4 | 72.8 | 8.9 |

## Protecting the glass

The earlier 16 mm test piece cleared the hub and bare devices. In R3 the distance between slot centers is 19.5 mm. Each opening is 14 mm wide. The leftmost 42 mm opens to 17 mm for the cameras, then narrows over 5 mm. Center each phone lengthwise with the screen toward the low lip. Even the shortest listed phone overhangs by 2.8 mm on the plug side. Keep the Fold7 closed in an inner bay like 5. Check where its hinge and buttons rest.

Place two soft bottom pads per bay, clear of buttons. Use the following starting points for felt strips. Measure from the left edge of the rack. Keep each strip on a flat face and trim it below the curved top.

| Side | Thickness | Strip centers from left |
| --- | ---: | --- |
| Screen | 1 mm | 22 and 120 mm, on the peaks |
| Back | 3 mm | 51 and 120 mm, clear of the camera recess |

Cut the back strip at 51 mm about 6 mm wide and 8 mm tall. The divider slopes down here. Use longer strips at the right peak for support. The lining leaves 10 mm clear, about 1.1 to 1.8 mm of total movement before compression. Adjust until the device lifts freely and cannot tip into its neighbor. Check lenses, switches and buttons by hand. Adjust bay 4 separately for a tablet.

The [CAD check](../CAD/rack.py) uses a 175 × 85 × 10 mm phone block at all seven positions and a 285 × 190 × 10 mm tablet block in the middle. It separately checks a raised camera extending 5.5 mm beyond the rear lining plane, leaving 0.5 mm to the plastic. The assumed camera zone covers the first 40 mm of each phone plus 4 mm of lengthwise movement toward the plug. Actual bumps and port offsets vary. This check assumes upright devices and gives no guarantee against contact during a tilt.

## Routing the cables

Use seven slim [30.5 cm USB-C data leads](https://media.startech.com/cms/pdfs/usb2cc1ftncbr_datasheet.pdf) and optionally a [50 cm tablet lead](https://media.startech.com/cms/pdfs/usb2cc50cm_datasheet.pdf) in place of lead 4. These examples use USB 2.0 data. Try two adjacent plugs before buying a full set.

The [hub model](Hub%20fit/test_fit.py) estimates 15 mm socket spacing, with the first center 27 mm from the rack front. Moving the hub 5 mm rearward from centered lines up the fourth socket with bay 4. Actual socket positions and switch access need a dry fit. Number sockets from the front in physical order.

The [cable model](leads.py) samples 4.5 mm jackets every 0.8 mm, with 305 mm between fitted ends for phones and 490 mm for the tablet. It reserves 40 mm straight at the hub and uses 22 mm outside bend radii. Alternating port shifts of ±2.5 mm test adjacent plugs bending toward each other. The optional 40 mm diameter tablet loop is skipped if it leaves less than 28 mm straight at the tablet. Keep cables free to slide. Use a straight route if a sleeve pulls or the cable resists bending.

## What one cable can deliver

During a brief check with the laptop on AC and the hub PD input empty, the Mac saw all five phones together. Four Android devices replied over wired ADB and reported charging. The iPhone was full or charging on hold. This only confirms a short connection. Battery trends, a tablet, laptop battery operation and sleep or reconnect behavior remain untested.

* For example, [Apple](https://www.apple.com/macbook-pro/specs/) lists Thunderbolt 5. [Intel](https://www.intel.com/content/www/us/en/architecture-and-technology/thunderbolt/overview.html) specifies 15 W minimum PC accessory power for Thunderbolt 5. This is a planning reference. It says nothing about what a particular USB hub negotiates or how much reaches its peripherals.
* [USB Type-C specification 2.5, table 4-20](https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25) describes different power levels. A device drawing 500 mA at 5 V takes 2.5 W. Five such devices draw 12.5 W. Seven draw 17.5 W before the hub, more than a 15 W source can deliver. At 900 mA each, seven need 31.5 W. All of those figures exclude hub consumption and losses. Neither equal sharing nor a particular charging mode is assured.
* [Sabrent HB-CUP7](https://sabrent.com/products/HB-CUP7) has seven switched USB-C data ports and a separate optional input for extra power. Leave that input empty. The maker's powered charging claims require an external supply. They do not establish what this rack can deliver. A custom circuit could distribute a limited current differently but could not supply missing energy. An input rating for charging a laptop also tells you nothing about the laptop's output.
* If stable power is essential, use your actual workload as the acceptance test. A phone can show “charging” while the battery still drains. A charger-free rack has no power of its own once unplugged. Host sleep behavior varies. The option to connect a wall supply is deliberately excluded from this build.

## Digital and physical checks

Run the [build](../README.md) to produce the STEP models, print-oriented STL and reports under `build/Folio R3/`. See `Checks/fit.json`, `Checks/Hub fit/fit-results.json` and `Checks/leads.json`. The full build reopens both Bambu projects and compares settings, layers and weight. Studio 02.09.02.62 can warn about separate machine_full and process_full presets on reopen. The [plate check](plates.py) verifies the embedded settings. See `Checks/plates.json` for estimates.

The one-piece rack still needs a loaded trial. Check one outer phone, the tablet alone and neighboring pairs before filling it. Watch for rocking, flex, hot spots and sideways pull. A full rack leaves less finger space. Unplug each device before lifting. Carry the empty rack by the frame.

For an optional power check, add devices one by one. Compare the wired device list and battery percentages before and after normal use. The [battery helper](battery.py) uses read-only ADB queries. Run `python3 Checks/battery.py` from the project folder. Stop for excess power alerts, swelling, heat warnings or repeated resets.

[Android Platform Tools](https://developer.android.com/tools/releases/platform-tools) · [ADB guide](https://developer.android.com/tools/adb)
