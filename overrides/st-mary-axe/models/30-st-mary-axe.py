"""30 St Mary Axe. The centre is 0.32 m east of the integer origin.
Photo 07, scaled to the 56.8 m OSM diameter, gives the silhouette above 30 m.
The foot is hidden there. Use the lower OSM parts and the legs in photos 02 and 04.
The main steel nodes are two floors apart, 18 to a ring. One angular unit is 5 degrees.
"""

from pathlib import Path

import numpy as np
from kit import Model, Wall

m = Model({"glass": (0x9cc4dc, .7, .09), "glass:dark": (0x142939, .7, .09),
           "steel": (0xf2faf7, .15, .32), "aluminium": (0x8da6ab, .38, .34),
           "frame": (0x25313e, .36, .4), "granite": (0x494e59, .08, .64),
           "bronze": (0x998470, .58, .35), "soffit": (0xabaeae, .12, .55)})
centre = np.array([.32, 0, .01])
# Radius at each set of nodes, from ground to the sawtooth under the crown.
radii = [24.83, 25.65, 26.25, 26.85, 27.4, 27.8, 28.12, 28.32, 28.4,
         28.32, 28.04, 27.6, 27.0, 26.16, 25.14, 23.89, 22.35, 20.5, 18.2]


def radial(u):
    t = np.radians(172 + 5 * u)
    return np.array([np.cos(t), 0, -np.sin(t)])


def at(u, h, r):
    return centre + radial(u) * r + [0, h, 0]


def node(u, floor):
    return at(u, 4.15 * floor, np.interp(floor / 2, range(19), radii))


def quad(name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def strip(name, a, b, width, depth):
    """A glazing bead just proud of the joint between two panels."""
    normal = (a + b) / 2 - centre
    normal[1] = 0
    normal /= np.linalg.norm(normal)
    side = np.cross(b - a, normal)
    side *= width / (2 * np.linalg.norm(side))
    a, b = a + depth * normal, b + depth * normal
    quad(name, a - side, a + side, b + side, b - side)


def panes(name, a, b, c):
    """One storey. Two triangular panes and a kite sit on a charcoal frame.
    The glazing bars are the gaps left between the three raised panes."""
    normal = np.cross(b - a, c - a)
    normal /= np.linalg.norm(normal)
    m.add("frame", [[a, b, c]])
    a, b, c = np.array([a, b, c]) + .028 * normal
    left, right, mid = (a + c) / 2, (b + c) / 2, (a + b) / 2
    for p in ([a, mid, left], [mid, b, right], [mid, right, c, left]):
        q = np.array(p)
        q += (.065 if len(q) == 3 else .043) * (q.mean(0) - q)
        # The floor edges show as darker, wider bars between the panes.
        q[:2 if len(q) == 3 else 1] += .015 * (c - mid)
        m.add(name, [q[:3]] if len(q) == 3 else [q[:3], q[[0, 2, 3]]])


def leg(x, y, f):
    """Folded cladding. The two cheeks meet the neighbouring leg on a mitre."""
    a = node(x, f) + .1 * radial(x)
    b = node(y, f + 2) + .1 * radial(y)
    sign = 1 if y > x else -1
    p, q = a - .7 * radial(x), b - .7 * radial(y)
    left = p + [0, 1.27, 0], q - sign * .69 * radial(y + 18)
    right = p + sign * .69 * radial(x + 18), q - [0, 1.27, 0]
    if sign < 0:
        left, right = right, left
    quad("steel", left[0], a, b, left[1])
    quad("steel", a, right[0], right[1], b)
    quad("aluminium", right[0], left[0], left[1], right[1])
    # Fine joints between the four cladding panels on each cheek.
    for l, r in ((left, (a, b)), ((a, b), right)):
        for t in (.25, .5, .75):
            p, q = [(1 - t) * a + t * b + .043 * radial((x + y) / 2) for a, b in (l, r)]
            quad("granite", p, q, q + [0, .018, 0], p + [0, .018, 0])


# Four one-storey triangles in each big triangle. The six dark atria move
# left one glazing bay per floor when viewed from outside (photos 06 and 15).
for level in range(18):
    f = 2 * level
    for u in range(-2 * (level % 2), 72 - 2 * (level % 2), 4):
        a, b, c = node(u, f), node(u + 4, f), node(u + 2, f + 2)
        for rising in (True, False):
            k = u if rising else u + 2
            if (level == 0 and rising) or (level < 2 and (k + 2) % 72 in (0, 2, 4)):
                continue
            y, step = (f, 1) if rising else (f + 2, -1)
            p, q, r = [node(k + i, y) for i in (0, 2, 4)]
            s, t, tip = node(k + 1, f + 1), node(k + 3, f + 1), node(k + 2, y + 2 * step)
            glass = "glass:dark" if (k + y) % 12 == 0 or level == 17 and not rising else "glass"
            for tri in ((p, q, s), (q, r, t), (s, t, tip), (t, s, q)):
                panes(glass, *tri[::step])
                if level == 0 or level == 1 and k % 72 in (66, 68, 4, 6):
                    m.add("frame", [tri[::-step]])
        for x, start in ((u, a), (u + 4, b)):
            if level == 0 or level == 1 and (u + 2) % 72 in (0, 4):
                leg(x, u + 2, f)
            else:
                # The glass bows out by up to 11 cm between the two steel nodes.
                width = .15 if (x + f) % 12 in (0, 4) and x > u else .28
                strip("steel", start, c, width, .17)


def band(name, h0, r0, h1, r1):
    for i in range(0, 72, 2):
        quad(name, at(i, h0, r0), at(i + 2, h0, r0), at(i + 2, h1, r1), at(i, h1, r1))


# The dome has finer diamonds, a louvred band and two projecting maintenance rails.
dome = [(149.4, 18.2), (153.4, 16.95), (157.3, 15.55), (161.1, 14.02),
        (164.9, 12.4), (168.6, 10.55), (172.3, 8.46), (175.6, 6.25),
        (178.2, 4.1), (179.55, 2.32)]
for j, ((h, r), (y, radius)) in enumerate(zip(dome, dome[1:])):
    for i in range(j % 2, 72, 2):
        a, b = at(i, h, r), at(i + 2, h, r)
        c, d = at(i + 1, y, radius), at(i + 3, y, radius)
        m.add("glass:dark", [[a, b, c]])
        m.add("granite" if j == 1 else "glass:dark", [[b, d, c]])
        for k, p in ((i, a), (i + 2, b)):
            major = (k - j if k == i else k + j) % 4 == 0
            strip("steel" if major else "aluminium", p, c, .115 if major else .048, .045)
        strip("frame", a, b, .07, .035)
        if j == len(dome) - 2:
            m.add("glass:dark", [[c, d, at(0, 180, 0)]])
for h, r in ((150.7, 18.96), (152.85, 18.28)):
    band("bronze", h - .16, r, h + .16, r)
    band("frame", h + .16, r, h + .16, r - .44)
    band("frame", h - .16, r - .44, h - .16, r)
    band("frame", h + .16, r - .44, h - .16, r - .44)
    for i in range(0, 72, 4):
        a, b = at(i, h - .65, r - 1.55), at(i, h, r - .12)
        d = radial(i + 18) * .09
        quad("frame", a - d, a + d, b + d, b - d)
        quad("frame", a - d + [0, .15, 0], b - d + [0, .15, 0], b + d + [0, .15, 0], a + d + [0, .15, 0])

# The inner edge of the stand-in's circular footway comes within 20.80 m
# of the centre. Leave room for the door frames in front of the glazing.
lobby = 20.6
band("frame", -2, lobby, .25, lobby)
band("glass", .25, lobby, 16.6, lobby)
for h, r in ((8.3, 25.65), (16.6, 26.25)):
    band("soffit", h - .43, lobby, h - .43, r - .55)
    band("frame", h - .43, r - .55, h, r)
    band("frame", h, r, h, lobby)
for i in range(0, 72, 2):
    p, q = at(i, 0, lobby), at(i + 2, 0, lobby)
    w = Wall(m, (p[0], -p[2]), (q[0], -q[2]), (0, 0))
    for x in (0, w.length / 2):
        w.box("frame", x - .045, x + .045, .23, 16.6, -.04, .09, (0, 1, 4))
    for h in (3.2, 5.44):
        w.box("frame", 0, w.length, h, h + .1, .02, .07, (0, 1, 3, 4, 5))
    if i in (68, 70, 0, 2, 4, 6):
        # Recessed mezzanine under the upper pair of entrance arches.
        w.box("frame", -.1, w.length + .1, 11.98, 12.58, -.1, .84, (4,))
        w.box("soffit", -.1, w.length + .1, 11.89, 11.98, -.1, .84, (1, 4))
    if i in (0, 2):
        for x in (.12, w.length / 2, w.length - .12):
            w.box("aluminium", x - .055, x + .055, 0, 3.2, 0, .18)
        w.box("aluminium", 0, w.length, 3.1, 3.22, 0, .18)
        w.box("aluminium", 0, w.length, .16, .28, 0, .16)
        for x in (w.length / 2 - .18, w.length / 2 + .18):
            w.box("steel", x - .025, x + .025, .86, 1.98, .07, .16)

# The black folded beam between the two sets of legs.
for i in (-2, 2):
    a, b = [at(x, 8.3, 25.75) for x in (i, i + 4)]
    c = at(i + 2, 8.3, 26.05)
    for sign in (-1, 1):
        edge = at(i + 2, 8.3 + sign * .49, 25.42)
        m.add("granite", [[a, c, edge][::sign], [c, b, edge][::sign]])

# Dark stone shoes and the interrupted low wall beside the entrance.
for i in range(0, 72, 4):
    p = at(i, .18, 24.86)
    side = radial(i + 18)
    corners = [p + side * x + radial(i) * z for x, z in ((0, .16), (1.52, 0), (0, -.66), (-1.52, 0))]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        m.add("granite", [[a, b, p + [0, .62, 0]]])
        quad("granite", a - [0, 2, 0], b - [0, 2, 0], b, a)
    if i in (0, 4, 8, 68):
        a, b = [at(i + k, 0, 27.7) for k in (-1.25, 1.25)]
        w = Wall(m, (a[0], -a[2]), (b[0], -b[2]), (0, 0))
        w.box("granite", 0, w.length, -2, .65, -.5, 0, (0,))
        w.box("aluminium", -.025, w.length + .025, .65, .71, -.54, .035, (0,))

m.save(Path(__file__).with_suffix(".glb"))
