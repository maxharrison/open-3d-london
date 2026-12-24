"""The two shore spans. Stations run from the bascule joint towards each bank.
Edge points are from the generator's way/378541210 survey, in the bridge axes."""

import numpy as np
import shapely as s

from bridge import (SIDES, arch, block, drum, edge, finial, flat, front, hip, lights,
                    panes, parapet, solid, wall)


def girder(m, material, sections):
    """Sweep a closed rectangular section through (left, right, station, bottom, top)."""
    rows = [[(a, lo, -y), (b, lo, -y), (b, hi, -y), (a, hi, -y)] for a, b, y, lo, hi in sections]
    for i, (u, v) in enumerate(zip(rows, rows[1:])):
        skip = ([0] if i else []) + ([1] if i < len(rows)-2 else [])
        m.hexa(material, u+v, skip)


def chain(m, sign, start, end, pin):
    # LiDAR gives 46 m at the tower, 15 m at the pin and 25 m at the gate.
    for chord in SIDES:
        sections = []
        for a, high, samples in ((47, 46.25, np.linspace(0, 1, 6)), (134.9, 24.8, (2/3, 1/3, 0))):
            for t in samples:
                b = 105.5
                y = a + t*(b-a)
                x = start + (end-start)*(y-47)/87.9
                centre = pin + (high-pin)*(1-t)**2
                depth = .38 + (6.8 if a == 47 else 3.9)*t*(1-t)
                h = centre + chord*depth
                sections.append((x-.33, x+.33, sign*y, h-.33, h+.33))
        girder(m, "blue", sections)


def gate(m, sign, centre, y, half, level, far):
    f = front(m, centre, sign*y, 1, 0)
    opening = arch(half, level+4.45, 4.82, 6 if far else 24)
    body = s.box(-half-2.55, level-1, half+2.55, level+13.65).difference(opening)
    solid(f, "stone:granite", body, -4.25, 4.25)
    hip(m, centre, sign*y, [(9.88, 3.67, level+13.55), (7.62, .33, level+20.71)])
    if far:
        for q in SIDES:
            x = q*(half+1.29)
            f.box("stone", x-1.27, x+1.27, level+13.53, level+15.38, -4.32, 4.32)
            face = front(m, centre, sign*y, q, 0)
            side = front(m, centre, sign*y, 0, -q)
            for k in SIDES:
                panes(face, k*5.14, .83, level+10.03, level+11.76, 1, 4.25)
                panes(side, k*2.66, .94, level+6.65, level+9.12, 1, half+2.55)
    else:
        gate_details(m, centre, sign*y, half, level, opening)
    # The river wall carries the gate and the bearings of the side span.
    f.box("stone:granite", -half-2.58, half+2.58, -6, level-.45, -4.34, 4.34)


def span(m, sign, sections, pin, approach, far, stairs=None):
    # The steel deck ends at the river face of each abutment. Behind it
    # masonry follows the parapets, including the curved returns at the road.
    # The west parapet is open between the two stations in stairs.
    depth = 1.52 if far else .61
    girder(m, "navy", [(a, b, sign*y, h-depth, h-.27) for a, b, y, h in sections[:3]])
    if not far:
        floor_beams(m, sign, sections[:3])
    rails = sections[1:-1 if sign > 0 else -2]
    banks = []
    for k, q in enumerate(SIDES):
        if far:
            blocks = []
            for section in rails[:2]:
                x, y, h = section[k], *section[2:]
                blocks.append((min(x, x+q*.53), max(x, x+q*.53), sign*y, h-1.55, h+1.42))
            girder(m, "navy", blocks)
            # A single pale band stands in for the pierced castings on each face.
            a, b = [(row[k], sign*row[2], row[3]) for row in rails[:2]]
            if sign == q:
                a, b = b, a
            for u, v, d in ((a, b, .54), (b, a, .01)):
                face = front(m, *u[:2], v[0]-u[0], v[1]-u[1])
                flat(face, "pale", s.Polygon([(0, u[2]+.31), (face.length, v[2]+.31),
                                               (face.length, v[2]+1.03), (0, u[2]+1.03)]), d)
            chain(m, sign, q*9.72, sections[2][k]+q*.34, pin)
        else:
            suspension(m, sign, q, k, rails, pin)
        bank = [(row[k], sign*row[2], row[3]) for row in rails[1:]]
        width = .53 if far else .49
        parts = [bank]
        if stairs and q < 0:
            x, y, h = zip(*bank)
            a, b = [(np.interp(t, np.abs(y), x), sign*t, np.interp(t, np.abs(y), h)) for t in stairs]
            parts = [[p for p in bank if abs(p[1]) < stairs[0]] + [a],
                     [b] + [p for p in bank if abs(p[1]) > stairs[1]]]
        for part in parts:
            girder(m, "stone:granite", [(min(x, x+q*width), max(x, x+q*width), y, 0,
                                         h+(1.42 if far else 1.23)) for x, y, h in part])
            if not far:
                girder(m, "stone", [(min(x, x+q*.56), max(x, x+q*.56), y, h+1.22, h+1.43)
                                    for x, y, h in part])
        path = s.LineString([(x, sign*y) for x, y in approach[k]])
        outer = path.offset_curve(-q*sign*.29, join_style="mitre")
        wall(m, "stone:granite", list(outer.coords), .55, 0, sections[-1][3]+1.44)
        banks.append([(x, y) for x, y, _ in bank[:-1]] + list(path.coords))
    block(m, "stone:granite", banks[0]+banks[1][::-1], 0, sections[-1][3]-.27)


def floor_beams(m, sign, sections):
    # The transverse floor beams pass under four longer stringers. Set the
    # bottom flange a little above the bottom of the solid collision deck.
    for x in (-6.45, -3.13, 3.13, 6.45):
        girder(m, "navy", [(x-.16, x+.16, sign*y, h-1.13, h-.56) for _, _, y, h in sections])
    for start, end in zip(sections, sections[1:]):
        for t in np.linspace(0, 1, max(1, round((end[2]-start[2])/4.6)), endpoint=False):
            a, b, y, h = np.array(start)*(1-t) + np.array(end)*t
            f = front(m, 0, sign*y, 1, 0)
            f.box("navy", a, b, h-1.39, h-.58, -.12, .12)
            f.box("blue", a, b, h-1.51, h-1.38, -.23, .23)


def suspension(m, sign, q, k, rails, pin):
    # The girders run along the surveyed edge. The chains are slightly
    # farther out, on a shallow arc in plan to clear the pin plates.
    a, b = [(row[k], sign*row[2], row[3]) for row in rails[:2]]
    f, length = edge(m, a, b)
    parapet(m, a, b, False, (9.8, 22.7, 74.2))
    # Red inset panels distinguish the posts from the pierced castings.
    for u in np.linspace(0, length, round(length/2.14)+1)[1:-1]:
        h = a[2]+(b[2]-a[2])*u/length
        panel = s.Polygon([(u-.061, h+.38), (u+.061, h+.38), (u+.061, h+.84),
                           (u, h+.96), (u-.061, h+.84)])
        flat(f, "red", panel, .376)
    for name, d, w, lo, hi in (("navy", -.2, .5, -1.46, -.38), ("blue", -.3, .62, -1.57, -1.43),
                               ("navy", -.3, .61, -.88, -.74), ("blue", .29, .52, -.66, -.52)):
        girder(m, name, [(x+min(q*d, q*w), x+max(q*d, q*w), y, h+lo, h+hi) for x, y, h in (a, b)])
    for u in np.linspace(.4, length-.4, 18):
        h = a[2]+(b[2]-a[2])*u/length
        f.box("blue", u-.105, u+.105, h-1.42, h-.86, .44, .6, (4,))
        flat(f, "stone", s.Polygon([(u-.14, h-1.11), (u, h-1.25), (u+.14, h-1.11), (u, h-.97)]), .625)

    start, end = q*9.72, rails[1][k]+q*.34

    def across(y):
        return start + (end-start)*(y-47)/87.9 + q*.31*np.sin(np.pi*(y-47)/87.9)

    # The two chords meet at the round pin. The depth of the truss grows
    # towards the middle of each half, as in the river elevation.
    for anchor, high, bow, count in ((47, 46.25, 6.8, 9), (134.9, 24.8, 3.9, 6)):
        ys = np.linspace(anchor, 105.5, 2*count+1)
        t = (ys-anchor)/(105.5-anchor)
        centre = pin+(high-pin)*(1-t)**2
        depth = .38+bow*t*(1-t)
        low, top = centre-depth, centre+depth
        for chord in (low, top):
            for width, base, cap in ((.21, -.25, .25), (.36, -.34, -.21), (.36, .21, .34)):
                girder(m, "blue", [(across(y)-width, across(y)+width, sign*y, h+base, h+cap)
                                    for y, h in zip(ys, chord)])
        for i in range(0, 2*count, 2):
            y, z = ys[i], ys[i+2]
            x, u = across(y), across(z)
            for side in SIDES:
                p, r = (low, top) if side > 0 else (top, low)
                m.beam("white", (x+side*.085, p[i], -sign*y), (u+side*.085, r[i+2], -sign*z),
                       .245, .18, (1, 0, 0))
            if not i:
                continue
            # White verticals terminate in forked shoes on the lower flange.
            h = low[i]
            f = front(m, x, sign*y, 0, -q)
            f.box("white", -.105, .105, h, top[i], -.19, .19)
            road = np.interp(y, [rails[0][2], rails[1][2]], [rails[0][3], rails[1][3]])
            if h-road < 2:
                continue
            f.box("blue", -.26, .26, road-.47, road+.16, -.3, .24)
            f.box("white", -.092, .092, road+.05, h-.39, -.09, .09)
            f.box("white", -.15, .15, road+.09, road+.64, -.15, .15)
            if h-road > 5:
                f.box("white", -.14, .14, (road+h)/2-.23, (road+h)/2+.23, -.14, .14)
            solid(f, "white", s.Polygon([(-.49, h-.25), (.49, h-.25), (.17, h-.81), (-.17, h-.81)]), -.24, .24)
            for turn in SIDES:
                flat(front(m, x, sign*y, 0, turn), "navy", s.Point(0, h-.52).buffer(.12, quad_segs=2), .255)

    f = front(m, across(105.5), sign*105.5, 0, -q)
    h = np.interp(105.5, [rails[0][2], rails[1][2]], [rails[0][3], rails[1][3]])
    f.box("navy", -1.12, 1.12, h-.51, pin-.9, -.36, .46)
    f.box("white", -.77, .77, h+.27, h+1.12, .43, .53)
    for turn in SIDES:
        f = front(m, across(105.5), sign*105.5, 0, turn)
        for name, r, back, face in (("blue", 1.23, 0, .44), ("white", .99, .43, .53), ("red", .65, .52, .61)):
            f.relief(name, s.Point(0, pin).buffer(r, quad_segs=6), back, face)
        for a in np.arange(12)*np.pi/6:
            flat(f, "navy", s.Point(.81*np.sin(a), pin+.81*np.cos(a)).buffer(.055, quad_segs=1), .548)


def gate_details(m, centre, y, half, level, opening):
    """The end portals. The main arch, the two chain sockets and the dormers
    come from photos 08, 21, 22 and 37. Heights are tied to the roof survey."""
    f = front(m, centre, y, 1, 0)
    peak = level+20.71
    f.box("slate", -7.72, 7.72, peak-.09, peak+.28, -.43, .43)
    for q in SIDES:
        finial(f, q*7.61, 0, peak-.28, .26, 2.42, "lead")
        face = front(m, centre, y, q, 0)
        face.box("lead", -7.68, 7.68, peak+.2, peak+.37, .32, .49)
        for x in np.linspace(-7.2, 7.2, 19):
            face.bump("lead", x, peak+.03, .13, .42, .09)
        # A deep stepped archivolt on each face and ribs across the vault.
        for offset, d in ((.19, .15), (.49, .29), (.78, .42), (1.04, .53)):
            ring = opening.buffer(offset, join_style="mitre").difference(opening.buffer(offset-.18, join_style="mitre"))
            face.relief("stone", ring.intersection(s.box(-12, level+3.18, 12, level+11)), 4.24, 4.25+d)
        for k in SIDES:
            x = k*(half+.6)
            face.box("stone", x-.59, x+.59, level+3.03, level+3.42, 4.19, 4.88, (4,))
            face.box("stone", x-.51, x+.51, level+3.42, level+3.69, 4.19, 4.67, (4,))
            lights(face, k*5.14, .83, level+10.03, level+11.76, 1, 4.25, False)
            for u in (k*1.78, k*7.38):
                face.sweep("stone", [(4.2, level+11.35), (4.46, level+11.62), (4.6, level+12.26),
                                     (4.19, level+12.32)], u-.23, u+.23)
                face.bump("stone", u, level+11.85, .21, 4.57, .16, 6)
            # The hood over the chain bearing is a small pointed arch.
            socket = s.Polygon([(x-.71, level+11.46), (x+.71, level+11.46),
                                (x+.71, level+13.21), (x, level+14.05), (x-.71, level+13.21)])
            flat(face, "lead", socket, 4.36)
            face.surround("stone", socket, .24, 4.22, 4.68)
            for off in (-.85, .85):
                face.sweep("stone", [(4.2, level+9.95), (4.55, level+10.5), (4.55, level+11.4),
                                     (4.83, level+11.49), (4.83, level+11.7), (4.2, level+11.7)], x+off-.16, x+off+.16)
            # Two little slate dormers flanking the central shield.
            x = k*4.73
            face.box("slate", x-.76, x+.76, level+13.8, level+16.68, 1.47, 3.71)
            lights(face, x, 1.18, level+14.28, level+16.36, 2, 3.71)
            face.sweep("lead", [(3.95, level+16.54), (3.95, level+16.73), (2.11, level+17.33),
                                (2.1, level+16.55)], x-.89, x+.89)
        face.sweep("stone", [(4.2, level+12.14), (4.53, level+12.31), (4.56, level+12.54), (4.37, level+12.7),
                    (4.37, level+13.71), (4.2, level+13.71)], -8.7, 8.7)
        for x in (-5.61, 5.61):
            face.row("stone", x-3.21, x+3.21, 1.37, .77, level+13.67, level+14.39, 3.71, 4.47)
            face.row("stone:granite", x-3.21, x+3.21, 1.37, .88, level+14.36, level+14.55, 3.65, 4.53)
        gable = s.Polygon([(-2.1, level+12.37), (2.1, level+12.37), (2.1, level+16.73),
                           (0, level+19.68), (-2.1, level+16.73)])
        solid(face, "stone", gable, .6, 4.63)
        flat(face, "stone:granite", gable.buffer(-.29, join_style="mitre"), 4.65)
        for k in SIDES:
            x = k*2.01
            face.box("stone", x-.21, x+.21, level+12.6, level+17.54, 4.3, 4.92)
            face.beam("stone", (x, level+16.74), (0, level+19.74), .22, .61, 4.71)
            finial(face, x, 4.52, level+17.45, .26, 1.08)
            for h in (12.69, 13.74, 16.55, 17.31):
                face.box("stone", x-.31, x+.31, level+h, level+h+.18, 4.35, 5.01, (4,))
        shield = s.Polygon([(-1.18, level+16.82), (1.18, level+16.82), (1.02, level+15.15),
                            (0, level+14.22), (-1.02, level+15.15)])
        face.relief("stone", shield, 4.64, 4.94)
        flat(face, "stone:granite", shield.buffer(-.15, join_style="mitre"), 4.96)
        for x in np.linspace(-1.26, 1.26, 5):
            face.bump("stone", x, level+17.58-.37*abs(x), .24, 4.66, .24, 6)
        for x in np.linspace(-1.26, 1.26, 5):
            flat(face, "stone", s.Polygon([(x-.26, level+13.02), (x, level+12.78),
                                           (x+.26, level+13.02), (x, level+13.26)]), 4.67)
        face.box("stone", -1.95, 1.95, level+13.58, level+13.88, 4.52, 4.94)
        for h, thickness, d in ((-.81, .35, 4.58), (-2.24, .23, 4.48), (-5.2, .17, 4.43)):
            face.box("stone", -half-2.62, half+2.62, level+h, level+h+thickness, 4.22, d)
        gate_tower(m, centre+q*(half+1.33), y, level, q)

    rib = opening.difference(opening.buffer(-.18, join_style="mitre")).intersection(s.box(-11, level+3, 11, level+10))
    for d in np.linspace(-3.91, 3.91, 5):
        solid(f, "stone", rib, d-.14, d+.14)


def gate_tower(m, x, y, level, side):
    f = front(m, x, y, 0, -side)
    f.box("stone:granite", -4.3, 4.3, level+13.6, level+15.03, -1.24, 1.43)
    for bottom, depth in ((-.74, 1.72), (3.24, 1.56), (11.54, 1.71), (12.07, 1.58), (14.91, 1.67)):
        f.box("stone", -4.33, 4.33, level+bottom, level+bottom+.25, 1.13, depth)
    for k in SIDES:
        if y > 0:  # On the south gate the stair towers take these bays.
            lights(f, k*1.79, .94, level+6.65, level+9.12, 1, 1.22, False)
        f.box("stone", k*3.22-.22, k*3.22+.22, level+3.15, level+11.63, 1.2, 1.43)
    f.row("stone:granite", -3.31, 3.31, 1.21, .76, level+15, level+15.74, .72, 1.58)
    f.row("stone", -3.31, 3.31, 1.21, .86, level+15.72, level+15.93, .65, 1.65)
    # Round bartizans at the two outer corners with cross slits and caps.
    for k in SIDES:
        cx, cy = x+side*.85, y+k*3.37
        drum(m, "stone:granite", cx, cy, [(.69, level+2.67), (1.15, level+4.88), (1.15, level+11.42),
                                        (1.31, level+11.89), (1.31, level+14.98)], 10)
        for h, r in ((5.04, 1.2), (11.35, 1.31), (11.86, 1.42), (14.86, 1.46)):
            drum(m, "stone", cx, cy, [(r-.09, level+h), (r, level+h+.12), (r, level+h+.33)], 10)
        for a in np.arange(5)*2*np.pi/5:
            face = front(m, cx, cy, np.sin(a), -np.cos(a))
            face.box("stone:granite", -.43, .43, level+15.06, level+15.74, .67, 1.29)
            face.box("stone", -.49, .49, level+15.73, level+15.95, .62, 1.39)
            if side*np.cos(a) > 0 or k*np.sin(a) > .5:
                flat(face, "lead", s.box(-.055, level+12.8, .055, level+14.2), 1.26)
                flat(face, "lead", s.box(-.29, level+13.6, .29, level+13.71), 1.27)
                lights(face, 0, .49, level+7.47, level+9.64, 1, 1.09, False)
