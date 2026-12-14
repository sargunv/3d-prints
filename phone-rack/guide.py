import json
from io import BytesIO
from pathlib import Path

from PIL import Image
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

for f, file in [
    ("Body", "Arial"),
    ("Bold", "Arial Bold"),
    ("Title", "Arial Bold"),
    ("Mono", "Andale Mono"),
]:
    pm.registerFont(TTFont(f, "/System/Library/Fonts/Supplemental/" + file + ".ttf"))
p = Path("Folio-R3.pdf")
plates = json.loads(Path("Checks/plates.json").read_text())
c = Canvas(str(p), pagesize=(612, 792))
c.setTitle("Folio R3  |  Build and use")
c.setAuthor("Folio R3 / revision 3")
ink = "#122F32"
grey = "#405659"
teal = "#006963"
rust = "#B53A12"
soft = "#E5EFEB"
line = "#CBDAD6"
md = []
page = 0


def rect(x, t, w, h, col):
    c.setFillColor(HexColor(col))
    c.rect(x, 792 - t - h, w, h, stroke=0, fill=1)


def tx(x, t, text, size=11, f="Body", col=ink, url=None):
    c.setFillColor(HexColor(col))
    c.setFont(f, size)
    c.drawString(x, 792 - t - size, text)
    w = pm.stringWidth(text, f, size)
    assert x + w < 585, (page, text, x + w)
    if url:
        c.linkURL(url, (x, 792 - t - size - 3, x + w, 792 - t + 1), relative=0)
        rect(x, t + size + 2, w, 0.6, col)


def para(text, x, t, w=524, sz=11, h=15, col=grey):
    for l in simpleSplit(text, "Body", sz, w):
        tx(x, t, l, sz, col=col)
        t += h
    return t


def start(tag, title):
    global page
    if page:
        c.showPage()
    page += 1
    c.bookmarkPage(str(page))
    c.addOutlineEntry(title, str(page))
    rect(44, 28, 14, 14, teal)
    rect(49, 28, 4, 9, "#FFFFFF")
    tx(67, 29, "FOLIO  R3   /   " + tag.upper(), 9.5, "Mono", teal)
    tx(466, 29, "BUILD GUIDE    R3", 9.5, "Mono", grey)
    tx(44, 56, title, 27, "Title")
    rect(44, 752, 524, 1, line)
    tx(
        44,
        762,
        "A1 MINI   /   PLA OR PETG                                      PROTOTYPE",
        9,
        "Mono",
        grey,
    )
    tx(530, 762, f"{page:02d} / 08", 9, "Mono", teal)
    md.append(("# " if page == 1 else "## ") + title)


def pic(n, x, t, w):
    im = Image.open("Images/" + n + ".png").convert("RGB")
    loc = BytesIO()
    im.save(loc, format="JPEG", quality=94)
    c.drawImage(ImageReader(loc), x, 792 - t - w * 0.75, w, w * 0.75)
    md.append("![" + n + "](Images/" + n + ".png)")


def section(t, title, body, x=44, w=524, sz=11):
    tx(x, t, title, 13, "Bold", ink)
    end = para(body, x, t + 21, w, sz)
    md.append("### " + title + "\n\n" + body)
    return end


def note(t, body):
    ht = 14 * len(simpleSplit(body, "Body", 10.5, 496)) + 21
    rect(44, t, 524, ht, soft)
    rect(44, t, 3, ht, teal)
    para(body, 58, t + 9, 496, 10.5, 14, ink)
    md.append("> " + body)
    assert t + ht < 749, (page, t + ht)


def links(t, items):
    x = 44
    for name, url in items:
        tx(x, t, name, 10, "Bold", teal, url)
        x += pm.stringWidth(name, "Bold", 10) + 23
    md.append("  /  ".join("[" + n + "](" + u + ")" for n, u in items))


def table(t, rows, xs):
    md.append(
        "| "
        + " | ".join(rows[0])
        + " |\n|"
        + "---|" * len(xs)
        + "\n"
        + "\n".join("| " + " | ".join(r) + " |" for r in rows[1:])
    )
    for i, row in enumerate(rows):
        rect(44, t, 524, 25, ink if not i else (soft if i % 2 else "#F5F7F5"))
        for j, (x, value) in enumerate(zip(xs, row)):
            tx(
                x,
                t + 6,
                value,
                10,
                "Bold" if i == 0 or j == 0 else "Body",
                "#FFFFFF" if not i else ink,
            )
            if (
                j + 1 < len(xs)
                and x + pm.stringWidth(value, "Bold", 10) > xs[j + 1] - 4
            ):
                print("table", value)
        t += 25
    return t


hub = "https://sabrent.com/products/HB-CUP7"
cable = "https://media.startech.com/cms/pdfs/usb2cc1ftncbr_datasheet.pdf"
tablet = "https://media.startech.com/cms/pdfs/usb2cc50cm_datasheet.pdf"
intel = "https://www.intel.com/content/www/us/en/architecture-and-technology/thunderbolt/overview.html"
apple = "https://www.apple.com/macbook-pro/specs/"
usb = "https://www.usb.org/document-library/usb-type-cr-cable-and-connector-specification-release-25"
start("Laptop powered", "One cable from the Mac")
pic("Seven", 44, 103, 524)
tx(
    44,
    507,
    "SEVEN PHONES    /    ONE HUB    /    COMPUTER RENDER",
    9,
    "Mono",
    teal,
)
section(
    539,
    "Seven phones or six phones and a tablet.",
    "Plug one USB-C cable into the Mac. Leave the power input on the hub empty. The short device leads run under the shelf and turn up on the right. Each phone lifts out after you unplug it. The taller middle bay fits a tablet.",
)
section(
    623,
    "Five phones connected in a quick check.",
    "With the laptop on AC and the hub power input empty, five phones appeared together. Four Android phones replied over wired ADB. The iPhone was full or charging on hold. The tablet was left out.",
)
note(
    696,
    "Seven devices share one laptop port. Seven simultaneous connections and sustained charging are untested. Leave unused switches off. The new frame still needs a hands-on trial.",
)
start("Buy and measure", "Parts for the seven-bay rack")
table(
    105,
    [
        ["Qty", "Part", "What it does"],
        [
            "1",
            "Sabrent OmniPort C7",
            "HB-CUP7, seven USB-C sockets, supplied host cable",
        ],
        ["7", "StarTech USB2CC1FTNCBR", "30.5 cm USB-C data cables, one per phone"],
        ["1", "StarTech USB2CC50CM", "Optional 50 cm lead for a tablet in slot 4"],
        [
            "1",
            "PLA or PETG filament",
            "Allow 250 g for one rack, plus any retries",
        ],
        [
            "14",
            "Soft adhesive rubber pads",
            "About 12 × 10 mm and 2 mm thick, under device edges",
        ],
        ["4", "Non-slip feet", "5 mm wide, about 12 mm long, 1 to 2 mm thick"],
        ["1", "Adhesive felt sheet", "1 mm thick, layer it to adjust the fit"],
        [
            "2",
            "Removable mounting strips",
            "15 × 25 mm each, about 2 mm thick after pressing",
        ],
    ],
    [53, 87, 244],
)
links(
    348,
    [
        ("Sabrent store", hub),
        ("Phone cable specs", cable),
        ("Tablet cable specs", tablet),
    ],
)
section(
    382,
    "Check the model and the leads.",
    "Try a pair in neighboring sockets before buying seven. A substitute needs data and power, a slim straight plug and a flexible jacket. For a different phone socket, match that end and keep USB-C at the hub. These leads use USB 2.0 data speeds.",
)
section(
    492,
    "Bare phones sit on their long edges.",
    "The modeled phones have bodies 8.2 to 8.9 mm thick. Keep the Fold7 closed. Each opening is 14 mm before lining and widens to 17 mm at the camera end. The tablet example measures 258 × 174 × 8 mm. Camera height and side buttons vary. Check them as you add the soft strips.",
)
section(
    597,
    "Check the feet on your hub.",
    "The measured C7 is 127 × 41 × 19 mm including the feet. Each rubber foot is about 35 × 10 mm and 1 mm thick, inset about 3 mm near a short end. Leave both in place. See page 5 for strip placement.",
)
note(
    699,
    "Print only the rack. The older test piece passed with bare devices and the hub. It had a wider 16 mm gap. The new 14 mm slots and camera recesses have been checked in CAD only.",
)
start("Optional bench check", "Will the batteries keep up?")
section(
    105,
    "Check under the conditions you use.",
    "If you need to confirm charging, start with batteries around 30 to 60 percent. A full battery can hide a power shortfall. Try the laptop on battery as well as plugged in. Keep the hub in sight on a flat, dry table.",
)
section(
    190,
    "01   Connect only the host lead.",
    "Use the included data cable from the C7 host socket to a USB-C port on the Mac. Leave the extra PD input empty. Plug in one phone, turn on its socket and verify that the phone sees power and the Mac sees the phone.",
)
section(
    282,
    "02   Add the others, one at a time.",
    "On Android, enable USB debugging and approve your own computer. Check that every expected serial appears as “device” in the first command. For iPhone or iPad, approve trust and check Finder or Xcode. Verify charging separately. A battery icon alone cannot confirm the data link.",
)
rect(44, 378, 524, 46, ink)
tx(56, 384, "adb devices -l", 11, "Mono", "#FFFFFF")
tx(56, 402, "python3 Checks/battery.py", 11, "Mono", "#FFFFFF")
md.append("    adb devices -l\n    python3 Checks/battery.py")
section(
    445,
    "03   For a longer check, run your workload for 30 minutes.",
    "Record battery percentages at the start and finish and check for disconnects. The optional second command prints a snapshot for Android devices that ADB identifies as wired. Run it from the package folder. It cannot measure watts or verify an uninterrupted connection. Check all devices manually too.",
)
section(
    548,
    "04   Test your actual daily routine.",
    "Start with four phones. Add one device at a time up to seven. Unplug and reconnect the laptop and try sleep and wake. Confirm that each switch remains on or can be reached. If the Mac reports excessive power, disconnect the hub. For dropouts, try one known-good cable directly, then reduce the number attached.",
)
note(
    670,
    "Pass only the combinations that stay visible and meet your battery goal. A falling percentage means net battery loss. Heat or charging limits can also cause this. If a device drops out, reduce the number switched on.",
)
start("Print", "One piece, seven slots")
pic("Frame", 44, 103, 251)
pic("Daily", 312, 103, 256)
tx(44, 305, "UPRIGHT AFTER PRINTING   /   PADS ADDED", 9, "Mono", teal)
tx(312, 305, "DAILY USE   /   BAYS 1, 3, 5 AND 7", 9, "Mono", teal)
table(
    336,
    [["Material", "Bambu Studio project", "Estimated weight", "Estimated time"]]
    + [
        [
            kind,
            path,
            f"{plates[kind]['Rack']['estimated_g']:.1f} g",
            plates[kind]["Rack"]["time"],
        ]
        for kind, path in [("PLA", "Print/Rack.3mf"), ("PETG", "Print/PETG/Rack.3mf")]
    ],
    [53, 150, 333, 449],
)
section(
    435,
    "Keep the solid left end on the print bed.",
    "Open the project for your material. Select the actual spool and re-slice at 100% for an A1 mini, 0.4 mm nozzle, textured PEI, 0.20 mm Standard, two walls, 12% gyroid and no supports. The cable opening faces up. The part occupies 119 × 144 mm on the bed and prints 144 mm tall.",
)
section(
    545,
    "Let it cool before lifting it off.",
    "Rotate the frame upright, low lip toward you. Check for cracks, rough edges and rocking. Smooth any sharp spots near the screens and cameras. Add four non-slip feet on solid plastic under the corners. Leave the underside open for wiring.",
)
note(
    665,
    "Use the empty rack to check plug and switch access first. Keep PLA away from heat and direct sun. Unload it if the frame starts to bow or rock.",
)
start("Hub fit", "Leave the rubber feet in place")
tx(44, 108, "C7 UNDERSIDE    /    127 × 41 MM    /    STRIPS IN BLUE", 10, "Mono", teal)
rect(52, 142, 508, 164, "#E5EBEA")
for x in (64, 508):
    rect(x, 154, 40, 140, "#23292D")
for x in (132, 420):
    rect(x, 174, 60, 100, "#2860C7")
tx(237, 196, "101 mm between feet", 13, "Bold")
tx(229, 221, "Each foot is 35 × 10 mm", 13)
tx(250, 244, "About 3 mm inset", 13)
for x in (52, 480):
    rect(x, 323, 80, 1, grey)
    for i in (x, x + 80):
        rect(i, 312, 1, 18, grey)
    tx(x + 20, 332, "20 mm", 11, "Bold")
tx(208, 321, "Two strips, 15 × 25 mm each", 12, "Bold", "#2860C7")
md.append("![Tape positions](Checks/Hub%20fit/placement.svg)")
section(
    380,
    "01   Try the position without adhesive.",
    "Disconnect the laptop. Stand the hub on its long edge inside the left opening. Rest it on the shelf, feet toward the wall. Leave 13.5 mm at the front and 3.5 mm at the rear. Use a temporary 2 mm spacer between the rubber feet to check the distance from the wall.",
)
section(
    486,
    "02   Check the leads and switches first.",
    "Follow the routing on page 6 with the hub loose. Try every plug and switch you plan to use. Check that the laptop cable leaves the rear without a sharp bend. If the leads push on the hub, change the routing before attaching it.",
)
section(
    587,
    "03   Mount the hub only after the dry fit.",
    "Center each removable strip across the width, starting 20 mm from the nearest short end. Leave about 7 mm between each strip and foot. Use smooth, clear areas, away from seams and vents. Follow the adhesive instructions and check that the hub stays put when unplugging a lead.",
)
note(
    695,
    "The strips must stay thicker than the 1 mm feet after pressing. At 2 mm the feet clear the wall by 1 mm. If only the feet touch the wall, the tape cannot hold.",
)
start("Assembly", "Wire from left to right")
pic("Tunnel", 44, 104, 255)
pic("Mount", 313, 104, 255)
tx(44, 307, "LOOKING IN FROM THE RIGHT", 9, "Mono", teal)
tx(313, 307, "FROM BELOW   /   TABLET IN ORANGE", 9, "Mono", teal)
section(
    336,
    "01   Place the hub loose first.",
    "Disconnect the Mac. Face the lowest lip toward you. Slide the hub into the opening at left. The feet face the left wall. The seven sockets face right, above the switches. The host end points away from you. Set the switches before mounting. Check access from below.",
)
section(
    434,
    "02   Route each lead before sticking anything down.",
    "Fit the host lead and slim data plugs while disconnected. Tip the empty rack onto its side. Feed the free ends through the open underside toward the right as you ease the hub into place. Leave the host cable slack. Never force the plugs through the end opening.",
)
table(
    530,
    [
        ["Bay from front", "1", "2", "3", "4", "5", "6", "7"],
        ["Device", "Phone", "Phone", "Phone", "Either", "Phone", "Phone", "Phone"],
        ["C7 socket", "1", "2", "3", "4", "5", "6", "7"],
    ],
    [53, 164, 220, 276, 332, 388, 444, 500],
)
section(
    624,
    "03   Use one loose turn for the tablet if it fits.",
    "Replace lead 4 with the 50 cm cable for the tablet, shown in orange. Keep the first 40 mm straight at the hub. Try a loose vertical loop about 40 mm across, with the return offset. Skip it if a plug pulls sideways or the cable feels stiff. Use a short cable for a phone here.",
)
note(
    710, "Carry the empty rack by its frame. Grip the plug before lifting out a device."
)
start("Soft lining", "Protect the screens and cameras")
tx(
    44,
    115,
    "ONE BAY FROM ABOVE    /    SCREEN FACES THE LOW FRONT LIP",
    10,
    "Mono",
    teal,
)
rect(54, 151, 504, 28, ink)
rect(201, 179, 357, 12, ink)
rect(54, 276, 504, 27, ink)
rect(49, 218, 514, 45, "#D9E4E5")
rect(66, 191, 113, 27, "#D9E4E5")
rect(52, 258, 508, 6, grey)
for x in [54 + 51 * 3.5, 54 + 120 * 3.5]:
    rect(x - 11, 191, 22, 19, teal)
for x in [54 + 22 * 3.5, 54 + 120 * 3.5]:
    rect(x - 14, 268, 28, 8, teal)
tx(81, 197, "CAMERA", 10, "Bold", ink)
tx(245, 229, "PHONE   /   USB TO THE RIGHT", 10, "Bold", ink)
tx(54, 316, "Green strips are soft lining. Thickness is exaggerated.", 10, "Body", grey)
section(
    363,
    "01   Put two soft pads under each phone.",
    "Start about 23 mm from each end of the frame. Keep the pads off buttons and check the Fold7 hinge. Face the screen toward you, USB socket right and camera left. Center the phone so the plug clears the end.",
)
section(
    462,
    "02   Leave the camera recess clear.",
    "Start with 1 mm of felt on the screen side near the two peaks, 22 and 120 mm from the left. On the back side, start with 3 mm of felt at 51 and 120 mm. Keep the first 47 mm clear on that side. Cut the left back strip narrow enough to stay on the flat face. Trim strips below the rounded tops.",
)
section(
    575,
    "03   Adjust the fit one bay at a time.",
    "Leave about 1 to 2 mm of total movement without squeezing the phone. Try sliding it out. Check that no lens or button touches hard plastic. Gently tip neighboring devices toward each other. If they touch, adjust the felt or leave a space.",
)
note(
    687,
    "The lining can compress. Choose its thickness by feel. The tablet may need different padding in the middle bay.",
)
start("Daily use", "Make each bay fit")
pic("Loaded", 44, 102, 254)
section(
    102,
    "Start with four phones.",
    "Use bays 1, 3, 5 and 7 for finger space. Keep the Fold7 closed in an inner bay, such as 5. Keep bay 4 available for a tablet or another phone. Switch off any empty leads. Check both power and data each time you add a device.",
    315,
    253,
    10.6,
)
section(
    312,
    "Unplug before lifting.",
    "Hold the phone and pull the plug straight out by its housing. Lift at the dip between the divider peaks. Brace the rack with your other hand. If seven phones leave little room for your fingers, remove a neighbor first. Keep drinks away from the open shelf.",
)
section(
    415,
    "Reserve space for the bends.",
    "The frame measures 144 × 144 × 119 mm. Allow about 245 × 144 mm for seven phones including their leads. With a tablet, allow 345 mm across with a loose turn or up to 405 mm straight. Add space behind for the laptop cable. These are modeled estimates. Stop for heat warnings, swelling or repeated resets.",
)
section(
    521,
    "Try a partial load first.",
    "Start with the tablet alone in the center and keep a hand near it. Then try one phone alone in an outer bay. Check for rocking, sliding and cable pull. Add the others one at a time. Unload the rack if the frame starts to bow, the pads shift or the hub moves.",
)
links(
    627,
    [
        ("Sabrent C7", hub),
        ("Mac specs", apple),
        ("Thunderbolt", intel),
        ("USB-C rules", usb),
    ],
)
note(
    668,
    "Intel lists 15 W minimum accessory power for Thunderbolt 5. Seven devices drawing 2.5 W each would need 17.5 W before the hub itself. Sabrent does not specify a laptop-only total. USB 2.0 leads do not enforce a power limit.",
)
c.save()
Path("Build.md").write_text(
    "\n\n".join(md).replace(
        "![Seven]",
        "[Build guide](Folio-R3.pdf) · [Rack](Print/Rack.3mf) · [STEP](CAD/Rack.step) · [Source](CAD/rack.py) · [Design notes](Checks/Notes.md)\n\n![Seven]",
    )
    + "\n"
)
