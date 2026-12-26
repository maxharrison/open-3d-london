"""Waterloo Bridge. x runs downstream, z towards the South Bank, y is ODN.
Stations from the four OSM pier outlines, aligned to the generated deck.
In photo 20 a 77 m bay measures 922 pixels, with 36 to 97 pixels of girder.
"""

from pathlib import Path

import numpy as np
from kit import Model

# The facing slabs have upright joints only, so they do without the scan of coursed stone.
MATERIALS = {"facing": (0xCCC9C1, 0, .85), "stone": (0xBAB6AD, 0, .85), "concrete": (0x8B8881, 0, .9),
             "stone:base": (0x625F56, 0, .87), "rail": (0xEBEDE9, .1, .55),
             "trim": (0xAEAAA1, 0, .81), "iron": (0x474849, .28, .55), "shade": (0x66645F, 0, .95)}
SUPPORTS = (1, 77.3, 154.7, 231.7, 308.45, 384)
# Stations, offsets from the centre line and road heights at the two rims.
NORTH = {
    -1: [(-3.81, 12.42), (-2.97, 12.43), (-2.08, 12.64), (-2, 12.7), (-.15, 15), (-.11, 15.05),
         (.42, 15.21), (.91, 15.1), (2.24, 14.31), (3.05, 13.24), (3.82, 12.71), (4.86, 12.49)],
    1: [(-3.56, 12.41), (-2.19, 12.42), (-1.07, 12.7), (-.7, 12.98), (.45, 14.46),
        (1.1, 14.75), (1.53, 14.70), (2.59, 14.34), (2.86, 14.15), (3.72, 13.08), (4.5, 12.64), (5.35, 12.49)],
}
SOUTH = {
    -1: [(382.82, 12.47), (409.38, 12.79), (409.75, 12.72), (410.07, 12.52), (410.5, 11.9), (411.2, 11.34), (411.55, 11.25), (412.55, 11.07)],
    1: [(382.63, 12.47), (409.9, 12.8), (410.47, 12.63), (411.1, 12.17), (411.78, 12.01), (413.27, 11.92)],
}
# The parapet is open between these stations, where the north-east stairs arrive. The opening is
# .2 m longer at both ends than the break in the deck edge, so that a person fits through.
# The north-west stairs run through Brettenham House, which is solid. For those, use -1: (-2, -.15).
STAIRS = {1: (-.7, .45)}
LEVELS = [(-4, 14.59), (40, 14.7), (90, 14.83), (150, 14.92), (210, 14.94),
          (260, 14.91), (310, 14.83), (340, 14.73), (365, 14.57), (383, 14.34), (413.27, 13.75)]


def road(z):
    return np.interp(z, *zip(*LEVELS))


def shell(m, name, rows, reverse=False):
    """Join successive convex sections and close both ends."""
    rows = np.array(rows)
    if reverse:
        rows = rows[:, ::-1]
    a, b = rows[:-1], rows[1:]
    c, d = np.roll(a, -1, 1), np.roll(b, -1, 1)
    m.add(name, np.stack([a, c, d], 2))
    m.add(name, np.stack([a, d, b], 2))
    for r in (rows[0, ::-1], rows[-1]):
        m.add(name, [[r[0], r[i], r[i+1]] for i in range(1, len(r)-1)])


def strip(m, name, sections, side=1):
    shell(m, name, [[(side*x, h, z) for x, h in ((a, lo), (b, lo), (b, hi), (a, hi))]
                    for z, a, b, lo, hi in sections], side < 0)


def pier(m, z, far):
    # The long stone cutwaters taper in both directions to a narrow nose.
    def ring(h, neck, tip, w, r=2.12):
        return [(q*x, h, z+q*s) for q in (1, -1)
                for x, s in ((neck, r), (tip, w), (tip, -w), (neck, -r))]

    shell(m, "stone:base", [ring(-6.1, 13, 17, .32), ring(4.19, 13, 17, .32)])
    shell(m, "stone", [ring(4.15, 12.99, 16.98, .32), ring(7.58, 12.52, 12.98, .84)])
    if far:
        return
    shell(m, "trim", [ring(4.05, 13.05, 17.08, .38, 2.19),
                            ring(4.34, 13.05, 17.08, .38, 2.19), ring(4.5, 12.94, 16.65, .36)])
    # Dark sloping granite on the nose, pale shoulders either side.
    for side in (-1, 1):
        shell(m, "stone:base", [[(side*x, h, z+s) for x, s in
                                 ((a, w), (b, w), (b, -w), (a, -w))]
                                for h, a, b, w in ((4.3, 15.2, 17.03, .49),
                                                   (7.74, 12.34, 13.04, .86))], side < 0)
        for x in (-.31, .31):
            strip(m, "iron", [(z+side*d, x-.06, x+.06, 2.8, 7.95) for d in (2.11, 2.29)[::side]])
        for h in np.arange(3.12, 8, .36):
            strip(m, "iron", [(z+side*d, -.31, .31, h, h+.1) for d in (2.17, 2.28)[::side]])
    for h in (7.94, 8.45):
        strip(m, "iron", [(z+d, -4.55, 4.55, h, h+.1) for d in (-.06, .06)])
    for x in (-3, -1, 1, 3):
        strip(m, "iron", [(z+d, x-.06, x+.06, 7.57, 8.52) for d in (-.08, .08)])


def parapet(m, side, far):
    rim = NORTH[side] + [(z, 12.48) for z, _ in LEVELS[1:-2]] + SOUTH[side]
    # The local test build sits higher than the supplied survey on the south approach.
    def level(z):
        return road(z) + max(0, z-355) * (.010 if side < 0 else .005)

    parts, caps = [rim], [NORTH[side]]
    if side in STAIRS:
        a, b = STAIRS[side]
        parts, caps = ([[p for p in line if p[0] <= a], [p for p in line if p[0] >= b]] for line in (rim, NORTH[side]))
    if far:
        for part in parts:
            # Widen the section through the sharp turns to keep half a metre normal to the edge.
            steps = np.diff(part, axis=0)
            width = .52 * np.linalg.norm(steps, axis=1) / steps[:, 0]
            widths = np.maximum(np.r_[.55, width], np.r_[width, .55])
            strip(m, "facing", [(z, x-.04, x+w-.04, road(z)-.82, level(z)+1.34)
                               for (z, x), w in zip(part, widths)], side)
        return

    def band(name, path, a, b, lo, hi):
        strip(m, name, [(z, x+a, x+b, level(z)+lo, level(z)+hi) for z, x in path], side)

    # Projecting string courses below the handrail and a solid return at each landing.
    for part in parts:
        band("facing", part, -.05, .36, -1.2, .53)
        band("trim", part, -.04, .42, .42, .62)
        band("facing", part, .24, .45, -.79, -.6)
        for h in (-.41, -.19, .03):
            band("trim", part, .32, .46, h, h+.11)
    for path in (*caps, SOUTH[side]):
        band("facing", path, -.04, .37, .51, 1.26)
        band("trim", path, -.04, .42, 1.23, 1.37)

    # Three white pipes with a pair of posts at each expansion joint (photo 27).
    long = rim[len(NORTH[side])-1:1-len(SOUTH[side])]
    for h in (.76, 1.02, 1.28):
        band("rail", long, .12, .23, h, h+.1)
    ends = [long[0][0], *((a+b)/2 for a, b in zip(SUPPORTS, SUPPORTS[1:])), long[-1][0]]
    for a, b in zip(ends, ends[1:]):
        for z in np.linspace(a+.19, b-.19, round((b-a)/2.12)+1):
            strip(m, "rail", [(z+d, 12.695, 12.84, level(z)+.56, level(z)+1.43)
                              for d in (-.06, .06)], side)


def girder(m, side, far):
    sections = []
    for a, b in zip(SUPPORTS, SUPPORTS[1:]):
        for u in np.linspace(-1, 1, 11 if far else 41)[:-1]:
            z = a + (b-a)*(u+1)/2
            sections.append((z, 4.5, 12.58, road(z)-3.04-5.05*u*u, road(z)-.2))
    sections.append((384, 4.5, 12.58, road(384)-8.09, road(384)-.2))
    # The south-east foot ends above the roof of the building under it (7.9 m).
    if side > 0:
        sections = [(z, a, b, max(lo, 8.0) if z > 370 else lo, hi) for z, a, b, lo, hi in sections]
    if far:
        strip(m, "facing", sections, side)
        return
    # Each cross section runs round the concrete soffit, projecting aggregate
    # border, recessed Portland stone panels, top and inner face in that order.
    profile = [[(side*x, h, z) for x, h in ((a, lo), (12.69, lo), (12.69, lo+.67),
                (12.65, lo+.67), (12.65, hi), (a, hi))] for z, a, _, lo, hi in sections]
    for i, name in enumerate(("concrete", "trim", "trim", "facing", "concrete", "concrete")):
        j = (i+1) % 6
        for p, q in zip(profile, profile[1:]):
            m.add(name, [[p[i], p[j], q[j]][::side], [p[i], q[j], q[i]][::side]])
    for row, direction in ((profile[0], -side), (profile[-1], side)):
        m.add("concrete", [[row[i], row[j], row[k]][::direction]
                           for i, j, k in ((0, 1, 3), (1, 2, 3), (0, 3, 4), (0, 4, 5))])
    for i, (z, _, _, lo, hi) in enumerate(sections[1:-1], 1):
        w = .057 if i % 40 == 20 else .014
        a, b, c, d = [(side*12.662, h, z+side*t) for h, t in
                      ((lo+.67, -w), (hi-.58, -w), (hi-.58, w), (lo+.67, w))]
        m.add("trim", [[a, b, c], [a, c, d]])


def build(m, far):
    for z in SUPPORTS[1:-1]:
        pier(m, z, far)
    # The slab and closely spaced transverse beams are visible from Queen's Walk.
    depth = 1.93 if far else 1.22
    strip(m, "concrete" if far else "shade", [(z, -4.6, 4.6, h-depth, h-.25) for z, h in LEVELS])
    if not far:
        for a, b in zip(SUPPORTS, SUPPORTS[1:]):
            for i, z in enumerate(np.linspace(a, b, 41)[:-1]):
                w = .48 if i % 10 == 0 else .16
                strip(m, "concrete", [(z+d, -4.52, 4.52, road(z)-1.93, road(z)-1.16)
                                      for d in (-w, w)])
    strip(m, "facing", [(z, -12.5, 12.5, 1.5, 13.9) for z in (-3.6, 1.3)])
    for side in (-1, 1):
        girder(m, side, far)
        strip(m, "concrete", [(z, 4.45, x+.07, road(z)-1.8, road(z)-.22)
                              for z, x in SOUTH[side]], side)
        strip(m, "facing", [(z, 4.45, x+.07, 1.6 if z <= 1.2 else 6.5, road(z)-.22)
                           for z, x in NORTH[side]], side)
        parapet(m, side, far)


for far in (True, False):
    m = Model(MATERIALS)
    build(m, far)
    # Deck centre at station zero is E530685.416 N180693.232.
    c, t = .86071307, .50909037
    for name, parts in m.tris.items():
        if parts:
            m.tris[name] = [np.concatenate(parts) @ [[c, 0, -t], [0, 1, 0], [t, 0, c]]
                            + [-103.584, 0, -176.232]]
    path = Path(__file__)
    m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))
