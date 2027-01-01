"""O'Donnell Court, the east half of the Brunswick Centre, with its shops and the wide opening to Brunswick Square. court.py draws
the flats, seen in a mirror, so here x runs from east to west: x = 102 less the place of Foundling Court.
The survey shows that the outer row stops for 44 m at the square. There the inner row stands on columns, and people walk below it
from the square to the shops. A raised terrace 27.4 m above the sea stands in front, over the way into the cinema, with steps from
the square, as OSM has them. No photo shows this side, so the columns, the front of the cinema and the steps to the shops are
guesses."""
from pathlib import Path

import shapely as s
from court import CONCRETE, Court, END, FOOT, LEVELS, PAVING, TALL

TOWERS = (20.1, 72.8, 125.3, 179)
FRONT = 43.4                                            # the shops
SPANS = [(-6.3, 15.6), (77.3, 120.8), (129.8, 174.5)]
HALL = (32.7, 51.8)                                     # the way through under the flats
HEAD = 5.4                                              # its ceiling, 2.4 m above the terrace


def portico(c, far):
    """The open side to the square, from the first tower to the second."""
    y0, y1 = 24.6, 68.3
    c.quad(CONCRETE, (TALL, y0, HEAD), (TALL, y1, HEAD), (TALL, y1, 13.4), (TALL, y0, 13.4), (-1, 0, 0))
    for f, x in ((8.1, 10.4), (10.75, 10.45), (13.4, 10.5)):
        c.box("white", x, TALL, y0, y1, f-.3, f+.95, CONCRETE, under=True, skip="E")
    n = 10
    for k in range(n+1):
        y = y0+.3+k*(y1-y0-.6)/n
        if far:
            c.box(CONCRETE, 10.4, 11.1, y-.25, y+.25, FOOT, 13.4, skip="ET")
        else:
            c.column(y, 10, FOOT, 10.5, 13.4, .25, .75)
    c.box("white", 10.4, TALL, y0, y1, HEAD, HEAD+.85, CONCRETE, under=True, skip="E")
    # The ground floor beside the way through, and the two low blocks in front of it
    for a, b in ((15.6, HALL[0]), (HALL[1], 77.3)):
        c.box("white", TALL, 28, a, b, FOOT, HEAD, skip="ET")
    c.quad("glass", (TALL-.05, 52.5, .1), (TALL-.05, 61.5, .1), (TALL-.05, 61.5, 4.2), (TALL-.05, 52.5, 4.2), (-1, 0, 0))
    c.box("white", 4.5, TALL, 24.4, 31, FOOT, 4.35, "roof")
    c.box("white", 4.5, TALL, 62, 68.5, FOOT, 4.35, "roof")
    for a, b in ((25, 30.4), (62.6, 67.9)):
        c.pane(4.5, (a+b)/2, b-a, .5, 3.2, -1)
    # Under the flats: the ceiling and two rows of columns
    c.quad("white", (TALL, HALL[0], HEAD), (TALL, HALL[1], HEAD), (28, HALL[1], HEAD), (28, HALL[0], HEAD), (0, 0, -1))
    c.quad("white", (27.88, HALL[0], 5.05), (27.88, HALL[1], 5.05), (27.88, HALL[1], HEAD), (27.88, HALL[0], HEAD), (-1, 0, 0))     # the back of the lowest balcony
    for x in (13.2, 20, 26.6):
        for k in range(4):
            y = HALL[0]+2.6+k*4.63
            if x < 24 and 42.4 < y < 51:                # the steps and the cinema stand there
                continue
            c.box(CONCRETE, x, x+.6, y-.3, y+.3, FOOT, HEAD, skip="T")


def terrace(c, far):
    """The raised terrace over the way into the cinema, with steps to the square and to the shops and a slope to the south."""
    top = 3.0
    c.solid("white", s.box(-2, 43, 14, 50.7), FOOT, top, PAVING)
    c.box("dark", 14, 22, 47.1, 50.7, FOOT, top, PAVING)
    c.quad("glass", (22.05, 47.3, .1), (22.05, 50.5, .1), (22.05, 50.5, 2.6), (22.05, 47.3, 2.6), (1, 0, 0))
    c.quad("glass", (14.2, 47.05, 1.9), (21.8, 47.05, .3), (21.8, 47.05, 2.6), (14.2, 47.05, 2.6), (0, -1, 0))
    c.ramp((14, 43, top), (14, 47.1, top), (20.5, 47.1, 0), (20.5, 43, 0), FOOT, 16)
    c.ramp((-2, 47, top), (-2, 43, top), (-9, 43, -1.42), (-9, 47, -1.42), FOOT, 24)     # down to the pavement of the square
    c.ramp((-1, 43, top), (2.2, 43, top), (2.2, 33.5, 0), (-1, 33.5, 0), FOOT)
    # White walls round it, with gaps for the steps
    wall = lambda x0, x1, y0, y1: c.box("white", x0, x1, y0, y1, top, top+.95)
    wall(-2, 14, 50.5, 50.7)
    wall(2.2, 14, 43, 43.2)
    wall(-2, -1, 43, 43.2)
    wall(-2, -1.8, 47, 50.5)
    wall(14, 22, 50.5, 50.7)
    wall(14.2, 22, 47.1, 47.3)
    wall(21.8, 22, 47.3, 50.5)


def build(far):
    c = Court(far, True)
    c.outer(SPANS)
    for y in TOWERS:
        c.tower(y)
    c.passages(-1, END)
    c.inner()
    c.box(CONCRETE, 3.6, 28, 174, END, FOOT, 4.4, skip="ST")
    portico(c, far)
    terrace(c, far)
    # The shops on both sides of the way through, their roof and the vents on it
    c.corner([(9, -5.6), (36, -5.6), (36, -1), (39.7, -1), (39.7, 3.2), (FRONT, 6.6), (FRONT-.3, 6.9), (9, 6.9)],
             [((12, -5.6), (36, -5.6)), ((36, -5.6), (36, -1)), ((39.7, -1), (39.7, 3.2)), ((39.7, 3.2), (FRONT, 6.6))])
    for y0, y1 in ((6.9, HALL[0]), (HALL[1], 131)):
        c.quad("roof", (19, y0, 4.35), (FRONT-.3, y0, 4.35), (FRONT-.3, y1, 4.35), (19, y1, 4.35), (0, 0, 1))
        c.shops(FRONT, max(y0, 6.6), y1, canopy=3.2)
    for y, look in ((HALL[0], 1), (HALL[1], -1)):       # the ends of the shops at the way through
        c.quad("white", (27.9, y, FOOT), (FRONT, y, FOOT), (FRONT, y, 5.05), (27.9, y, 5.05), (0, look, 0))
        for k in range(3):
            x = 29+k*4.75
            c.quad("glass", (x, y+.05*look, .1), (x+4.3, y+.05*look, .1), (x+4.3, y+.05*look, 3.3), (x, y+.05*look, 3.3), (0, look, 0))
    for y in (20.5, 72.5, 122.5):
        c.vent(32.5, 41, y)
    # The paving under the flats, and in front of them as far as the ground of the square
    floor = s.union_all([s.box(TALL, HALL[0], FRONT, HALL[1]), s.box(-1, 31, TALL, 43)])
    c.flat(PAVING, floor, 0)
    c.ramp((-1, 43, 0), (-1, 31, 0), (-4.5, 31, -.62), (-4.5, 43, -.5), FOOT)
    c.quad(CONCRETE, (-1, 31, FOOT), (4.5, 31, FOOT), (4.5, 31, 0), (-1, 31, 0), (0, -1, 0))
    return c


if __name__ == "__main__":
    here = Path(__file__).parent
    build(False).save(here / "odonnell-court.glb")
    build(True).save(here / "odonnell-court-far.glb")
