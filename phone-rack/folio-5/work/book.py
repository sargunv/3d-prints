from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as pm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from PIL import Image
from pathlib import Path
import shutil

for f, file in [
    ("Body", "Arial"),
    ("Bold", "Arial Bold"),
    ("Title", "Arial Bold"),
    ("Mono", "Andale Mono"),
]:
    pm.registerFont(TTFont(f, "/System/Library/Fonts/Supplemental/" + file + ".ttf"))
p = Path("output/pdf/Folio-5.pdf")
c = Canvas(str(p), pagesize=(612, 792))
c.setTitle("Folio 5  |  Build and use")
c.setAuthor("Folio 5 / revision 1")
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
    if x + w > 585:
        print("wide", page, text, x + w)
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
    tx(67, 29, "FOLIO  5   /   " + tag.upper(), 9.5, "Mono", teal)
    tx(466, 29, "BUILD GUIDE    R1", 9.5, "Mono", grey)
    tx(44, 56, title, 27, "Title")
    rect(44, 752, 524, 1, line)
    tx(
        44,
        762,
        "A1 MINI   /   PETG                                      PROTOTYPE     12 DEC 2026",
        9,
        "Mono",
        grey,
    )
    tx(530, 762, f"{page:02d} / 07", 9, "Mono", teal)
    md.append(("# " if page == 1 else "## ") + title)


def pic(n, x, t, w):
    im = Image.open("Folio/Images/" + n + ".png").convert("RGB")
    loc = "tmp/pdfs/" + n + ".jpg"
    im.save(loc, quality=94)
    c.drawImage(loc, x, 792 - t - w * 0.75, w, w * 0.75)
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
    end = para(body, 58, t + 9, 496, 10.5, 14, ink)
    md.append("> " + body)
    if t + ht > 749:
        print("note overflow", page, t + ht)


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


plug = "https://plugable.com/products/usbc-hub7bc"
jp = "https://ja.plugable.com/products/usbc-hub7bc"
shop = "https://www.officedepot.com/a/products/4491421"
ada = "https://www.adafruit.com/product/4473"
star = "https://www.startech.com/en-us/cables/usb2ac50cm"
start("Your setup", "Four phones and a tablet, one USB-C lead")
pic("Daily", 44, 109, 524)
tx(44, 513, "DAILY SETUP    /    COVER ON    /    TABLET BAY FREE", 9, "Mono", teal)
section(
    545,
    "Leave the hub plugged into the wall.",
    "One USB-C plug connects the whole rack to your laptop. The five devices stand on their long edges. A powered hub sits underneath. The cover slides away when you want to swap a phone.",
)
section(
    626,
    "Start with the small fit test.",
    "Print Gauge.3mf first. Then check the hub and your cables on the table before printing Tray and Deck. Hood is optional. Find the projects in the Print folder. The pictures are computer renders.",
)
note(
    694,
    "This is a digitally checked prototype. No parts have been printed and no devices have been tested on this rack. Keep the first run in sight and follow the checks on page 6.",
)
start("Shopping list", "What to get")
table(
    108,
    [
        ["Qty", "Part", "What to look for"],
        [
            "1",
            "Plugable USBC-HUB7BC",
            "Seven USB-A sockets, included 60 W supply and host cable",
        ],
        ["4", "Adafruit 4473", "30 cm / 1 ft USB-A to USB-C data leads for phones"],
        ["1", "StarTech USB2AC50CM", "50 cm USB-A to USB-C data lead for the tablet"],
        [
            "1",
            "PETG spool",
            "Allow 500 g with the optional parts, plus spare for retries",
        ],
        ["10", "Soft rubber pads", "Self-adhesive, about 12 × 12 mm and 2 mm thick"],
        [
            "4",
            "Non-slip feet",
            "About 10 mm across, 1 to 2 mm thick, all the same height",
        ],
        [
            "1",
            "Sheet of soft adhesive felt",
            "1 to 2 mm thick, cut into strips for loose devices",
        ],
    ],
    [53, 89, 232],
)
links(
    325,
    [
        ("Hub specifications", jp),
        ("US retailer", shop),
        ("Phone lead", ada),
        ("Tablet lead", star),
    ],
)
section(
    362,
    "Budget about $90 for the electronics.",
    "Example US prices were $59.99 for the hub, $3.95 per phone lead and $14.34 for the tablet lead. Taxes, shipping, pads and filament are extra. You need scissors, a ruler and ideally calipers. There are no screws or soldering steps.",
)
section(
    451,
    "Check each device with its case on.",
    "The four phone bays target 140 to 175 mm long by 65 to 85 mm wide. The middle bay targets a 220 to 285 mm long by 130 to 190 mm wide tablet. Keep thickness at or below 13 mm, including cameras where they pass the dividers. All five gaps are 16 mm wide. Check the thickest spot as you slide the device in.",
)
section(
    558,
    "Choose data cables to match your devices.",
    "These USB 2.0 data leads assume centered USB-C ports on the short edge. For Lightning or Micro-USB, use a same-length USB-A sync cable with the right end. Try one first. Use slim, straight plugs with flexible cords up to 4.5 mm thick. Check that two plugs fit side by side and the case lets each seat fully.",
)
note(
    673,
    "The model number matters. Measure the hub including feet and raised features. Aim for at most 132 × 79 × 31 mm. The two rear connections must face away from the seven front sockets.",
)
start("Before printing", "Try the small parts first")
pic("Fit", 44, 106, 225)
section(
    105,
    "01   Print both test pieces.",
    "Open Gauge.3mf as a project in Bambu Studio. Confirm your printer, spool and plate, then slice again. Leave both pieces flat as supplied. Let them cool before lifting them off.",
    285,
    283,
)
section(
    206,
    "02   Check the fit.",
    "Slip the small plate over the peg behind the tall wall. It should sit flat. Drop a cord into the U. It should slide freely.",
    285,
    283,
)
section(
    292,
    "03   Test the gap while holding the device.",
    "Try the thickest part between the two short posts. Do not let go. Check buttons, cameras and case edges. If it binds, stop. Remove a bulky case or adjust the model. Never scale the whole model.",
)
section(
    371,
    "04   Test all five connections on the table.",
    "Attach the supplied power adapter and host lead. Connect all five devices to the laptop through the hub. Check data and charging together using page 6. If a device fails here, fix it before printing the large parts.",
)
table(
    454,
    [
        ["Project", "Print orientation", "PETG", "Time"],
        ["Gauge.3mf", "Both pieces together, flat feet down", "15 g", "1 h 12 min"],
        ["Tray.3mf", "Open side up, pins at the top", "118 g", "4 h 54 min"],
        ["Deck.3mf", "Flat side down, dividers up", "196 g", "7 h 30 min"],
        ["Hood.3mf", "Optional, broad U-shaped face down", "127 g", "4 h 34 min"],
    ],
    [54, 164, 423, 486],
)
section(
    598,
    "05   Print the tray, then the deck.",
    "Use a clean textured PEI plate, A1 mini, 0.4 mm nozzle, 0.20 mm Standard, Generic PETG, two walls, 12% gyroid infill and supports off. Use a compatible material preset for your actual spool. Print one project at a time at 100%.",
)
note(
    686,
    "Bambu Studio estimates about 314 g and 12 h 25 min for the two main parts. Check the preview before printing. Reject a warped, cracked or rocking part. Test the rack before adding the cover.",
)
start("Assembly   1 / 2", "Route the cables")
pic("Routing", 44, 111, 255)
pic("Slack", 313, 111, 255)
tx(44, 312, "A   /   STRAIGHT THROUGH", 9.5, "Mono", teal)
tx(313, 312, "B   /   OPTIONAL TABLET LOOP", 9.5, "Mono", teal)
section(
    342,
    "01   Set the tray on its feet.",
    "Disconnect wall power and the laptop. Put a foot under each solid corner, about 10 mm in from both edges. Face the five U-shaped cuts toward you. Set the hub between the low stops at the back, sockets toward you. Run its host and power leads out the open rear. Leave the power brick outside.",
)
section(
    441,
    "02   Count the sockets from your left.",
    "Use sockets 1, 2, 4, 6 and 7, in that order. Leave 3 and 5 empty. The longer lead goes in socket 4, shown in orange. Drop the cords into the matching cuts from above. Only the cords go in the cuts. No plugs need to pass through them.",
)
table(
    529,
    [
        ["Bay from left", "1", "2", "3", "4", "5"],
        ["Device", "Phone", "Phone", "Tablet", "Phone", "Phone"],
        ["Hub socket", "1", "2", "4", "6", "7"],
    ],
    [53, 196, 270, 343, 418, 496],
)
section(
    626,
    "03   Start straight. Try a loop only if the cable bends easily.",
    "To save about 5 cm in front, make a single loose circle about 4 cm across to the right of the center socket. Pass above the cord from socket 6 at both crossings and exit higher in the middle cut. Keep the loop clear of plugs and the deck. If it springs out, bends sharply or pulls on the tablet, route it straight.",
)
note(
    706,
    "Leave the tablet lead out for daily phone use, or park its loose tip in the empty middle bay.",
)
start("Assembly   2 / 2", "Fit the deck and pads")
pic("Assembly", 44, 106, 255)
pic("Rack", 313, 106, 255)
tx(44, 306, "ALIGN THE FOUR CORNER PINS", 9.5, "Mono", teal)
tx(313, 306, "ADD SOFT PADS WHERE NEEDED", 9.5, "Mono", teal)
section(
    339,
    "04   Lower the empty deck straight down.",
    "Match its four corner holes to the tray pins. The tall dividers go in the middle. All four corners should sit flat with the wires free below it. Look in from the rear. If the deck rocks, lift it off and check for a trapped wire or lifted corner. The pins guide the deck. They do not lock it down.",
)
section(
    443,
    "05   Protect buttons and glass.",
    "Put two rubber pads on the floor of each bay, centered across its width and about 40 and 120 mm from the front. Keep them on solid plastic. Center each device front to back on a long edge, port facing you. Turn the screen the other way or move the pads if a button touches. Check that nothing presses a key.",
)
section(
    544,
    "06   Take out excess sideways play.",
    "If a device leans, add felt on the flat inside faces of the divider peaks, front and back. Start with 12 × 30 mm strips. Leave 2 to 4 mm of total free space across the gap. Check the full path in and out. Use clean pads and keep adhesive clear of screens and ports.",
)
note(
    662,
    "Load one device at a time, balancing the two sides. Keep the tablet in the center, with equal overhang front and back. Gently lean each pair toward one another. If they can touch, adjust the felt or leave that bay empty.",
)
start("Daily use", "Connect and check")
pic("Five", 44, 104, 255)
pic("Covered", 313, 104, 255)
tx(44, 306, "PLUG IN WITH THE COVER OFF", 9.5, "Mono", teal)
tx(313, 306, "SLIDE IT IN FROM THE FRONT", 9.5, "Mono", teal)
section(
    338,
    "Connect one device, then add the others.",
    "Support each device with one hand as you plug it in. Reconnect wall power and the USB-C host lead. Leave slack at the rear. Check each charging icon. On Android, enable USB debugging, unlock the screen and approve only your own computer. In Terminal, run the first command below. Each Android serial should show “device”. Replace SERIAL in the second command to test one phone.",
)
rect(44, 450, 524, 48, ink)
tx(57, 457, "adb devices -l", 11, "Mono", "#FFFFFF")
tx(57, 476, "adb -s SERIAL shell getprop ro.product.model", 11, "Mono", "#FFFFFF")
md.append("    adb devices -l\n    adb -s SERIAL shell getprop ro.product.model")
section(
    512,
    "Run your usual workload for 30 minutes.",
    "Record battery levels before and after. Watch for disconnects, heat warnings, rocking and movement. Reconnect the laptop once and repeat the list. For iPhone or iPad, trust your Mac and check Finder or Xcode. If a device only charges, try a known data lead directly, then swap hub sockets.",
)
section(
    613,
    "Slide the optional cover along the table.",
    "Guide the tablet cord over the low lip. Leave about 14 mm between rack and cover. Check all cords for rubbing or tension. Slide the cover toward you before swaps. Hold the device and unplug by the plug body before lifting it. Never lift the hood over connected cables.",
)
note(
    697,
    "Stop for swelling, unusual heat, repeated dropouts or a bending connector. Unplug safely. Keep the rack dry, ventilated and away from table edges. Empty it before moving it by the tray.",
)
start("Reference", "Limits and evidence")
section(
    104,
    "Plan room for the wires.",
    "The assembled rack is 162 mm wide, 160 mm deep and 124 mm high before feet or devices. Allow roughly 260 mm depth with phones, 278 mm with the cover, or 365 mm with a tablet and straight lead. The loose turn can bring tablet depth down to about 310 mm. Add at least 80 mm behind for the host and power cables, more if stiff. A large tablet can bring height to about 250 mm.",
)
section(
    223,
    "What the hub can do.",
    "Plugable specifies up to 1.5 A at 5 V per compatible device while connected to a computer. That is up to 7.5 W each under USB Battery Charging 1.2. Actual draw depends on the device and cable. The supplied 60 W adapter powers the hub. There is no laptop charging or USB Power Delivery. A busy tablet may still lose charge. Charge it separately if needed.",
)
section(
    347,
    "What the digital checks cover.",
    "Each print fits the 180 mm square bed. The meshes are closed and their STEP files reopened. The assembled models cleared five centered 13 mm test devices and a 132 × 79 × 31 mm hub. Cable paths used estimated socket positions, 25 mm return bends and nominal lengths. The closest modeled phone cord has 0.75 mm side clearance at the cut. Actual bends, sag, heat and stability need hands-on testing.",
)
section(
    471,
    "How to change a bay.",
    "In CAD/folio.py, GAPS runs left to right in millimeters. Use 14 to 18 mm. In the CAD folder, run uv run --python 3.13 folio.py with the uv Python tool. Import the new Deck.stl and slice again. The saved projects and the 16 mm test gap do not change. In Checks, routes.py and plates.py reproduce cable and project checks. The JSON files record the software results.",
)
links(
    594,
    [
        ("Plugable US", plug),
        ("Power and dimensions", jp),
        (
            "Adafruit drawing",
            "https://cdn-shop.adafruit.com/product-files/4473/4473_PCM-0207_TYPE_C_M-USB2.0_A_M__.pdf",
        ),
        (
            "StarTech data sheet",
            "https://media.startech.com/cms/pdfs/usb2ac50cm_datasheet.pdf",
        ),
    ],
)
links(
    622,
    [
        ("Android debugging guide", "https://developer.android.com/tools/adb"),
        ("Install uv", "https://docs.astral.sh/uv/getting-started/installation/"),
        ("Bambu Studio", "https://bambulab.com/en/download/studio"),
    ],
)
note(
    668,
    "Astra reviews challenged power, fit, printability, cable length, cover clearance and handling. These checks support a first build. They cannot establish a safe load rating or guarantee that a particular fleet stays charged.",
)
c.save()
shutil.copyfile(p, "Folio/Folio-5.pdf")
Path("Folio/README.md").write_text("\n\n".join(md) + "\n")
