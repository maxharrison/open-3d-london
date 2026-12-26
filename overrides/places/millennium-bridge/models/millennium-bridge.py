"""London Millennium Footbridge. Sections are (across, northing less 180000, OD).
The centre line joins the two surveyed path ends in the OSTN15 map grid.
OSM ways 166319260 and 166319319 give the edges around the return ramp.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"alloy": (0xA7A6A2, .28, .58), "steel": (0xD1D3D3, .26, .44),
             "cable": (0x999DA0, .38, .46), "shadow": (0x515861, .27, .62),
             "concrete": (0x9F9687, 0, .86), "tide": (0x726E5E, 0, .94),
             "panel": (0xC4DFD9, 0, .16), "rail": (0x959FA6, .46, .33)}
SIDES = (-1, 1)
# The 1 m DSM includes the paved terrace at Peter's Hill. The bare-earth
# terrain omits it. The floor meets the terrace 5 cm below its 11.25 m level.
PROFILE = [(562, 10.04), (566, 10.24), (610, 12.44), (624, 12.87),
           (660, 13.4), (700, 13.86), (740, 14.12), (758, 14.12),
           (784, 13.4), (804, 12.6), (814, 12.3), (824, 11.9), (834, 11.4), (839, 11.2)]
# From the supplied ground point under the turn, pass beneath the east
# branch to the foot of the central ramp. Leave that landing open to Bankside.
ENTRY = [(514.4, 5.34, -1.55, 1.55), (519, 5.43, 2.98, 5.58),
         (527, 5.71, 2.64, 5.22), (535, 6.36, 2.23, 4.83), (540, 6.47, 2, 4.6)]
RETURN = [(519, 8.16, -2.45, 2.45), (540, 6.47, -1.5, 1.5)]
FORK = [(519, 8.16, 2.95, 5.86), (540, 9.13, 1.78, 4.42),
        (552, 9.62, 1, 3.42), (562, 10.04, .26, 2.76)]
MAIN = [(n, h, -2.32, 2.32) for n, h in PROFILE[1:]]
PIERS = (616.7, 758)


def height(n):
    return np.interp(n, *zip(*PROFILE))


def shell(m, name, rings):
    """Join successive convex cross sections, including both end caps."""
    rows = np.array(rings)
    a, b = rows[:-1], rows[1:]
    c, d = np.roll(a, -1, 1), np.roll(b, -1, 1)
    sides = [np.stack(v, 2).reshape(-1, 3, 3) for v in ((a, c, d), (a, d, b))]
    ends = [[r[0], r[i], r[i+1]] for r in (rows[0][::-1], rows[-1]) for i in range(1, len(r)-1)]
    tris = np.concatenate([*sides, ends])
    u, v, w = tris.transpose(1, 0, 2)
    m.add(name, tris if (u * np.cross(v, w)).sum() > 0 else tris[:, ::-1])


def band(m, name, line, width, lo, hi):
    shell(m, name, [[(x+dx, n, h+dh) for dx, dh in
                     ((-width/2, lo), (width/2, lo), (width/2, hi), (-width/2, hi))]
                    for x, n, h in line])


def tube(m, name, line, radius, sides=6):
    angles = np.arange(sides)*2*np.pi/sides
    shell(m, name, [[(x+radius*np.cos(a), n, h+radius*np.sin(a)) for a in angles]
                    for x, n, h in line])


def rail(m, line, side, far, inner=False):
    if far:
        # The bottom approach crosses diagonally below the turn. Keep its
        # walls half a metre thick perpendicular to the path.
        if line[0][1] == 514.4:
            line = [(x+side*.12, n, h) for x, n, h in line]
            band(m, "panel", line, .74, -.14, 1.17)
        else:
            band(m, "panel" if inner else "rail", line, .5, -.14, 1.17)
        return

    def offset(d, z):
        return [(x+side*d, n, h+z) for x, n, h in line]

    if inner:
        band(m, "panel", line, .1, -.15, 1.1)
        tube(m, "rail", offset(-.06, 1.12), .075)
        band(m, "steel", line, .16, -.24, .08)
    else:
        # A polished handrail returns inwards over bowed ribs. Four runs
        # stand in for the much finer horizontal wires visible in photo 08.
        tube(m, "rail", offset(-.24, 1.12), .09, 8)
        band(m, "shadow", offset(-.12, 0), .26, -.14, .16)
        band(m, "steel", offset(-.13, 0), .29, .14, .19)
        tube(m, "cable", offset(-.32, -.32), .195, 8)
        for d, z in [(.22, .32), (.18, .55), (.1, .76), (-.04, .97)]:
            tube(m, "rail", offset(d, z), .06, 4)
    for a, b in zip(line, line[1:]):
        length = np.linalg.norm(np.subtract(a, b))
        last = b[1] == PROFILE[-1][0]
        for x, n, h in np.linspace(a, b, max(1, round(length/2)) + last, endpoint=last):
            if inner:
                m.beam("rail", (x, n, h), (x, n, h+1.1), .15, .12, (0, 1, 0))
            else:
                # The shoe wraps below the edge tube and bolts to the deck.
                rib = [(-.31, -.41, .09, -.08), (.05, -.23, .085, -.055),
                       (.24, .28, .064, 0), (.19, .61, .06, .018), (.03, .92, .055, .04),
                       (-.24, 1.12, .05, .05)]
                shell(m, "steel", [[(x+side*(d+i*w), n+j*.065, h+z+i*k)
                                    for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                                   for d, z, w, k in rib])


def deck(m, far):
    # Stitch the strips and the three landings before adding any vertical
    # faces. Even at the two forks there are no internal walls or step edges.
    rim = {}
    floor = []

    def panel(points):
        for a, b in zip(points, points[1:] + points[:1]):
            if (b, a) in rim:
                del rim[b, a]
            else:
                rim[a, b] = None
        polygon = s.Polygon(points)
        for tri in s.get_parts(s.constrained_delaunay_triangles(polygon)):
            floor.append(list(s.geometry.polygon.orient(tri).exterior.coords)[:3])

    def strip(rows, middle=False):
        left = [(a, n, h) for n, h, a, b in rows]
        right = [(b, n, h) for n, h, a, b in rows]
        for a, b, c, d in zip(left, right, right[1:], left[1:]):
            panel([a, b, c, d])
        for side, line in zip(SIDES, (left, right)):
            rail(m, line, side, far, middle or side*line[0][0] < 0)

    strip(ENTRY, True)
    strip(RETURN, True)
    panel([(x, 540, 6.47) for x in (-1.5, 1.5, 2, 4.6)] +
          [(4.6, 542.7, 6.28), (-1.5, 542.7, 6.28)])
    for side, x in zip(SIDES, (-1.5, 4.6)):
        rail(m, [(x, 540, 6.47), (x, 542.7, 6.28)], side, far, True)
    panel([(x, n, 8.16) for x, n in [(-6, 512.55), (6, 512.55), (5.86, 519),
                                      (2.95, 519), (2.45, 519), (-2.45, 519), (-2.95, 519), (-5.86, 519)]])
    t = .25 if far else .055
    m.hexa("panel", [(x, 512.55+v, h) for h in (8.04, 9.33)
                     for x, v in [(-6, -t), (6, -t), (6, t), (-6, t)]])
    if not far:
        m.beam("rail", (-6, 512.55, 9.3), (6, 512.55, 9.3), .115, .135, (0, 1, 0))
        for a, b, n, h in [(-2.95, -2.45, 519, 8.16), (2.45, 2.95, 519, 8.16),
                           (-.26, .26, 562, 10.04), (1.5, 2, 540, 6.47)]:
            m.beam("panel", (a, n, h+.55), (b, n, h+.55), 1.1, .1, (0, 1, 0))
            m.beam("rail", (a, n, h+1.12), (b, n, h+1.12), .12, .12, (0, 1, 0))
        for x in np.linspace(-6, 6, 7):
            m.beam("rail", (x, 512.55, 8.16), (x, 512.55, 9.3), .1, .15, (0, 1, 0))
    for q in SIDES:
        strip([(n, h, *sorted((q*a, q*b))) for n, h, a, b in FORK])
        rail(m, [(6*q, 512.55, 8.16), (5.86*q, 519, 8.16)], q, far)
        rail(m, [(2.76*q, 562, 10.04), (2.32*q, 566, 10.24)], q, far)
    panel([(x, 562, 10.04) for x in (-2.76, -.26, .26, 2.76)] +
          [(2.32, 566, 10.24), (-2.32, 566, 10.24)])
    strip(MAIN)
    down = np.array([0, 0, .5 if far else .24])
    m.add("alloy", floor)
    m.add("alloy", np.array(floor)[:, ::-1] - down)
    for a, b in rim:
        m.add("alloy", [[a, a-down, b-down], [a, b-down, b]])


def cable(n):
    # The eight ropes fan in and out in plan as well as sagging in elevation.
    stations = [(512.55, 7.6, 9.05), (551, 5.55, 9.86), (616.7, 6.85, 15.48),
                (758, 6.85, 15.5), (812, 2.38, 10.95)]
    for (a, x, h), (b, y, k), sag, bow in zip(stations, stations[1:], (.28, .95, 3.03, .22), (0, .53, 1.45, .28)):
        if n <= b:
            t = (n-a)/(b-a)
            f = 4*t*(1-t)
            return x+(y-x)*t-bow*f, h+(k-h)*t-sag*f


def pier(m, n, far):
    # Rounded upstream and downstream noses, tapering to the steel springing.
    count = 8 if far else 20
    angles = (np.arange(count)+.5)*2*np.pi/count

    def drum(name, levels):
        shell(m, name, [[(w*np.cos(a), n+d*np.sin(a), h) for a in angles]
                        for h, w, d in levels])

    drum("tide", [(-6.5, 4.18, 2), (.85, 3.95, 1.94)])
    drum("concrete", [(.85, 3.95, 1.94), (6.72, 2.54, 1.44)])
    if not far:
        for h in (1.18, 3.15, 6.55):
            w, d = 4.15-.24*h, 2.02-.085*h
            drum("concrete", [(h, w+.05, d+.055), (h+.115, w+.04, d+.04)])
        drum("rail", [(6.62, 2.58, 1.5), (6.88, 2.56, 1.48)])
    for q in SIDES:
        shell(m, "steel", [[(q*(x+w*np.cos(a)), n+d*np.sin(a), h) for a in angles]
                           for x, h, w, d in [(.68, 6.68, 1.8, 1.38), (6.84, 15.42, .68, .82)]])
        if not far:
            for sign in SIDES:
                m.beam("rail", (q*6.78, n, 15.34), (q*2.15, n+sign*7.85, height(n+sign*7.85)-.62),
                       .155, .16, (0, 0, 1))
            band(m, "steel", [(q*6.85, n+y, 15.43-abs(y)*.07) for y in (-2.2, 0, 2.2)], 1.88, -.26, -.06)
    m.hexa("shadow", [(x, n+y, h) for h in (height(n)-1.4, height(n)-.48)
                      for x, y in [(-5, -.5), (5, -.5), (5, .5), (-5, .5)]])


def underside(m, bays):
    for q in SIDES:
        band(m, "shadow", [(q*1.65, n, h) for n, h in PROFILE], .19, -.46, -.21)
        band(m, "rail", [(q*.63, n, h) for n, h in PROFILE], .14, -.33, -.23)
    for n in bays:
        h = height(n)
        m.beam("steel", (-2.1, n, h-.65), (2.1, n, h-.65), .47, .46, (0, 1, 0))
        for q in SIDES:
            m.beam("shadow", (q*1.14, n, h-.54), (q*1.14, n, h-.21), .6, .68, (0, 1, 0))
    for a, b in zip(bays, bays[1:]):
        for q in SIDES:
            m.beam("rail", (q*1.62, a, height(a)-.36), (0, b, height(b)-.36), .15, .17, (0, 0, 1))
    # Short tie bars at alternate bearings below the central strip.
    for n in bays[::2]:
        h = height(n)
        for q in SIDES:
            m.beam("rail", (.46*q, n, h-.44), (1.7*q, n, h-.44), .14, .86, (0, 1, 0))
            for sign in SIDES:
                tube(m, "steel", [(1.14*q, n+sign*v, h-.42) for v in (.25, .59)], .135)
    # Flush transverse joints between the deck panels.
    for n in np.arange(566.75, 839, .98):
        quad = [(x, y, height(y)+.005) for x, y in [(-2.08, n), (2.08, n), (2.08, n+.022), (-2.08, n+.022)]]
        m.add("rail", [[quad[0], quad[1], quad[2]], [quad[2], quad[3], quad[0]]])


def suspension(m, far):
    for n in PIERS:
        pier(m, n, far)
    # The abutment sits between the two Peter's Hill stairs, clear of Paul's Walk.
    m.hexa("concrete", [(x, n, 3 if base else height(n)-.15) for base in (True, False)
                        for x, n in [(-2.18, 812), (2.18, 812), (2.18, 839), (-2.18, 839)]])
    for x, n, w, d, h in [(0, 521, 1.75, 1.9, 7.57), (-3.75, 526, .85, 1.2, 8.28)]:
        m.hexa("concrete", [(x+u, n+v, z) for z in (3, h)
                            for u, v in [(-w, -d), (w, -d), (w, d), (-w, d)]])
    for q in SIDES:
        m.beam("concrete", (q*2, 812, 7.69), (q*3.26, 812, 7.69), 6.58, 1.8, (0, 1, 0))
        if far:
            m.beam("shadow", (q*3.97, 513.8, 5.1), (q*5.8, 513.8, 7.91), .53, 1.6, (0, 1, 0))
        else:
            for n in np.linspace(513.06, 514.92, 7):
                m.beam("rail", (q*3.97, n, 5.1), (q*5.8, n, 7.91), .136, .14, (0, 1, 0))
            band(m, "shadow", [(q*4.09, n, 5.33) for n in (512.9, 515.1)], .67, -.26, .11)
            for n in (515.3, 522.5, 530.2, 537.9):
                w = np.interp(n, [515, 519, 540], [5.95, 5.86, 4.42])
                h = np.interp(n, [515, 519, 540], [8.16, 8.16, 9.13])
                m.beam("steel", (q*(w-1.92), n, h-.33), (q*(w-.2), n, h-.33), .23, .21, (0, 1, 0))
    # Cross beams follow the 18 bays between the two pier heads.
    bays = np.sort(np.r_[np.linspace(513, 559, 7), np.linspace(616.7, 758, 19),
                        616.7-np.arange(1, 8)*7.85, 758+np.arange(1, 7)*7.85])
    if not far:
        underside(m, bays[bays > 562])
    for q in SIDES:
        line = []
        for a, b, count in [(512.55, 551, 2), (551, 616.7, 5), (616.7, 758, 10), (758, 812, 4)]:
            for n in np.linspace(a, b, count if far else 2*count, endpoint=False):
                x, h = cable(n)
                line.append((q*x, n, h))
        line.append((q*2.38, 812, 10.95))
        if far:
            band(m, "cable", line, 1.55, -.25, .25)
        else:
            for d in (-.69, -.23, .23, .69):
                tube(m, "cable", [(x+d, n, h) for x, n, h in line], .119)
                for x, n, h in (line[0], line[-1]):
                    tube(m, "rail", [(x+d, n+v, h) for v in (-.25, .36)], .17, 8)
        for n in bays:
            if n in PIERS:
                continue
            x, h = cable(n)
            root = np.interp(n, [513, 519, 540, 552, 562, 566], [5.65, 5.5, 4, 3.1, 2.5, 2])
            level = np.interp(n, [513, 519, 540, 552, 562], [8.16, 8.16, 9.13, 9.62, 10.04]) if n < 562 else height(n)
            bottom = level-(.37 if n < 562 else .65)
            if far:
                shell(m, "steel", [[(q*u, n+v, z+k) for v, k in [(-.3, -.25), (.3, -.25), (0, .25)]]
                                   for u, z in [(root, bottom), (x, h-.16)]])
            else:
                # The web narrows to a turned-up saddle under the four ropes.
                shell(m, "steel", [[(q*u, n+j*w, z+i*d) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
                                   for u, z, w, d in [(root, bottom, .23, .24), (x-.83, h-.2, .17, .1),
                                                      (x+.82, h-.17, .17, .085), (x+.91, h-.06, .13, .065)]])
                for d in (-.69, -.23, .23, .69):
                    tube(m, "steel", [(q*(x+d), n+v, h) for v in (-.18, .18)], .152)


for far in (False, True):
    # A solid wall and band stand in for sunlit ribs and the spaces between ropes.
    materials = MATERIALS.copy()
    if far:
        materials.update(rail=(0xA6AEB5, .35, .46), cable=(0x747B84, .36, .5))
    m = Model(materials)
    deck(m, far)
    suspension(m, far)
    for name, parts in m.tris.items():
        if parts:
            x, n, h = np.concatenate(parts).T
            m.tris[name] = [np.stack([x-2.2+.01447*(n-514.4), h, 676-n], 0).T]
    path = Path(__file__)
    m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))
