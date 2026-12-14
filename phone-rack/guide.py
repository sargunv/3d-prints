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
p = Path("Folio-R2.pdf")
plates = json.loads(Path("Checks/plates.json").read_text())
c = Canvas(str(p), pagesize=(612, 792))
c.setTitle("Folio R2  |  Build and use")
c.setAuthor("Folio R2 / revision 2")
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
    tx(67, 29, "FOLIO  R2   /   " + tag.upper(), 9.5, "Mono", teal)
    tx(466, 29, "BUILD GUIDE    R2", 9.5, "Mono", grey)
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
    tx(530, 762, f"{page:02d} / 07", 9, "Mono", teal)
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
pic("Daily", 44, 103, 524)
tx(
    44,
    507,
    "FOUR PHONES    /    ONE OPEN MIDDLE BAY    /    COMPUTER RENDER",
    9,
    "Mono",
    teal,
)
section(
    539,
    "The laptop supplies data and power.",
    "Plug one USB-C cable into the Mac. Leave the power input on the hub empty. The short device leads run under the shelf and turn up on the right. Each phone lifts out after you unplug it. The taller middle bay fits a tablet.",
)
section(
    623,
    "One cable worked in a quick check.",
    "With the laptop on AC and the hub power input empty, five phones appeared together. Four Android phones replied over wired ADB. The iPhone was full or charging on hold. The tablet was left out.",
)
note(
    696,
    "This prototype still needs a physical fit and stability check. A short USB connection cannot tell you whether all the batteries will hold their charge during use.",
)
start("Buy and measure", "Parts for the five-device build")
table(
    105,
    [
        ["Qty", "Part", "What it does"],
        [
            "1",
            "Sabrent OmniPort C7",
            "HB-CUP7, seven USB-C sockets, supplied host cable",
        ],
        ["4", "StarTech USB2CC1FTNCBR", "30.5 cm USB-C data cables, one per phone"],
        ["1", "StarTech USB2CC50CM", "50 cm USB-C data cable for the tablet"],
        [
            "1",
            "PLA or PETG filament",
            "Allow 250 g for rack and test piece, plus any retries",
        ],
        [
            "10",
            "Soft adhesive rubber pads",
            "About 12 × 12 mm and 2 mm thick, under device edges",
        ],
        ["4", "Non-slip feet", "6 mm wide, about 12 mm long, 1 to 2 mm thick"],
        ["1", "Adhesive felt sheet", "1 to 2 mm thick, for adjusting loose bays"],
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
    "Try one phone lead before buying four. A substitute needs data and power, a slim straight plug and a flexible jacket. For a different phone socket, match that end and keep USB-C at the hub. These leads use USB 2.0 data speeds.",
)
section(
    492,
    "Check your devices with cases on.",
    "The phone range modeled is 140 to 175 mm long by 65 to 85 mm across. The tablet range is 220 to 285 mm by 130 to 190 mm. Allow up to 13 mm thick including bumps where they pass the dividers. The sockets should be near the middle of the short edge. A side socket or thick case needs its own trial.",
)
section(
    597,
    "Check the feet on your hub.",
    "The measured C7 is 127 × 41 × 19 mm including the feet. Each rubber foot is about 35 × 10 mm and 1 mm thick, inset about 3 mm near a short end. Leave both in place. See page 5 for strip placement.",
)
note(
    699,
    "Start with the small gauge on page 4. Use the same material and spool settings for both prints. Keep PLA away from heat and direct sun.",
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
    "Try four phones first, then repeat with the tablet. Unplug and reconnect the laptop and try sleep and wake. Confirm that each switch remains on or can be reached. If the Mac reports excessive power, disconnect the hub. For dropouts, try one known-good cable directly, then reduce the number attached.",
)
note(
    670,
    "Pass only the combinations that stay visible and meet your battery goal. A falling percentage means net battery loss. Heat or charging limits can also cause this. If all five must stay charged and the test fails, stop before the full print.",
)
start("Print", "Two print jobs, one rack")
pic("Test", 44, 103, 251)
pic("Frame", 312, 103, 256)
tx(44, 305, "01   /   FIT GAUGE", 9, "Mono", teal)
tx(312, 305, "02   /   RACK IN USE WITH PADS", 9, "Mono", teal)


def estimate(name, kind):
    data = plates[kind][name]
    return f"{data['estimated_g']:.1f} g / {data['time']}"


table(
    336,
    [
        ["Project", "Orientation", "PLA estimate", "PETG estimate"],
        [
            "Gauge.3mf",
            "Flat, like a letter F",
            estimate("Gauge", "PLA"),
            estimate("Gauge", "PETG"),
        ],
        [
            "Rack.3mf",
            "Solid left end down",
            estimate("Rack", "PLA"),
            estimate("Rack", "PETG"),
        ],
    ],
    [53, 133, 257, 414],
)
section(
    430,
    "Let the gauge cool, then try both openings.",
    "Hold the hub on its long edge, feet against the back of the wide opening. Try both ends and the middle. The 52 mm opening leaves about 11 mm above the hub. Check the host plug and adjacent cables. Hold each cased device in the 16 mm gap. Check buttons and bumps. Never let the gauge carry the weight.",
)
section(
    540,
    "Use the same material for the rack.",
    "Print/Gauge.3mf and Print/Rack.3mf use Generic PLA. For PETG use the pair in Print/PETG. Select your spool and re-slice at 100% for an A1 mini, 0.4 mm nozzle, textured PEI, 0.20 mm Standard, two walls, 12% gyroid and no supports. Keep the cable opening up. Inspect the first layer.",
)
note(
    662,
    "The rack prints in one piece, 119 × 132 mm on the bed and 144 mm tall. After cooling, rotate it onto its base. Reject warped or cracked parts. To change a bay, edit GAPS in CAD/rack.py and rebuild. Scaling changes the hub opening too.",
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
    "Disconnect the laptop. Stand the hub on its long edge inside the left opening. Rest it on the shelf, feet toward the wall. Centering the 127 mm hub leaves 2.5 mm at either end. Use a temporary 2 mm spacer between the rubber feet to check the distance from the wall.",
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
    "Disconnect the Mac. Face the lowest lip toward you. Slide the hub into the opening at left. The feet face the left wall. The seven sockets face right, above the switches. The host end points away from you. Check that you can reach the switches from below.",
)
section(
    434,
    "02   Route each lead before sticking anything down.",
    "Pull the hub out. Attach the leads using the map below. Feed their free ends under the shelf toward the open right side. Refit the hub. Check that no lead is trapped. Use the strip positions on page 5 when ready. Leave the host lead slack.",
)
table(
    530,
    [
        ["Count from the front", "1", "2", "3", "4", "5"],
        ["Device", "Phone", "Phone", "Tablet", "Phone", "Phone"],
        ["C7 socket", "1", "2", "4", "6", "7"],
    ],
    [53, 196, 270, 343, 418, 496],
)
section(
    624,
    "03   Use one loose turn for the tablet if it fits.",
    "Try a vertical loop about 40 mm across in the center lane. Offset the return slightly so the cord does not rub itself. Skip the turn if it pulls on either plug or the lead feels stiff. The orange lead in the render identifies the tablet. You can leave it out on phone-only days.",
)
note(
    710, "Carry the empty rack by its frame. Grip the plug before lifting out a device."
)
start("Daily use", "Make each bay fit")
pic("Loaded", 44, 102, 254)
section(
    102,
    "Pad each resting edge.",
    "Add four non-slip feet under the corners, on solid plastic. Put two soft pads on each bay floor, about 23 mm from either end. Keep buttons off the pads. Rest each device on a long edge, centered, socket to the right. The tablet belongs in the middle. Support it while connecting.",
    315,
    253,
    10.6,
)
section(
    312,
    "Keep adjacent devices apart.",
    "Add felt on both inside faces near the high points, with 2 to 3 mm of total side play. Aim for 2 mm in the front and tablet bays. Test adjacent devices leaning toward each other. If they touch or rock, adjust the pads. Keep bends gentle, park unplugged tips in empty bays and keep drinks away.",
)
section(
    415,
    "Reserve space for the bends.",
    "The frame measures 144 × 132 × 119 mm. Allow about 245 × 132 mm for four phones including their leads. With a tablet, allow 345 mm across with a loose turn or up to 405 mm straight. Add space behind for the laptop cable. These are modeled estimates. Stop for heat warnings, swelling or repeated resets.",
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
    "Intel lists 15 W minimum accessory power for Thunderbolt 5. Five devices drawing 2.5 W each would need 12.5 W before the hub itself. Sabrent does not specify a laptop-only total. USB 2.0 leads do not enforce a power limit.",
)
c.save()
Path("Build.md").write_text(
    "\n\n".join(md).replace(
        "![Daily]",
        "[Build guide](Folio-R2.pdf) · [Gauge](Print/Gauge.3mf) · [Rack](Print/Rack.3mf) · [STEP](CAD/Rack.step) · [Source](CAD/rack.py) · [Design notes](Checks/Notes.md)\n\n![Daily]",
    )
    + "\n"
)
