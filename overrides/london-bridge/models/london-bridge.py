"""London Bridge, 1973. Metres east across the roadway and north along it from
the first deck section at E532782.36 N180382.76. Heights are above sea level."""

from pathlib import Path

import numpy as np
from kit import Model, Wall

MATERIALS = {"concrete": (0xC6BFB4, 0, .84), "granite": (0xA6A5A0, .04, .6),
             "shade": (0x46433F, 0, .9), "stone": (0xBBB1A1, 0, .83),
             "steel": (0xD2D5D6, .58, .25), "wet": (0x595A48, 0, .74),
             "soffit": (0x948C80, 0, .94), "joint": (0x837D74, 0, .87)}
# Centre levels at 10 m intervals. The west pavement rises up to 5 cm
# more than the east. The two little points on each rim mark the pier axes.
LEVELS = [12.502, 12.861, 13.199, 13.509, 13.789, 14.044, 14.278, 14.483,
          14.654, 14.792, 14.897, 14.971, 15.017, 15.047, 15.063, 15.058,
          15.033, 14.995, 14.94, 14.858, 14.742, 14.592, 14.41, 14.199,
          13.959, 13.698, 13.442, 13.22, 13.049]
PIERS = (91.93, 195.9)
# Continue about a metre beyond the surveyed edges to meet the generated walls.
WEST = [(-15.43, -2.65), (-15.45, -1.5), (-16.03, .38), (-16.04, 90.3), (-16.42, 91.89),
        (-16.03, 93.6), (-16.05, 194.23), (-16.44, 195.88), (-16.06, 197.52),
        (-16.07, 280.44), (-15.46, 282.33), (-15.43, 283.5)]
EAST = [(15.49, -2.6), (15.46, -1.47), (15.57, -.82), (16.03, .4), (16.02, 90.33),
        (16.4, 91.98), (16.02, 93.62), (16.01, 194.27), (16.39, 195.91),
        (16, 197.56), (15.99, 249.06), (16.26, 250.56), (15.99, 251.88),
        (15.99, 279.97), (15.94, 280.32), (15.51, 280.83), (14.59, 281.11),
        (13.4, 281.89), (11.83, 281.8), (10.76, 282.09), (10.35, 282.36), (9.56, 283.6)]


def road(y):
    return np.interp(y, [-1.5, *range(0, 281, 10), 282.36], [12.45, *LEVELS, 13.02])


def band(m, name, rows):
    """Join pairs of upright edges (across, along, bottom, top), closing only the ends."""
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        skip = ([2] if i else []) + ([4] if i < len(rows)-2 else [])
        m.hexa(name, [(x, h[j], -y) for j in (0, 1)
                      for x, y, *h in (a[0], a[1], b[1], b[0])], skip)


def parapet(m, line, side, far):
    xy = np.array(line)
    # Mitres follow the turns at the ends, including the return on King William Street.
    v = np.diff(xy, axis=0)
    v = side * v[:, ::-1] * [1, -1] / np.linalg.norm(v, axis=1)[:, None]
    n = np.vstack((v[0], v[:-1]+v[1:], v[-1]))
    n /= (n * np.vstack((v, v[-1]))).sum(axis=1)[:, None]
    # One row per change of slope for the continuous mouldings and rail.
    rows = []
    for i, (a, b) in enumerate(zip(xy, xy[1:])):
        length = np.linalg.norm(b-a)
        for t in np.linspace(0, 1, int(np.ceil(length/15))+1)[int(i > 0):]:
            p = a + t*(b-a)
            rows.append((p, n[i] + t*(n[i+1]-n[i]), road(p[1]) - side*.025))

    def strip(name, lo, hi, inner, outer):
        band(m, name, [[(*(p+d*normal), h+lo, h+hi) for d in (inner, outer)]
                       for p, normal, h in rows])

    if far:
        strip("granite", -.65, 1.34, -.045, .475)
        return
    strip("soffit", -.56, -.15, -.07, .29)
    strip("concrete", -.16, .045, -.07, .36)
    strip("shade", -.02, 1.08, .005, .29)
    strip("steel", 1.21, 1.34, -.06, .36)
    # Polished granite panels separated by recessed joints. A narrow horizontal
    # rebate runs below the coping on the pavement face (Holt and ChiralJon).
    for (a, u, low), (b, v, high) in zip(rows, rows[1:]):
        length = np.linalg.norm(b-a)
        count = max(1, round(length/.98))

        def piece(name, start, end, lo, hi, inner, outer, skip=()):
            corners = []
            for z in (lo, hi):
                for t, d in ((start, inner), (start, outer), (end, outer), (end, inner)):
                    x, y = a + t*(b-a) + d*(u + t*(v-u))
                    corners.append((x, low+t*(high-low)+z, -y))
            m.hexa(name, corners, skip)

        for k in range(count):
            left, right = k/count + .022/length, (k+1)/count - .022/length
            piece("granite", left, right, .035, 1.1, -.055, .35, (0,))
            piece("shade", left, right, .935, .957, -.061, -.05, (0, 1, 2, 3, 4))
            centre = (left+right)/2
            piece("steel", centre-.063/length, centre+.063/length, 1.09, 1.22, .055, .235, (0, 1))


def deck(m, far):
    # Four adjoining boxes with a common top slab. The underside deepens
    # parabolically towards the two bearings, as in the view from Cannon Street.
    stations = [-2.6, .5, 14, 30, 50, 65, 80, *np.linspace(*PIERS, 11),
                210, 225, 240, 256, 268, 280, 282.35, 283.55]
    # Carry the slab out to the parapet at each pointed cutwater.
    for y in (*PIERS, 250.56):
        stations.extend((y-1.65, y+1.65))
    stations.append(250.56)
    if not far:
        stations.extend(range(15, 275, 4))
    stations = sorted(set(stations))
    slab, boxes = [], [[], [], [], []]
    for y in stations:
        h = road(y)
        depth = 2.15 + 3.15 * max(0, 1 - min(abs(y-p) for p in PIERS)/52)**2
        left, right = (-15.49, 15.55) if y < 0 else (-16.08, 16.04)
        if y in PIERS:
            left, right = -16.49, 16.45
        if y == 250.56:
            right = 16.29
        if y > 280:
            left, right = -15.51, 10.47 if y < 283 else 9.65
        slab.append([(x, y, h-.77, h-.19) for x in (left, right)])
        for rows, x in zip(boxes, (-12, -4, 4, 12)):
            rows.append([(x+d, y, h-depth, h-.68) for d in (-3.62, 3.62)])
    band(m, "shade", slab)
    for rows in boxes:
        band(m, "concrete", rows[1:-2])
    if far:
        return

    # Recesses in shadow between boxes and darker, downward-facing soffits.
    faces = np.concatenate(m.tris["concrete"])
    normals = np.cross(faces[:, 1]-faces[:, 0], faces[:, 2]-faces[:, 0])
    inside = (abs(normals[:, 0]) > 0) & (abs(faces[:, :, 0].mean(axis=1)) < 15)
    down = normals[:, 1] < 0
    m.tris["concrete"] = [faces[~(inside | down)]]
    m.add("shade", faces[inside])
    m.add("soffit", faces[down])
    # Narrow transverse joints between the precast segments, visible from the river.
    for rows in boxes:
        for y in np.arange(15, 276, 2):
            bottom = np.interp(y, stations, [r[0][2] for r in rows])
            x0, x1 = rows[0][0][0], rows[0][1][0]
            m.hexa("shade", [(x, h, -s) for h in (bottom-.015, bottom+.01)
                             for x, s in ((x0, y-.025), (x1, y-.025), (x1, y+.025), (x0, y+.025))],
                   (1, 2, 3, 4, 5))
    for side in (-1, 1):
        f = Wall(m, (side*15.62, 0), (side*15.62, 1), (0, 0))
        for y in np.arange(15, 276, 2):
            bottom = np.interp(y, stations, [r[0][2] for r in boxes[0]])
            f.box("joint", y-.021, y+.021, bottom, road(y)-.69, -.01, .012, (0, 1, 3, 4, 5))


def block(m, name, ring, bottom, top):
    m.prism(name, ring, bottom, top)
    base = m.tris[name][-1][:, ::-1].copy()
    base[..., 1] = bottom
    m.add(name, base)


def supports(m, far):
    # OSM ways 431275462/3, recentered on the generated deck. Pointed ends.
    for y in PIERS:
        ring = np.array([(-16, y-1), (16, y-1), (16.5, y), (16, y+1), (-16, y+1), (-16.5, y)])
        block(m, "stone" if far else "shade", ring, -6.5, 9.72)
        if far:
            continue
        # Tidal staining below the dressed courses, with a recessed mortar bed.
        courses = [-6.4, 2.05, 3, 3.95, 4.9, 5.85, 6.8, 7.75, 8.7, 9.65]
        outer = (ring-[0, y])*[1.002, 1.045] + [0, y]
        for k, (lo, hi) in enumerate(zip(courses, courses[1:])):
            block(m, "wet" if hi < 5 else "granite", outer, lo, hi-.045)
            for side in (-1, 1):
                f = Wall(m, (0, y), (1, y), (0, y-side))
                for x in np.arange(-15 + 1.5*(k%2), 16, 3):
                    f.box("joint" if hi > 5 else "shade", x-.018, x+.018, lo, hi-.045,
                          1.04, 1.058, (0, 1, 3, 4, 5))
        for side in (-1, 1):
            f = Wall(m, (0, y), (1, y), (0, y-side))
            for x in (-13.2, -10.8, -5.2, -2.8, 2.8, 5.2, 10.8, 13.2):
                f.box("shade", x-.31, x+.31, 8.76, 9.19, 1, 1.35)
                f.box("joint", x-.45, x+.45, 9.14, 9.25, 1, 1.49)
            f = Wall(m, (side*15.6, y), (side*15.6, y+1), (0, y))
            f.box("stone", -.36, .36, 9.58, 12.91, -.2, .87)
            f.box("joint", -.4, .4, 12.91, 13.02, -.12, .91)
    # The wharf path passes in front of the north abutment. Leave its stairs free.
    f = Wall(m, (0, 0), (1, 0), (0, -1))
    f.box("stone", -15.94, 15.94, -6.5, 11.15, .5, 14)
    block(m, "stone", [(-15.94, 254), (9, 254), (9, 275), (15.94, 275),
                       (15.94, 280), (-15.94, 280)], -6.5, 11.5)


for far in (False, True):
    m = Model(MATERIALS)
    deck(m, far)
    supports(m, far)
    parapet(m, WEST, -1, far)
    parapet(m, EAST, 1, far)
    c, t = .981641, .190738
    for name, parts in m.tris.items():
        if parts:
            m.tris[name] = [np.concatenate(parts) @ [[c, 0, t], [0, 1, 0], [-t, 0, c]]
                            + [-26.64, 0, 137.24]]
    m.save(Path(__file__).with_name("london-bridge-far.glb" if far else "london-bridge.glb"))
