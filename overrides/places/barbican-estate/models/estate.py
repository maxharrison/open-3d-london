"""Barbican Estate. Plans use metres east and north of 532000,181000.
All heights in the drawings are above Ordnance Datum. The GLBs start at 14 m.
Run with PYTHONPATH=overrides/tools uv run --locked from the repository root.
"""
from pathlib import Path

import numpy as np
from kit import Model

ROOT = Path(__file__).parent
COLOURS = dict(concrete=0x90877A, glass=0x46535C, frame=0x483A31, white=0xE1DED0,
               brick=0x925D4E, leaves=0x587039, rail=0x455965, light=0xB9ACA0)


class Block(Model):
    def __init__(self, angle, far):
        super().__init__({k: (v, .35, .16) if k == 'glass' else (v, 0, .92) for k, v in COLOURS.items()})
        a = np.radians(angle)
        self.axes = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
        self.far = far

    def point(self, x, y, z):
        e, n = [x, y] @ self.axes
        return e, z - 14, -n

    def box(self, mat, x, y, a, b, low, high):
        self.hexa(mat, [self.point(i, j, z) for z in (low, high)
                        for i, j in ((x, y), (a, y), (a, b), (x, b))])

    def barrel(self, x, y, end, z, r, rise, mat='white'):
        # A semicircular fanlight at each end of a shallow vault.
        arc = np.linspace(0, np.pi, 5 if self.far else 10)
        for d in (y, end):
            edge = [self.point(x + r*np.cos(a), d, z + rise*np.sin(a)) for a in arc]
            if d == end:
                edge.reverse()
            self.add('glass', [[edge[0], a, b] for a, b in zip(edge[1:-1], edge[2:])])
            if not self.far:
                for a, b in zip(edge, edge[1:]):
                    self.beam(mat, a, b, .16, .21, self.point(0, 1, 14))
        for a, b in zip(arc, arc[1:]):
            p, q, u, v = [self.point(x + r*np.cos(t), d, z + rise*np.sin(t))
                          for d in (y, end) for t in (a, b)]
            self.add(mat, [[p, u, q], [q, u, v]])


def terrace(m, length, width, roof, floors=6):
    half, w = length/2, width/2
    bays = round(length/10.4)
    pitch = length/bays
    base = roof - 5.1 - floors*2.78
    box = m.box
    for x in np.linspace(-half+1, half-1, bays+1):
        for d in (-1, 1):
            y = d*(w-3)
            box('concrete', x-.76, y-.92, x+.76, y+.92, 7, base)
            if not m.far:
                box('concrete', x-1.3, y-1.45, x+1.3, y+1.45, base-1.4, base)
        if m.far and bays > 14:
            continue
        box('concrete', x-.76, -w+1, x+.76, w-1, base-1, base)
    box('glass', -half, 2-w, half, w-2, base, roof-4.9)
    for d in (-1, 1):
        box('concrete', d*half, 1-w, d*(half-.45), w-1, base-.6, roof-4.9)
        for i in range(floors+1):
            h = base + i*2.78
            box('concrete', -half, d*(w-2.1), half, d*w, h-.32, h+.24)
            if i == floors or m.far:
                continue
            box('rail', -half, d*(w-.23), half, d*(w-.15), h+1, h+1.08)
            box('frame', -half, d*(w-1.92), half, d*(w-2.04), h+1.92, h+2.04)
            for j in range(2*bays):
                x = j*pitch/2-half
                box('frame', x, d*(w-2.04), x+.14, d*(w-1.9), h+.24, h+2.47)
                box('rail', x, d*(w-.24), x+.08, d*(w-.15), h+.24, h+1)
                if (j*7+i*3+d) % 5 < 3:
                    box('brick', x+.3, d*(w-.55), x+2.4, d*(w-.08), h+.25, h+.55)
                    box('leaves', x+.2, d*(w-.65), x+2.53, d*(w+.03), h+.55, h+.72+.1*((i+j)%4))
        if not m.far:
            for x in np.linspace(-half, half, bays*6+1):
                box('frame', x-.034, d*(w-2.1), x+.034, d*(w-1.96), base, roof-5.1)
    box('concrete', -half, 1-w, half, w-1, roof-5.1, roof-4.5)
    box('glass', -half, 3-w, half, w-3, roof-4.5, roof-2)
    for i in range(bays):
        x = i*pitch-half
        for j in (.27, .73):
            m.barrel(x+j*pitch, 2.8-w, w-2.8, roof-2, .214*pitch, 2)
        box('concrete', x, 2-w, x+.35, w-2, roof-4.5, roof-1.6)


def lakeside(m):
    box = m.box
    # The map supplies the circular decks and their railings.
    box('brick', -32, -2, 34, 10, 8, 14.55)
    for x in range(-29, 31, 6):
        box('concrete', x-1, -1.9, x+1, -.3, 14.55, 15.16)
        box('leaves', x-.95, -1.85, x+.95, -.35, 15.16, 15.55)
        if not m.far:
            for y in (1, 5):
                box('frame', x-.12, y-.12, x+.12, y+.12, 14.55, 15.3)
                box('light', x-.65, y-.65, x+.65, y+.65, 15.3, 15.4)
    for x in range(-28, 32, 9):
        box('brick', x-.85, -25, x+.85, -23.3, 7, 13.1)
        box('light', x-.25, -24.4, x+.25, -23.9, 13.1, 13.3)


def houses(m, length, depth, roof, count, floors, vault=False):
    box = m.box
    w, bay = depth/2, length/count
    top = roof - (2.3 if vault else 1)
    base = top - 3*floors
    box('brick', -length/2, 1-w, length/2, w-1, 7, top)
    for i in range(count):
        x = i*bay-length/2
        box('brick', x, -w, x+.4, w, base-.2, top+.48)
        if vault:
            m.barrel(x+bay/2, -w, w, top, bay*.48, 2.3, 'rail')
        else:
            box('concrete', x, -w, x+bay, w, top, top+.26)
            box('brick', x+.6, -w+1, x+bay-.6, w-1, top+.26, roof)
        for d in (-1, 1):
            if m.far:
                box('glass', x+.4, d*(w-.9), x+bay-.1, d*(w-1), base, top)
                continue
            for j in range(floors):
                h = base+j*3
                box('glass', x+.45, d*(w-1.1), x+bay-.1, d*(w-.8), h+.1, h+2.7)
                box('concrete', x+.4, d*(w-1), x+bay, d*w, h, h+.25)
                box('frame', x+bay/2, d*(w-.8), x+bay/2+.1, d*(w-.7), h, h+2.7)
                box('rail', x+.4, d*(w-.1), x+bay, d*w, h+.94, h+1)
                if (i+j)%3 == 1:
                    box('leaves', x+.5, d*(w-.6), x+2.2, d*w, h+.25, h+.76)


# Name, OSM way, plan centre, direction of long side, function and dimensions.
PLANS = [
    ('andrewes-house', 34038671, 462, 695, -18.8, terrace, 120.5, 19, 48.2),
    ('willoughby-house', 34038672, 547, 728, 71.1, terrace, 137.1, 19, 48.2),
    ('speed-house', 34038670, 516, 801, -18.8, terrace, 86, 18.8, 48.2),
    ('defoe-house', 34038676, 238, 833, -19.1, terrace, 136.8, 19.2, 48.2),
    ('thomas-more-house', 34038677, 201, 727, -18.8, terrace, 99.2, 18.9, 48.2),
    ('mountjoy-house', 34038678, 250, 687, 71.1, terrace, 61.8, 18.8, 48.2),
    ('seddon-house', [-19322384, 270499392], 154.6, 771, 71.1, terrace, 72.6, 18.9, 48.1),
    ('ben-jonson-house', 34039995, 340, 948, 18.1, terrace, 187, 15.4, 49.1, 7),
    ('bunyan-court', 257777649, 160, 945, 18, terrace, 63.7, 15.5, 49.1, 7),
    ('bryer-court', 34040001, 199, 917, 108.1, terrace, 44.8, 11, 50.2, 7),
    ('john-trundle-court', 91973940, 129, 909, 108.1, terrace, 66.1, 18.4, 50.2, 7),
    ('wallside', [156193761, *range(1465327569, 1465327585)], 341, 652, -18.7, houses, 89.7, 11.8, 27.8, 16, 4),
    ('postern', list(range(1296455204, 1296455213)), 389, 670.5, 71.5, houses, 48.5, 12, 27.8, 9, 4),
    ('brandon-mews', 156268363, 520, 737, 71.3, houses, 89.7, 14.5, 25.1, 14, 3, True),
    ('lambert-jones-mews', [*range(1465133613, 1465133621), *range(834826741, 834826750),
                            *range(1472762027, 1472762041)], 187, 808.5, 71.2, houses, 57, 10.7, 21, 8, 2),
    ('gilbert-house', 34038673, 406.2, 748, 71.1, terrace, 83.6, 19.1, 48.2),
    ('lakeside-terrace', None, 339, 797, -18.8, lakeside),
]

if __name__ == '__main__':
    for name, _, east, north, angle, draw, *args in PLANS:
        for far in (False, True):
            model = Block(angle, far)
            draw(model, *args)
            model.save(ROOT / (name + ('-far' if far else '') + '.glb'))
