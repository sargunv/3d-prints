# Fitting the Sabrent OmniPort C7

The measured hub is 127 × 41 × 19 mm with 1 mm feet. Keep the print at 100%. The CAD uses an 18 mm case plus two approximately 35 × 10 × 1 mm feet. It assumes one foot runs across the 41 mm width at each short end, inset 3 mm from the end and both long edges. This leaves about 101 mm between feet.

![Proposed strip positions on the underside](placement.svg)

1. The measured hub and bare devices cleared the R2 test piece. R3 keeps the 52 mm hub opening. Stand the 41 mm dimension upright against the left wall. This leaves 11 mm overhead.
2. Aim the host end rearward and the seven sockets to the right above the switches. Leave 13.5 mm from the front of the frame to the hub and 3.5 mm at the rear. This centers the estimated socket row, leaving room to grip the host plug.
3. While the hub is loose and disconnected from the computer, fit the host lead and the short device leads. Set the switches. Tip the empty rack onto its side and feed cables out through the open underside as you place the hub. Check the switches and cable bends before adding adhesive.
4. Keep the feet in place. If the smooth area is unobstructed, place two 15 × 25 mm strips between the feet. Orient the 25 mm side parallel to the 35 mm side of a foot and center it across the width. Start the outer edge of each strip 20 mm from the nearest short end of the hub, leaving about 7 mm between the strip and the foot. Allow more than 1 mm of **compressed** thickness so the feet cannot prevent contact. Around 2 mm leaves 1 mm clear. Dry-fit a temporary spacer first. Do not cover switches or vents.

## What was verified

The generated assembly `R3-hub-fit.step` contains the seven-bay R3 frame, the hub and feet from `C7-with-feet.step`, two proposed blue mounting strips and estimated cable clearance zones. The blue-gray box is space left for the host plug. The seven orange boxes reserve room for leads. Print only the rack. The assembly uses a 2 mm mounting strip height. Socket and switch positions are estimates. The rectangular feet use approximate dimensions from the owner.

[The check](test_fit.py) reopened the generated rack STEP file. It tested wall-to-case distances of 1, 1.5, 2 and 3 mm against the rack, including both feet and strips, a straight insertion path for the unplugged hub, rear cable space and seven estimated plug positions. All had zero solid overlap. See `fit-results.json` in the build folder. Actual plug fit, retention, installed switch access and loaded stability still need hands-on checks.
