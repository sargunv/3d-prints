# Fitting the Sabrent OmniPort C7

The measured hub is 127 × 41 × 19 mm with 1 mm feet. Keep the print at 100%. The CAD uses an 18 mm case plus two approximately 35 × 10 × 1 mm feet. It assumes one foot runs across the 41 mm width at each short end, inset 3 mm from the end and both long edges. This leaves about 101 mm between feet.

![Proposed strip positions on the underside](placement.svg)

1. Print the gauge first and let it cool. Use the same material for the rack. The default projects use PLA. Keep the large U opening sideways. The smaller gap is a separate test for the phone.
2. With the hub on its long edge and its rubber feet toward the back of the U, check the gauge at both ends and in the middle. Hold the hub by hand. The 41 mm dimension stands vertically with 11 mm above it. The 19 mm dimension includes the feet and points out toward the plugs.
3. Check the short USB-C leads in neighboring sockets, and try the host plug at the back. Check each cased device by hand in the 16 mm test gap. Nothing should bind or press a button. Never let the gauge support a phone.
4. After the gauge passes, print the rack. Try the hub without tape. Centering it leaves 2.5 mm at each end relative to the 132 mm frame. The ends stay open. Aim the host end toward the rear and the seven sockets to the right, above the switches. Check that plugs, cable bends and switches remain accessible before bonding.
5. Keep the feet in place. If the smooth area is unobstructed, place two 15 × 25 mm strips between the feet. Orient the 25 mm side parallel to the 35 mm side of a foot and center it across the width. Start the outer edge of each strip 20 mm from the nearest short end of the hub, leaving about 7 mm between the strip and the foot. Allow more than 1 mm of **compressed** thickness so the feet cannot prevent contact. Around 2 mm leaves 1 mm clear. Dry-fit a temporary spacer first. Do not cover switches or vents.

## What was verified

The generated assembly `R2-hub-fit.step` contains the unchanged R2 frame, the hub and feet from `C7-with-feet.step`, two proposed blue mounting strips and estimated cable clearance zones. The blue-gray box is space left for the host plug. The five orange boxes reserve room for leads. Print only the rack and gauge. The assembly uses a 2 mm mounting strip height. Socket and switch positions are estimates. The rectangular feet use approximate dimensions from the owner.

[The check](test_fit.py) reopened the generated rack and gauge STEP files. It tested wall-to-case distances of 1, 1.5, 2 and 3 mm against the rack and gauge, including both feet and strips, gauge positions at both ends and the middle, the straight unbonded insertion path, rear cable space and five estimated front plugs. All had zero solid overlap. See `fit-results.json` in the build folder. Actual plug fit, retention, installed switch access and loaded stability still need hands-on checks.
