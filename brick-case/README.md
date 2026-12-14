# Brick case

A decorative PLA case for the [Brick](https://getbrick.com/products/grey-brick) with the mixed-case logo. The tray covers the front and leaves the magnetic back exposed.

This prototype uses the v11 tray and the v12 retaining ring and keys. The tray was printed and fitted to a Brick. The final ring and keys have only been checked in CAD and the slicer. Retention and magnetic contact are unverified.

## Build and print

Run `uv run make.py` in this directory. [uv](https://docs.astral.sh/uv/) installs the Python dependencies. The generator writes individual STEP solids and a single print plate to `build/`.

Open `build/brick-case.3mf` as geometry in Bambu Studio. Keep the parts in their supplied orientations. The plate fits a Bambu Lab A1 mini with a 0.4 mm nozzle. Use PLA, smooth PEI, 0.20 mm layers, three walls and no supports.

## Assembly

1. Place the Brick logo down in the tray.
2. Choose **one** ring. Start with two notches on the outer edge. Use one notch for more clearance or three for a closer fit. The ring should rest flat with its smaller opening facing up.
3. Looking at the magnetic back, slide each key counterclockwise into its track, spring end first. The flat head should overlap the ring's outer ledge. Stop if a key binds.
4. To remove the case, slide all four keys clockwise, lift off the ring and take out the Brick.
