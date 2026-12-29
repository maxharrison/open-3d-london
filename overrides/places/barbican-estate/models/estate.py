"""Barbican Estate. Plans use metres east and north of 532000,181000.
All heights in the drawings are above Ordnance Datum. The GLBs start at 14 m.
Run with PYTHONPATH=overrides/tools uv run --locked from the repository root.
"""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

ROOT = Path(__file__).parent
# The viewer gives stucco the fine-grained relief of its render scan.
COLOURS = dict(stucco=0x726D64, glass=0x46535C, frame=0x483A31, white=0xE1DED0,
               brick=0x684A40, leaves=0x496232, ivy=0x334829, rail=0x455965, light=0xA39887)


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
            box('stucco', x-.76, y-.92, x+.76, y+.92, 7, base)
            if not m.far:
                box('stucco', x-1.3, y-1.45, x+1.3, y+1.45, base-1.4, base)
        if m.far and bays > 14:
            continue
        box('stucco', x-.76, -w+1, x+.76, w-1, base-1, base)
    box('glass', -half, 2-w, half, w-2, base, roof-4.9)
    for d in (-1, 1):
        box('stucco', d*half, 1-w, d*(half-.45), w-1, base-.6, roof-4.9)
        if length < 75 or (floors == 7 and length < 100):
            box('brick', d*half, -2, d*(half+1), 2, 8, roof-4.9)
            for j in range(floors):
                z = base+j*2.78
                box('stucco', d*half, 1-w, d*(half+1.1), w-1, z-.3, z+.27)
                if not m.far:
                    for side in (-1, 1):
                        box('glass', d*half, side*2, d*(half+.1), side*(w-2), z+.27, z+2.48)
                        box('rail', d*(half+1), side*2, d*(half+1.1), side*(w-1), z+1, z+1.1)
        for i in range(floors+1):
            h = base + i*2.78
            box('stucco', -half, d*(w-2.1), half, d*w, h-.32, h+.24)
            if i == floors or m.far:
                continue
            box('rail', -half, d*(w-.23), half, d*(w-.15), h+1, h+1.08)
            box('frame', -half, d*(w-1.92), half, d*(w-2.04), h+1.92, h+2.04)
            for j in range(2*bays):
                x = j*pitch/2-half
                box('frame', x, d*(w-2.04), x+.14, d*(w-1.9), h+.24, h+2.47)
                box('rail', x, d*(w-.24), x+.08, d*(w-.15), h+.24, h+1)
                seed = (j*37 + i*59 + d*11 + j*i*7) % 101
                if seed < 77:
                    box('brick', x+.3, d*(w-.55), x+2.4, d*(w-.08), h+.25, h+.55)
                    right = x+2.6+seed%13*.13
                    green = 'ivy' if seed%4 == 0 else 'leaves'
                    box(green, x+.14, d*(w-.63), right, d*(w+.15), h+.52, h+.77+.065*(seed%6))
                    # Clumps of trailing foliage over the concrete edge.
                    for k in range(1+seed%3):
                        a = x+.23+k*.85
                        b = min(a+.63+.07*(seed%5), right)
                        drop = .21 + ((seed*11+k*17)%29)*.04
                        centre = (a+b)/2
                        tip = m.point(centre, d*(w+.48), h+.62-drop*.4)
                        edge = [m.point(t, d*(w+.12), z) for t, z in
                                [(a, h+.83), (b, h+.73), (b-.13, h+.37-drop*.76),
                                 (centre+.08, h+.36-drop), (a+.07, h+.42-drop*.65)]]
                        shade = 'ivy' if (seed+k)%3 else 'leaves'
                        for u, v in zip(edge, edge[1:]+edge[:1]):
                            m.add(shade, [[u, v, tip][::d]])
        if not m.far:
            for x in np.linspace(-half, half, bays*6+1):
                box('frame', x-.034, d*(w-2.1), x+.034, d*(w-1.96), base, roof-5.1)
    box('stucco', -half, 1-w, half, w-1, roof-5.1, roof-4.5)
    box('glass', -half, 3-w, half, w-3, roof-4.5, roof-2)
    for i in range(bays):
        x = i*pitch-half
        for j in (.27, .73):
            m.barrel(x+j*pitch, 2.8-w, w-2.8, roof-2, .214*pitch, 2)
        box('stucco', x, 2-w, x+.35, w-2, roof-4.5, roof-1.6)


def paving(m, ring, height):
    m.prism('brick', np.array(ring) @ m.axes, -6, height-14)


def churchyard(m):
    # OSM way 1467662608, inset on the water side to keep the bank edge.
    outline = [(-71, 12.9), (-73.9, 4.3), (-25.4, -12.3), (-26.1, -14.5), (30.7, -34),
               (35.4, -20), (25, -16.6), (28.4, -6.5), (38.8, -10), (40.6, -4.7),
               (47.5, -7), (51.7, 5.4), (33.6, 11.5), (40.4, 31.3), (-5.2, 46.8),
               (-11.6, 28.2), (-24.4, 32.5), (-26.3, 26.8), (-49.8, 34.7), (-50.3, 33.4),
               (-53.1, 34.3), (-52.6, 35.7), (-54.9, 36.4), (-63.7, 10.4)]
    paving(m, s.Polygon(outline).buffer(-.65, join_style='mitre').exterior.coords[:-1], 15.63)


def lakeside(m):
    box = m.box
    # Way 34040002. The survey places the level apron just above the water.
    # Its projection removes the automatic dock railings at the seating bays.
    edge = [(-37.6, 20.3), (-37.1, -8.5), (-35.5, -16.6), (-28, -16.6),
            (-28, -12.5)]
    for x in (-21.5, -10.8, -.2, 10.5):
        edge.extend([(x-1.65, -12.5), (x-1.65, -18.2), (x+1.65, -18.2), (x+1.65, -12.5)])
        box('brick', x-1.65, -18.2, x+1.65, -17.85, 14.77, 15.21)
    for x in (37.1, 47.8, 58.2):
        edge.extend((x+3.87*np.cos(t), -12.5+4.6*np.sin(t)) for t in np.linspace(np.pi, 0, 13))
    edge.extend([(69.9, -7.9), (68, 4.8), (32.6, 4.8), (32.5, 20.3)])
    # Leave the centres one step below the apron. The generated ground limits
    # the depth. Only the top face of the paving needs the five cutouts.
    seats = (-26.9, -16.2, -5.5, 5.1, 15.9)
    wells = [s.Point(x, -7.25).buffer(2.55, quad_segs=3 if m.far else 7) for x in seats]
    paving(m, edge, 14.77)
    m.tris['brick'].pop()
    top = s.Polygon(edge).difference(s.union_all(wells))
    for face in s.get_parts(s.constrained_delaunay_triangles(top)):
        m.add('brick', [m.point(x, y, 14.77) for x, y in s.orient_polygons(face).exterior.coords[:-1]])
    for x, well in zip(seats, wells):
        paving(m, well.exterior.coords[:-1], 14.60)
        rim = list(well.exterior.coords)
        for a, b in zip(rim, rim[1:]):
            u, v, q, r = [m.point(*p, z) for z in (14.60, 14.77) for p in (a, b)]
            m.add('brick', [[u, v, q], [v, r, q]])
        arc = np.linspace(1.98, 2*np.pi+1.16, 13 if m.far else 29)
        for a, b in zip(arc, arc[1:]):
            for inner, outer, low, high in [(2.47, 3.47, 14.60, 15.02), (3.11, 3.47, 15.02, 15.25)]:
                if m.far and low > 15:
                    continue
                m.hexa('brick', [m.point(x+r*np.cos(t), -7.25+r*np.sin(t), z)
                                 for z in (low, high) for t, r in ((a, inner), (a, outer), (b, outer), (b, inner))])
    for x in range(-29, 31, 6):
        box('stucco', x-1, -1.9, x+1, -.3, 14.77, 15.32)
        box('leaves', x-.95, -1.85, x+.95, -.35, 15.32, 15.68)
        if not m.far:
            for y in (1, 5):
                box('frame', x-.12, y-.12, x+.12, y+.12, 14.77, 15.48)
                box('light', x-.65, y-.65, x+.65, y+.65, 15.48, 15.58)
    for x in range(-28, 32, 9):
        box('brick', x-.85, -25, x+.85, -23.3, 7, 13.1)
        box('light', x-.25, -24.4, x+.25, -23.9, 13.1, 13.3)
        if not m.far:
            for t in np.arange(7)*2*np.pi/7:
                dx, dy = .58*np.cos(t), .58*np.sin(t)
                start = m.point(x, -24.15, 13.3)
                for f in (.32, .62, 1):
                    stop = m.point(x+f*dx, -24.15+f*dy, 13.3+2.7*f-3.1*f*f)
                    m.beam('white', start, stop, .028, .028, m.point(-dy/.58, dx/.58, 14))
                    start = stop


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
            box('stucco', x, -w, x+bay, w, top, top+.26)
            box('brick', x+.6, -w+1, x+bay-.6, w-1, top+.26, roof)
        for d in (-1, 1):
            if m.far:
                box('glass', x+.4, d*(w-.9), x+bay-.1, d*(w-1), base, top)
                continue
            for j in range(floors):
                h = base+j*3
                box('glass', x+.45, d*(w-1.1), x+bay-.1, d*(w-.8), h+.1, h+2.7)
                box('stucco', x+.4, d*(w-1), x+bay, d*w, h, h+.25)
                box('frame', x+bay/2, d*(w-.8), x+bay/2+.1, d*(w-.7), h, h+2.7)
                box('rail', x+.4, d*(w-.1), x+bay, d*w, h+.94, h+1)
                if (i+j)%3 == 1:
                    box('leaves', x+.5, d*(w-.6), x+2.2, d*w, h+.25, h+.76)


def crescent(m):
    # Radial bays about the Sculpture Court, with two straight returns.
    box = m.box
    def sector(mat, start, end, inner, outer, low, high):
        m.hexa(mat, [m.point(r*np.cos(a), r*np.sin(a), z) for z in (low, high)
                     for a, r in ((start, inner), (start, outer), (end, outer), (end, inner))])

    angles = np.radians(np.linspace(-19, 161, 28))
    for i, (a, b) in enumerate(zip(angles, angles[1:])):
        sector('glass', a, b, 30.4, 43.4, 22, 47.2)
        sector('stucco', a, b, 29, 44, 46.9, 47.8)
        sector('stucco', a, a+.014, 29.3, 44.1, 18, 48)
        if i%3 == 0:
            sector('stucco', a, a+.05, 35, 39, 7, 51.5)
        for z in ([31, 39] if m.far else np.arange(23, 46, 2.96)):
            sector('stucco', a, b, 29.5, 43.9, z, z+.64)
            if not m.far:
                sector('rail', a, b, 29.6, 29.7, z+1.37, z+1.48)
                sector('frame', a+.057, a+.061, 30.2, 43.6, z, z+3)
    axes = m.axes
    m.axes = np.array([[.946, -.325], [.325, .946]])
    for d in (-1, 1):
        box('glass', d*30.4, -20, d*43.4, .1, 21, 47.2)
        for z in np.arange(22.8, 48, 2.96):
            box('stucco', d*29.6, -20, d*44, 0, z, z+.6)
        for y in ([-20] if m.far else [-20, -15, -10, -5]):
            box('stucco', d*29.4, y, d*44, y+.55, 18, 48)
    m.axes = axes


def arts(m):
    box = m.box
    box('glass', -32, -10, 32, 14, 7, 32.4)
    box('stucco', -33, -12, 33, 15, 31.5, 32.6)
    for x in range(-20, 31, 10):
        box('stucco', x-3.45, -17, x+3.45, 17, 25, 32.45)
        box('glass', x-3, -17.1, x+3, -17, 26, 30.9)
        box('stucco', x-.88, -11.45, x+.88, 14, 8, 32.6)
        box('stucco', x-3, 3, x+3, 11, 32.6, 34)
        for y in (-14, 15):
            box('white', x-2.8, y-1, x+2.8, y+1, 23.65, 25)
    for z in (20.95, 25, 31.5):
        left = -20 if z < 22 else -34
        box('stucco', left, -18, 34, -10, z-.85, z)
        box('brick', left, -18, 34, -17.6, z, z+.92)
        box('stucco', left, -18.1, 34, -17.5, z+.92, z+1.07)
        if not m.far:
            for x in range(left+2, 32, 5):
                box('leaves', x, -17.6, x+2.5, -16.5, z+.86, z+1.47)
    for x in (-20, -10, 0, 10, 20):
        box('stucco', x-3.7, -8, x+3.7, -.5, 32.6, 36.2)
        box('rail', x-3.4, -7.7, x+3.4, -.8, 36.2, 36.6)
    if not m.far:
        for x in range(-32, 33, 2):
            box('frame', x-.07, -11.2, x+.07, -11, 14.5, 25)
            box('rail', x-.05, -17.2, x+.05, -17, 26, 31)


def conservatory(m):
    # Glass ridges around the solid theatre fly tower.
    box = m.box
    box('stucco', -9, -6, 10, 20, 7, 45.9)
    # The three ribs of the lake elevation rise into the greenhouse.
    for x in (-17, -6, 5):
        box('stucco', x-1.5, -33, x+1.5, -27, 24.4, 36.6)
        box('glass', x-1.1, -33.15, x+1.1, -33, 25, 36)
    box('glass', -24, -46, 13, -41.5, 7, 18.3)
    box('stucco', -24.5, -46.5, 13, -41.2, 18.3, 18.8)
    for x in np.arange(-24, 13, 3):
        box('frame', x, -46.2, x+.22, -46, 14.4, 18.3)
    for x in range(-8, 10, 3):
        box('frame', x, -6.2, x+.4, -6, 35, 45.9)
    for a, b, y, end, h in [(-24, -9, -28, 33, 37), (-9, 9, -28, -6, 35),
                            (10, 26, -20, 13, 34.7), (-9, 6, 20, 31, 36)]:
        box('stucco', a, y, b, end, 24.1, 25)
        if a < 0:
            box('stucco', a+1, y+1, b-1, end-1, 7, 24.1)
        box('glass', a, y, b, end, 25, h)
        for left, right in ((a, (a+b)/2), (b, (a+b)/2)):
            m.hexa('glass',
                   [m.point(x, t, z) for k in (h-.25, h) for x, t, z in
                    ((left, y, k), (right, y, k+4), (right, end, k+4), (left, end, k))])
            for t in (y, end):
                tri = [m.point(left, t, h), m.point(right, t, h), m.point(right, t, h+4)]
                m.add('glass', [tri if (left < right) == (t == y) else tri[::-1]])
            if not m.far:
                for t in np.linspace(y, end, round((end-y)/1.7)+1):
                    m.beam('white', m.point(left, t, h), m.point(right, t, h+4), .15, .13, m.point(0, 1, 14))
                    box('white', left-.08, t-.06, left+.08, t+.06, 25, h)
                for f in (.25, .5, .75, 1):
                    x = left + f*(right-left)
                    box('rail', x-.07, y, x+.07, end, h+4*f, h+4*f+.12)


def school(m, length, depth, top, levels, pitch, brick=False, arcade=0):
    box = m.box
    a, b = length/2, depth/2
    mat = 'brick' if brick else 'stucco'
    low = top-3.35*levels
    box(mat, -a, 1-b, a, b-1-arcade, 7, low)
    box('glass', -a, 1-b, a, b-1-arcade, low, top)
    box(mat, -a, -b, a, b, top-.5, top)
    for d in (-1, 1):
        box(mat, d*a, -b, d*(a-.6), b-arcade, low, top+.6)
        edge = b-arcade if d == 1 else b
        for h in np.linspace(low, top, levels+1):
            box('stucco', -a, d*(edge-1), a, d*(edge-.27), h-.71, h)
            if not m.far:
                for x in np.arange(-a+.8, a-1, 1.55):
                    box('frame', x, d*(edge-1.1), x+.1, d*(edge-.9), h-3.35, h-.65)
    for x in np.linspace(-a, a-.66, round(length/pitch)+1):
        box(mat, x, -b, x+.66, b-arcade, low-1, top+.88)
        if not m.far:
            m.barrel(x+.33, -b, b, top+.88, .35, .3)
    box('rail', -a*.7, -b*.4, a*.45, b*.4, top, top+1.15)


def church(m):
    box = m.box
    box('stucco', -18, -10, 19, 10, 8, 23.9)
    box('light', -18, -5, 21, 5, 22, 28.8)
    for d in (-1, 1):
        m.hexa('rail', [m.point(x, y, z) for h in (28.6, 29) for x, y, z in
                        [(-18, d*5, h), (21, d*5, h), (21, 0, h+1.45), (-18, 0, h+1.45)]])
        for x in np.linspace(-18, 18, 8):
            box('light', x-.43, d*9.9, x+.43, d*10.84, 14, 23.8)
            if x > 17:
                continue
            for y, h, r in ((10, 17, 1.5), (5, 24.35, 1)):
                a = x+2.55
                box('glass', a-r, d*y, a+r, d*(y+.09), h, h+2.5)
                if m.far:
                    continue
                for side in (-1, 1):
                    t = a+side*r
                    m.add('glass', [[m.point(i, d*(y+.09), z) for i, z in
                                     ((a, h+2.5), (t, h+2.5), (a, h+2.5+r))][::side*d]])
                    m.beam('light', m.point(t, d*(y+.13), h+2.5), m.point(a, d*(y+.13), h+2.5+r),
                           .2, .2, m.point(0, 1, 14))
                    box('light', a+side*.4-.06, d*(y+.08), a+side*.4+.06, d*(y+.19), h, h+2.9)
        if not m.far:
            for x in range(-18, 19):
                for y, z in ((10, 23.9), (5, 28.8)):
                    box('light', x, d*y, x+.56, d*(y-.5), z, z+.52)
    box('glass', 21, -3, 21.1, 3, 17, 25)
    for j in range(-3, 4):
        box('light', 21.1, j-.09, 21.25, j+.09, 17, 25)
    box('light', -25, -4.2, -16.4, 4.2, 7, 37)
    box('brick', -25, -4.2, -16.4, 4.2, 37, 44.4)
    for z in (36.9, 43.6, 44.4):
        box('frame', -25.35, -4.55, -16.05, 4.55, z, z+.34)
    for d in (-1, 1):
        for side in (-1, 1):
            x = -20.7+side*3.84
            box('brick', x-.35, d*3.5, x+.35, d*4.2, 44.4, 46.2)
            for z in (31, 38):
                box('frame', -20.7+side*.12, d*4.2, -20.7+side*1.24, d*4.3, z, z+3.7)
                box('frame', -20.7+d*4.3, side*.12, -20.7+d*4.4, side*1.24, z, z+3.7)
    for z, r, h, mat in [(44.6, 2, 45.5, 'frame'), (45.5, 1.6, 48, 'glass'), (48, 2, 48.5, 'rail'),
                         (48.5, 1.4, 49.2, 'rail'), (49.2, .24, 50.7, 'frame')]:
        ring = [(-20.7+r*np.cos(t), r*np.sin(t)) for t in np.arange(8)*np.pi/4]
        m.prism(mat, ring @ m.axes, z-14, h-14)


# The outlines of the raised decks are OSM building ways. Keep the passages
# under them open. The paving and the underside are in both distance files.
DECKS = {
    1412262630: [
        (309.2, 875.9), (307.4, 871.0), (289.2, 876.8), (291.4, 882.9), (281.6, 879.7), (281.0, 877.8),
        (275.8, 876.2), (272.3, 886.8), (195.6, 861.7), (184.9, 865.4), (398.5, 935.2), (404.9, 915.6),
        (406.7, 915.0), (415.6, 888.0), (412.1, 886.9), (413.0, 884.1), (415.7, 884.4), (417.7, 882.7),
        (428.6, 849.7), (431.5, 846.8), (435.2, 845.0), (483.9, 828.4), (476.7, 807.2), (419.4, 838.8),
        (393.0, 880.4), (369.4, 904.8), (344.9, 908.7), (322.1, 897.1), (317.4, 892.2), (313.7, 886.6),
        (310.0, 878.4), (308.5, 879.1), (308.5, 882.4), (306.1, 883.0), (304.6, 882.2), (302.9, 875.2),
        (306.9, 874.0), (307.7, 876.1),
    ],
    1526205272: [
        (389.8, 729.5), (515.1, 686.9), (547.2, 780.7), (486.2, 801.5), (494.3, 824.8), (568.1, 799.6),
        (567.8, 798.7), (571.1, 797.6), (571.4, 798.5), (586.2, 793.4), (540.1, 658.3), (527.8, 662.5),
        (522.5, 647.0), (518.2, 648.5), (523.5, 664.0), (383.6, 711.5),
    ],
    1412262629: [
        (302.2, 820.9), (178.8, 863.5), (184.9, 865.4), (195.6, 861.7), (272.3, 886.8), (275.8, 876.2),
        (253.9, 869.0), (256.4, 861.6), (258.0, 862.1), (257.4, 859.2), (281.0, 851.0), (289.2, 876.8),
        (306.4, 870.7), (304.8, 864.4), (313.1, 861.4), (309.9, 851.6), (306.8, 852.7), (304.0, 844.7),
        (307.2, 843.6), (301.1, 826.4), (303.8, 825.5),
    ],
    1412262634: [
        (398.5, 935.2), (393.9, 949.0), (250.7, 903.7), (251.7, 900.6), (216.6, 889.2), (215.7, 892.2),
        (131.9, 864.8), (136.9, 849.7),
    ],
    1181461156: [
        (215.7, 892.2), (118.2, 860.3), (110.9, 865.0), (105.9, 901.2), (104.7, 927.7), (105.2, 952.4),
        (108.0, 982.2), (114.8, 984.5), (147.4, 885.1), (160.4, 889.3), (139.6, 952.8), (190.7, 969.4),
        (192.5, 963.9), (188.1, 962.5), (189.1, 959.4), (193.6, 960.8), (196.7, 951.7), (192.1, 950.2),
        (195.6, 939.6), (197.7, 940.3), (205.3, 919.1), (211.9, 920.6), (216.6, 899.6), (213.6, 898.6),
        (214.1, 897.1), (212.7, 896.1), (212.3, 894.2), (213.5, 892.5),
    ],
    270499385: [
        (116.1, 830.7), (121.1, 800.0), (150.7, 789.9), (152.0, 793.6), (124.8, 802.9), (120.4, 829.1),
        (120.9, 836.2), (123.1, 839.4), (126.2, 841.6), (138.2, 845.7), (141.9, 834.5), (144.5, 835.4),
        (140.8, 846.6), (167.0, 855.2), (172.6, 853.3), (173.9, 857.3), (167.1, 859.6), (139.5, 850.6),
        (131.6, 874.6), (130.6, 874.3), (123.7, 895.4), (122.1, 894.8), (136.9, 849.7), (122.8, 844.6),
        (119.7, 842.0), (117.5, 838.6), (116.3, 834.7),
    ],
    1412262603: [
        (407.7, 798.7), (443.9, 816.7), (445.4, 815.1), (438.4, 798.9), (436.0, 797.5), (435.0, 794.2),
        (430.3, 795.7), (427.8, 788.3), (411.2, 793.6), (408.0, 783.6), (372.8, 795.4), (375.6, 803.0),
        (382.5, 800.5), (382.0, 799.3), (385.1, 798.2), (385.5, 799.5), (392.5, 797.2), (392.1, 795.9),
        (395.1, 794.8), (395.5, 796.0), (402.6, 793.6), (402.2, 792.4), (405.4, 791.3),
    ],
}


def podium(m, origin, osm, paths, stairs, garden=()):
    def slab(ring, z, colour='brick'):
        m.prism('stucco', np.asarray(ring)-origin, z-14.52, z-14, colour)
        underside = m.tris[colour][-1][:, ::-1].copy()
        underside[:, :, 1] -= .52
        m.add('stucco', underside)

    def span(a, b, width, z, end, sides):
        start, stop = np.array(a)-origin, np.array(b)-origin
        dist = np.linalg.norm(stop-start)
        u = (stop-start)/dist
        v = np.array([-u[1], u[0]])

        def point(t, offset, height):
            return m.point(*(start+u*t+v*offset), height)

        def beam(mat, x, y, length, breadth, h, k):
            m.hexa(mat, [point(i, j, level) for level in (h, k)
                         for i, j in ((x, y), (x+length, y), (x+length, y+breadth), (x, y+breadth))])

        if z == end:
            beam('brick', -.18, -width/2, dist+.36, width, z-.46, z)
            for x in np.arange(5, dist-1, 17):
                beam('stucco', x-.55, -.58, 1.1, 1.16, 7, z-.46)
                beam('stucco', x-1, -width*.4, 2, width*.8, z-1, z-.46)
        else:
            count = int(np.ceil((end-z)/.17))
            if m.far:
                m.hexa('stucco', [point(t, y, h+k) for k in (-.48, 0) for t, y, h in
                                    [(0, -width/2, z), (dist, -width/2, end), (dist, width/2, end), (0, width/2, z)]])
            for i in range(0 if m.far else count):
                h = z+(end-z)*(i+1)/count
                beam('stucco', i*dist/count, -width/2, dist/count, width, h-.48, h)
            beam('stucco', 0, -.55, .6, 1.1, 7, z-.4)
        for d in sides:
            # Leave the ends of each parapet open at the junctions.
            margin = min(7, dist*.25) if z == end else .32
            offset = d*(width/2-.12)
            edging = [(.52, 1.04, 'stucco')] if m.far else [(.5, .94, 'stucco'), (1.03, .14, 'light')]
            for h, size, colour in edging:
                m.beam(colour, point(margin, offset, z+h), point(dist-margin, offset, end+h), size, .24, m.point(*v, 14))
            if not m.far and z == end:
                for x in np.arange(margin+.3, dist-margin, 4):
                    beam('stucco', x, offset-.2, .25, .4, z, z+1.12)

    for way in osm:
        slab(DECKS[way], 21)
        for x, y in DECKS[way][::5]:
            a, b = np.array([x, y])-origin
            m.box('stucco', a-.52, b-.52, a+.52, b+.52, 7, 20.48)
    for a, b, width, sides in paths:
        span(a, b, width, 21.03, 21.03, sides)
    for a, b, width, floor in stairs:
        span(a, b, width, floor, 21.03, (-1, 1))
    for x, y, radius, h in garden:
        for r, bottom, top, mat in [(radius, h, h+.65, 'stucco'), (radius-.25, h+.65, h+.78, 'leaves')]:
            ring = [(x+r*np.cos(t), y+r*np.sin(t)) for t in np.arange(12)*np.pi/6]
            m.prism(mat, np.array(ring)-origin, bottom-14, top-14)
        if not m.far:
            for t in np.arange(9)*2*np.pi/9:
                a, b = np.array([x+radius*.56*np.cos(t), y+radius*.56*np.sin(t)])-origin
                m.box('leaves', a-.6, b-.6, a+.6, b+.6, h+.78, h+1.1+.37*np.cos(4*t))


def court(m):
    ring = [(r*np.cos(t), r*np.sin(t)) for r, a, b in [(29, -19, 161), (22, 161, -19)]
            for t in np.radians(np.linspace(a, b, 29))]
    m.prism('brick', ring, 6.4, 7)
    m.prism('stucco', ring, 10, 10.4)
    m.add('light', m.tris['stucco'][-1][:, ::-1].copy()-[0, .4, 0])
    m.box('brick', -25, -20, 25, 1, 8, 20.95)
    for t in np.radians(np.linspace(-16, 158, 18)):
        x, y = 23*np.cos(t), 23*np.sin(t)
        foot = [(x+.62*np.cos(a), y+.62*np.sin(a)) for a in np.arange(10)*np.pi/5]
        m.prism('stucco', foot, -7, 10)
        if not m.far:
            m.prism('white', np.array(foot)*1.12, 9.88, 10)
    for r, z, mat in [(22, 20.97, 'brick'), (17, 21.12, 'stucco'), (15, 21.16, 'brick')]:
        m.prism(mat, [(r*np.cos(t), r*np.sin(t)) for t in np.arange(32)*np.pi/16], -6, z-14)


# Name, OSM way, plan centre, direction of long side, function and dimensions.
PLANS = [
    ('john-wesley-highwalk', [1467918014, 1467918016], 168, 701, 0, podium, (168, 701), [], [
        ((143, 687), (179, 674.5), 4, ()), ((143, 687), (157.8, 731.5), 4, ()),
        ((157, 722.5), (225, 699.5), 2.8, ())], []),
    ('ben-jonson-place', 1412262630, 350, 882, 0, podium, (350, 882), [1412262630], [], [],
        [(318, 910, 3, 21), (336, 916, 3, 21), (366, 918, 2, 21)]),
    ('sculpture-court', 834826783, 352, 864, 0, court),
    ('andrewes-highwalk', 1526205272, 487, 737, 0, podium, (487, 737), [1526205272], [
        ((398.8, 726.4), (419.7, 787.6), 4.1, (-1, 1)),
        ((398.8, 726.4), (395, 716), 4.1, ()),
        ((407, 703.92), (517, 666.57), 3.6, (-1,)),
        ((404.7, 724), (539.1, 678.3), 3.6, (1,)),
        ((581.9, 791.2), (504.6, 817.7), 3.8, (1,)),
        ((504.6, 817.7), (491.9, 817.9), 3.8, ()),
        ((491.9, 817.9), (481.5, 821.4), 3.8, (-1, 1))], [],
        [(500, 809, 3, 21), (531, 702, 3, 21), (480, 691, 2.5, 21)]),
    ('defoe-place', [1412262629, 270499385], 231, 842, 0, podium, (231, 842), [1412262629, 270499385], [
        ((302.6, 822.1), (180, 864), 5, (-1,)),
        ((299.7, 823.1), (301.7, 827), 3.5, ()),
        ((301.7, 827), (374, 802), 3.8, ()), ((374, 802), (376, 807), 4, ()), ((180, 864), (175, 866), 4, ()), ((175, 866), (137.5, 847.7), 4, ()),
        ((148.5, 754.6), (138, 759), 3.5, ()), ((138, 759), (117, 799), 3.5, (-1, 1)), ((117, 799), (116, 830), 3.5, ()),
        ((116, 830), (137.5, 847.7), 3.5, ()),
        ((148.5, 754.6), (243.7, 722.2), 4, (1,)), ((157.8, 731.5), (146, 731), 3.6, ()), ((146, 731), (148.5, 754.6), 3.6, ()),
        ((175.5, 658.3), (176.5, 661.7), 3.5, ()), ((176.5, 661.7), (172.5, 674.4), 3.5, ()),
        ((172.5, 674.4), (161.5, 715), 3.5, (-1, 1)), ((161.5, 715), (157.8, 731.5), 3.5, ())],
        [((320.1, 815.7), (302.6, 822.1), 4.6, 14.55), ((171.5, 644.7), (175.5, 658.3), 3.2, 13.4)],
        [(236, 865, 3, 21), (266, 878, 3, 21), (297, 858, 4, 21)]),
    ('beech-gardens', [1181461156, 1412262634], 249, 904, 0, podium, (249, 904), [1181461156, 1412262634], [
        ((138, 857), (394, 941), 5, (1,)), ((394, 941), (401.7, 916.1), 4, ()),
        ((401.7, 916.1), (420.1, 860.9), 4, (1,)), ((420.1, 860.9), (436.5, 836.7), 4, (-1, 1)),
        ((425, 922), (419, 926), 4, ()), ((419, 926), (399, 926), 4, ())],
        [((435.3, 914.9), (425, 922), 3.6, 16.9)],
        [(167, 912, 6, 21), (179, 927, 4, 21), (182, 901, 5, 21), (161, 937, 5, 21),
         (204, 901, 3, 21), (261, 903, 2.5, 21), (316, 921, 3, 21), (368, 938, 3, 21)]),
    ('guildhall-highwalk', 1412262603, 407, 799, 0, podium, (407, 799), [1412262603], [
        ((419.7, 787.6), (421, 792), 5, ()), ((421, 792), (376, 807), 4, ()),
        ((436.5, 836.7), (481.5, 821.4), 3.8, (1,)),
        ((419.7, 787.6), (436.5, 836.7), 4, ())], []),
    ('st-giles', 34038668, 350.5, 698, -27.9, church),
    ('frobisher-crescent', 177832589, 352, 864, 0, crescent),
    ('arts-centre', [34038687, -19324713, *range(1412517584, 1412517594), *range(1412517597, 1412517603),
                     *range(1412517604, 1412517620)], 346, 826, -19.1, arts),
    ('conservatory', [-19322385, 270499396, 1412517583, *range(1412262596, 1412262602), *range(1412262613, 1412262622)],
     408, 827, -18.7, conservatory),
    ('girls-school', [1412161705, 1412161704, 1412161706, 34038669], 304, 752, -18.8, school, 80.1, 22.7, 32, 5, 6.7, True),
    ('school-wing', [1467662622, 1181877806, 1412161709, 1467662621], 252, 744, 71.4, school, 56, 15, 21, 2, 7),
    ('guildhall-school', 108898602, 454, 790, 71.3, school, 55, 39, 25, 3, 6.8, False, 6),
    ('milton-court', 260991202, 568, 836, 71.1, school, 45.3, 33, 41, 7, 5),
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
    ('st-giles-terrace', None, 350, 700, 0, churchyard),
    ('lakeside-terrace', None, 339, 797, -18.8, lakeside),
]

if __name__ == '__main__':
    for name, _, east, north, angle, draw, *args in PLANS:
        for far in (False, True):
            model = Block(angle, far)
            draw(model, *args)
            model.save(ROOT / (name + ('-far' if far else '') + '.glb'))
