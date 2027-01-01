"""Foundling Court, the west half of the Brunswick Centre, with the shops in front of it, the supermarket at the north end and the
paving of the street of shops. court.py draws the flats.
The survey shows the paving at 24.4 m above the sea. The map has its ground there up to 2.5 m lower, because it guesses the ground
between buildings. So the paving is a floor of its own, with a slope to Bernard Street that stands for the steps there.
A passage leads through the building from Marchmont Street, as OSM has it. Its width is a guess.
The supermarket has its roof and its row of roof lights from the survey, and its front from a photo."""
from pathlib import Path

import shapely as s
from court import CONCRETE, Court, END, FOOT, PAVING, TOWERS

WAY = (103.7, 106.7)                                    # the passage, 2.55 m high
HEAD = 2.55
FRONT, SHOP = 40.3, 58.6                                # the shop fronts on both sides of the street
SPANS = [(-5.8, 16), (25, 69.7), (78.7, 121.9), (130.9, 174.5)]
SOUTH = [(33.5, -1.05), (40, -1.15), (48, -1.3), (56, -1.4), (66, -1.6)]     # the map's ground in front of the slope, at y = -9.5


def build(far):
    c = Court(far)
    c.outer(SPANS, WAY)
    for y in TOWERS:
        c.tower(y)
    c.passages(-1, END)
    c.inner()
    c.box(CONCRETE, 3.6, 28, 174, END, FOOT, 4.4, skip="ST")
    # The shops, their roof and the vents on it
    c.corner([(9, -5.6), (33.5, -5.6), (33.5, -1), (36.6, -1), (36.6, 3.2), (FRONT, 6.6), (FRONT-.3, 6.9), (9, 6.9)],
             [((12, -5.6), (33.5, -5.6)), ((33.5, -5.6), (33.5, -1)), ((36.6, -1), (36.6, 3.2)), ((36.6, 3.2), (FRONT, 6.6))])
    c.quad("roof", (19, 6.9, 4.35), (FRONT-.3, 6.9, 4.35), (FRONT-.3, 131, 4.35), (19, 131, 4.35), (0, 0, 1))
    c.shops(FRONT, 6.6, WAY[0])
    c.shops(FRONT, WAY[1], 131)
    for y in (21, 72.5, 124):
        c.vent(31.5, 39, y)
    # The passage: its floor, its ceiling and its walls
    c.quad("white", (FRONT, WAY[0], HEAD), (FRONT, WAY[1], HEAD), (FRONT, WAY[1], 5.05), (FRONT, WAY[0], 5.05), (1, 0, 0))
    c.quad("white", (-3.4, WAY[0], HEAD), (-3.4, WAY[1], HEAD), (FRONT, WAY[1], HEAD), (FRONT, WAY[0], HEAD), (0, 0, -1))
    for y, look in ((WAY[0], 1), (WAY[1], -1)):
        c.quad(CONCRETE, (-3.3, y, FOOT), (FRONT, y, FOOT), (FRONT, y, HEAD), (-3.3, y, HEAD), (0, look, 0))
    c.quad(PAVING, (3, WAY[0], 0), (FRONT, WAY[0], 0), (FRONT, WAY[1], 0), (3, WAY[1], 0), (0, 0, 1))
    c.quad(PAVING, (-3.4, WAY[0], -.48), (3, WAY[0], 0), (3, WAY[1], 0), (-3.4, WAY[1], -.48), (0, 0, 1))
    # The paving of the street, with the slope at its south end
    street = s.Polygon([(33.5, -3.5), (66, -3.5), (66, -1), (62.3, -1), (62.3, 3.2), (SHOP, 6.6), (SHOP, 131), (FRONT, 131), (FRONT, 6.6), (36.6, 3.2), (36.6, -1), (33.5, -1)])
    c.flat(PAVING, street, 0)
    for (x0, g0), (x1, g1) in zip(SOUTH, SOUTH[1:]):
        c.ramp((x0, -3.5, 0), (x1, -3.5, 0), (x1, -9.5, g1), (x0, -9.5, g0), FOOT, 7)
    # Two long troughs of water with benches on both sides
    for y in (42, 66):
        if far:
            c.box("metal", 48.9, 50.1, y, y+12, 0, .75)
            continue
        ends = [(48.9, y+.9), (50.1, y+.9), (50.1, y+11.1), (48.9, y+11.1)]
        c.box("metal", 48.9, 50.1, y+.9, y+11.1, 0, .75, skip="SN")
        for a, b, top, k in ((y+.9, y, y, -1), (y+11.1, y+12, y+12, 1)):    # the ends lean out
            c.quad("metal", (48.9, a, 0), (50.1, a, 0), (50.1, b, .75), (48.9, b, .75), (0, k, -.5))
            c.quad("metal", (48.9, a, .75), (50.1, a, .75), (50.1, b, .75), (48.9, b, .75), (0, 0, 1))
            for x, j in ((48.9, -1), (50.1, 1)):
                c.quad("metal", (x, a, 0), (x, a, .75), (x, b, .75), (x, b, .75), (j, 0, 0))
        c.quad("glass", (49.1, y+.6, .76), (49.9, y+.6, .76), (49.9, y+11.4, .76), (49.1, y+11.4, .76), (0, 0, 1))
        for x in (46.6, 51.9):
            for k in range(3):
                a = y+1+k*3.8
                c.box("roof", x, x+.5, a, a+2.4, .38, .46, under=True)
                for b in (a+.2, a+2):
                    c.box("metal", x+.08, x+.42, b, b+.12, 0, .38, skip="T")
    # The supermarket
    c.solid("white", s.box(27.5, 131, 74.5, 181), FOOT, 4.35, "roof")
    c.box("white", 42, 71, 133.5, 181, 4.3, 5.85, "roof")
    c.box("white", 45.3, 54.3, 130.4, 141, FOOT, 9.1, "roof")
    c.quad("glass", (46, 130.36, .1), (53.6, 130.36, .1), (53.6, 130.36, 8.5), (46, 130.36, 8.5), (0, -1, 0))
    for x0, x1 in ((FRONT+.1, 45.2), (54.4, SHOP-.1)):
        c.quad("glass", (x0, 130.95, .1), (x1, 130.95, .1), (x1, 130.95, 3.6), (x0, 130.95, 3.6), (0, -1, 0))
    for k in range(6):                                  # the roof lights lean to the south
        y = 143.5+6.1*k
        c.quad("roof", (46.8, y, 5.8), (57.5, y, 5.8), (57.5, y+4, 9), (46.8, y+4, 9), (0, -1, 1))
        c.quad("glass", (46.8, y+4, 5.8), (57.5, y+4, 5.8), (57.5, y+4, 9), (46.8, y+4, 9), (0, 1, 0))
        for x, look in ((46.8, -1), (57.5, 1)):
            c.quad("white", (x, y, 5.8), (x, y+4, 5.8), (x, y+4, 9), (x, y+4, 9), (look, 0, 0))
    if not far:
        for x in (48.5, 51.1):
            c.quad("white", (x-.06, 130.33, .1), (x+.06, 130.33, .1), (x+.06, 130.33, 8.5), (x-.06, 130.33, 8.5), (0, -1, 0))
        for h in (3.2, 5.9):
            c.quad("white", (46, 130.33, h-.06), (53.6, 130.33, h-.06), (53.6, 130.33, h+.06), (46, 130.33, h+.06), (0, -1, 0))
        c.quad(CONCRETE, (29, 181.03, 2.2), (73, 181.03, 2.2), (73, 181.03, 2.3), (29, 181.03, 2.3), (0, 1, 0))
        for k in range(9):
            c.quad("dark", (31+4.7*k, 181.04, .2), (33.6+4.7*k, 181.04, .2), (33.6+4.7*k, 181.04, 1.6), (31+4.7*k, 181.04, 1.6), (0, 1, 0))
    return c


if __name__ == "__main__":
    here = Path(__file__).parent
    build(False).save(here / "foundling-court.glb")
    build(True).save(here / "foundling-court-far.glb")
