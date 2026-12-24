"""South approach. The road is offset from the centre of the southern gate."""

import numpy as np

from bridge import SIDES, drum, front, lights, panes, save
from suspension import gate, girder, span


def build(m, far):
    # The end walls run on past the edge of the deck to meet the generated ones.
    span(m, -1, [(-9.25, 9.21, 51.6, 12.88), (-9.22, 9.24, 53.36, 12.84),
                 (-7.91, 10.56, 135.44, 10.74), (-8.04, 10.27, 144.65, 10.5),
                 (-8.17, 10.36, 154, 10.25), (-8.23, 11.54, 157.26, 10.16),
                 (-4.16, 4.91, 159.05, 10.11)],
         14.25, [[(-8.17, 153.9), (-8.23, 155.12), (-8.58, 156.37), (-9.16, 157.06),
                  (-9.84, 157.45), (-9.68, 159.15)],
                 [(10.36, 153.9), (10.59, 155.18), (11.42, 156.36), (11.54, 156.86),
                  (11.45, 157.3), (11.24, 157.62), (10.13, 158.41), (9.77, 159.01),
                  (9.63, 159.28), (9.33, 160.45)]], far)
    gate(m, -1, 1.23, 139.08, 9.37, 10.64, far)
    rooms(m, far)
    for q, x in zip(SIDES, (-10.44, 12.18)):
        stair(m, x, q, far)
        # Shoreward anchor chains behind the portal, visible in photo 38.
        a, b = 1.23+q*9.97, (-9.13 if q < 0 else 12.13)
        bands = ((0, .39, "blue"),) if far else (
                (0, .42, "blue"), (-.36, .21, "white"), (.36, .21, "white"))
        anchor = front(m, b, -155.2, 1, 0)
        anchor.box("stone:granite", -.61, .61, 0, 9.91, -.6, .78)
        anchor.box("stone", -.61, .61, 9.89, 11.66, -.53, .72)
        for dx, dy, material in bands:
            depth = .49 if dx == 0 else .38
            girder(m, material, [(u+dx-dy, u+dx+dy, y, h-depth, h+depth) for u, y, h in
                                ((a, -143.21, 23.58), (b, -155.2, 11.2))])


def stair(m, x, q, far):
    # OSM 934173816/7. The octagonal stair towers rise between the round
    # corner turrets. Their lanterns stand higher than the gate battlements.
    y = -139.04
    if far:
        drum(m, "stone:granite", x, y, [(2.16, 13.7), (2.16, 28.21)], 8)
        for a in (-np.pi/4, 0, np.pi/4):
            panes(front(m, x, y, np.sin(a), -q*np.cos(a)), 0, .62, 19.11, 21.02, 1, 2.16*np.cos(np.pi/8))
        return
    drum(m, "stone:granite", x, y, [(1.54, 13.61), (2.16, 16.94), (2.16, 23.1),
                                     (2.4, 23.79), (2.4, 27.12)], 8)
    for r, h in ((2.2, 16.94), (2.23, 22.89), (2.5, 23.75), (2.56, 26.88)):
        drum(m, "stone", x, y, [(r-.16, h), (r, h+.19), (r, h+.39)], 8)
    for a in np.arange(8)*np.pi/4:
        f = front(m, x, y, np.sin(a), -np.cos(a))
        f.box("stone:granite", -.57, .57, 27.17, 28.03, 1.49, 2.22)
        f.box("stone", -.65, .65, 28.01, 28.26, 1.43, 2.31)
        if q*np.cos(a) > .5:
            lights(f, 0, .62, 19.11, 21.02, 1, 2, False)
            f.box("stone", -.87, .87, 24.03, 26.91, 2.13, 2.24)
            f.box("lead", -.07, .07, 24.5, 26.32, 2.2, 2.26)
            f.box("lead", -.41, .41, 25.57, 25.71, 2.2, 2.27)


def rooms(m, far):
    # Dressed stone rooms on the river wall, including the dining room
    # projecting to the east. Keep the engine rooms farther inland intact.
    f = front(m, 0, -139.5, 1, 0)
    for a, b, back, face, top in ((-12.81, -10.4, -4.43, 4.66, 14.23),
                                 (12.85, 14.88, -4.92, 4.75, 15.32),
                                 (14.83, 16.86, -4.9, 1.07, 14.91)):
        f.box("stone:granite", a, b, -6, top, back, face)
        if far:
            panes(f, (a+b)/2, 1.14, 10.98, 13.31, 2, face)
            continue
        for h, w in ((4.91, .08), (9.91, .19), (top-.42, .13)):
            f.box("stone", a-w, b+w, h, h+.27, back-w, face+w)
        f.box("slate", a-.05, b+.05, top-.16, top+.07, back-.05, face+.05)
        lights(f, (a+b)/2, 1.14, 10.98, 13.31, 2, face, False)
    for x, y, q, width in ((16.86, -141.42, 1, 5.97), (-12.81, -139.38, -1, 9.09)):
        side = front(m, x, y, 0, -q)
        for u in np.linspace(-width/2+1, width/2-1, 3 if q > 0 else 4):
            if far:
                panes(side, u, 1.24, 6.09, 8.86, 2, 0)
                panes(side, u, 1.15, 10.91, 13.32, 2, 0)
                continue
            lights(side, u, 1.24, 6.09, 8.86, 2, 0)
            lights(side, u, 1.15, 10.91, 13.32, 2, 0, False)
        if far:
            continue
        for u in (-width/2+.21, width/2-.21):
            side.box("stone", u-.21, u+.21, 2.04, 9.94, -.06, .18)


save(__file__, build)
