"""Folio R3 in mm. X runs to the plugs, Y runs from the low lip to the rear."""

DEPTH = 144
CENTERS = tuple(13.5 + i * 19.5 for i in range(7))
MIDDLE = 3
GAP = 14
RELIEF = 3
# Put the estimated socket row on the rack centerline. Measure from the front.
HUB_START = 13.5
SOCKETS = tuple(HUB_START + 13.5 + 15 * i for i in range(7))
assert SOCKETS[MIDDLE] == CENTERS[MIDDLE]
assert HUB_START + 127 <= DEPTH

# Bare, folded where applicable. Sources in Checks/Notes.md.
PHONES = {
    "Moto G 5G (2024)": (164.4, 75, 8.2),
    "Moto G Play (2024)": (163.8, 75, 8.3),
    "Pixel 8": (150.5, 70.8, 8.9),
    "iPhone 16 Pro": (149.6, 71.5, 8.25),
    "Galaxy Z Fold7": (158.4, 72.8, 8.9),
}
EXAMPLE = [list(PHONES.values())[i] for i in (3, 1, 2, 0, 4, 3, 0)]
TABLET = (258, 174, 8)
