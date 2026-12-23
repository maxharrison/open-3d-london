"""Ten Trinity Square, formerly the Port of London Authority. OSM relation 1020011 v23.
Heights relative to 13.48 m OD. The positions of the roof terraces and setbacks
come from the EA DSM. Elevation proportions follow photos 03, 20, 27 and 38."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stone": (0xd8d1c3, 0, .81), "carving": (0xeee7d8, 0, .78), "ashlar": (0x998f81, 0, .86),
           "lead": (0x64696b, .12, .66), "glass": (0x43545e, .6, .1), "bronze": (0x262425, .45, .45),
           "gold": (0xd6aa53, .45, .42), "copper": (0x97c1bb, .25, .48)})
DEEP = -2
outer = np.array([(33.75, 41.66), (22.24, 40.45), (22.47, 39.11), (-30, 31.37), (-30.30, 33.86),
                  (-41.24, 32.43), (-40.02, 21.92), (-37.84, 22.13), (-31.30, -32), (-33.16, -32.22),
                  (-32.04, -42.02), (-21.46, -40.91), (-21.61, -39.39), (5.82, -36.72), (6.05, -38.37),
                  (17.56, -37.13), (17.29, -34.76), (18.06, -34.25), (19.02, -35.27), (38.29, -10.76),
                  (37.26, -9.71), (37.42, -8.98), (39.72, -8.49), (38.39, 3.17), (36.60, 3.19),
                  (33.48, 29.93), (35.10, 30.27)])
court = np.array([(-17.88, -21.60), (-21.97, 14.48), (-19.82, 17.61), (16.67, 21.68), (19.04, 20.20),
                  (20.98, 2.99), (16.11, -3.10), (-1.19, 10.24), (-11.49, 8.71), (-10.38, -1.26),
                  (5.79, -14.33), (4.72, -15.83), (6.24, -17.23), (3.45, -20.74), (-15.30, -23.24)])
# Local coordinates on the diagonal elevation. x runs right, d towards the gardens.
centre = (outer[18] + outer[19]) / 2
f = Front(m, centre, outer[19], (0, 0))


def panel(w, name, x0, x1, y0, y1, d):
    w.box(name, x0, x1, y0, y1, d - .01, d, (0, 1, 3, 4, 5))


def flat(w, name, shape, d):
    w.relief(name, shape, d, d, "none")


def plaque(w, x, y, a, b, d, width=.09):
    rect = s.box(x-a, y-b, x+a, y+b)
    flat(w, "ashlar", rect, d + .01)
    w.relief("carving", rect.buffer(width, join_style="mitre").difference(rect), d, d + .095)
    panel(w, "stone", x-a+.05, x+a-.05, y-b+.05, y+b-.05, d + .048)


def disc(w, name, x, y, r, d, n=3):
    flat(w, name, s.Point(x, y).buffer(r, quad_segs=n), d)


def pane(w, x, y0, y1, half, d, rows=3, cols=2):
    panel(w, "bronze", x-half, x+half, y0, y1, d)
    a = half - .07
    panel(w, "glass", x-a, x+a, y0+.07, y1-.07, d+.018)
    for q in np.linspace(x-a, x+a, cols+1)[1:-1]:
        panel(w, "bronze", q-.032, q+.032, y0, y1, d+.042)
    for h in np.linspace(y0, y1, rows+1)[1:-1]:
        panel(w, "bronze", x-a, x+a, h-.03, h+.03, d+.04)


def gate(w, c, h0, h1, half, depth, leaves):
    panel(w, "bronze", c-half, c+half, h0, h1, depth)
    for x in np.linspace(c-half, c+half, leaves*3+1):
        panel(w, "lead", x-.019, x+.019, h0+.3, h1-.1, depth+.065)
    for y in (h0+.4, h0+.57, h1-.61, h1-.48):
        panel(w, "lead", c-half, c+half, y, y+.055, depth+.07)
    for i in range(leaves):
        x, h = c-half+(i+.5)*2*half/leaves, h0+.46*(h1-h0)
        disc(w, "gold", x, h, .155, depth+.08)
        w.bump("gold", x, h, .093, depth+.081, .06)


def capital(w, x, y, d, scale):
    # Furled tips above two tiers of overlapping leaves.
    for k in (-1, 1):
        w.bump("carving", x+k*.83*scale, y-.34*scale, .225*scale, d, .22*scale, 7)
    for j in range(2):
        for k in range(4-j):
            a = x + (k-1.5+j*.5)*.45*scale
            b = y - (1.6-.51*j)*scale
            points = [(a + dx*scale, b + dy*scale) for dx, dy in ((-.11, 0), (-.22, .48), (0, .67), (.22, .48), (.11, 0))]
            p = w.map(points, d-.08*scale)
            tip = w.at(a, b+.48*scale, d+.24*scale)
            m.add("carving", [[p[i-1], tip, p[i]][::(-1 if w.flip else 1)] for i in range(5)])


def column(w, x, d, y0, y1, r):
    # Match the kit's plinth and fluted shaft up to the astragal.
    n = 19 if w is f else 12
    neck = y1-2.3*r
    w.box("stone", x-1.35*r, x+1.35*r, y0, y0+.27*r, d-1.35*r, d+1.35*r)
    w.lathe("stone", x, d, [(1.3*r, y0+.27*r), (1.3*r, y0+.54*r), (1.1*r, y0+.675*r), (1.05*r, y0+.9*r)], n)
    w.lathe("stone", x, d, [(r, y0+.9*r), (.98*r, y0+.4*(neck-y0)), (.85*r, neck)], n, True)
    w.lathe("carving", x, d, [(1.1*r, y0+.69*r), (1.19*r, y0+.79*r), (1.14*r, y0+.91*r), (r, y0+1.04*r)], 10)
    w.lathe("stone", x, d, [(.88*r, y1-2.36*r), (.94*r, y1-2.28*r), (.86*r, y1-2.15*r)], 10)

    # A bell with two staggered rows of folded acanthus leaves.
    w.lathe("stone", x, d, [(.85*r, neck), (.89*r, y1-1.25*r), (1.01*r, y1-.62*r), (1.16*r, y1-.13*r)], 12)
    w.box("carving", x-1.17*r, x+1.17*r, y1-.14*r, y1, d-1.17*r, d+1.17*r, (1,))

    def point(side, h, out):
        return w.at(x+r*(out*np.cos(a)+side*np.sin(a)), y1+r*h, d+r*(out*np.sin(a)-side*np.cos(a)))

    for j in range(2):
        for a in (np.arange(8)+.5*j)*np.pi/4:
            h, b = -2.21+.62*j, .84+.07*j
            rib = point(0, h+.62, b+.29)
            foot = point(0, h, b-.05)
            tip = point(0, h+.71, b+.44)
            crest = point(0, h+.96, b+.31)
            for q in (-1, 1):
                edge = point(q*.31, h+.54, b+.025)
                lobe = point(q*.23, h+.85, b+.17)
                faces = [[foot, edge, rib], [rib, edge, lobe], [rib, lobe, tip], [tip, lobe, crest]]
                m.add("carving", [tri[::q] for tri in faces])

    # Project the curled volutes diagonally to the corners of the abacus.
    curl = s.Polygon([(z*r, y1+h*r) for z, h in [
        (.89, -1.12), (1.17, -.59), (1.39, -.34), (1.5, -.37), (1.48, -.48),
        (1.37, -.45), (1.33, -.55), (1.51, -.63), (1.66, -.49), (1.63, -.27),
        (1.48, -.13), (1.21, -.17), (.94, -.48)]])
    c = w.a+x*w.along+d*w.out
    for a in np.arange(4)*np.pi/2+np.pi/4:
        end = c+np.cos(a)*w.along+np.sin(a)*w.out
        side = np.sin(a)*w.along-np.cos(a)*w.out
        Front(m, c, end, c-side).relief("carving", curl, -.13*r, .13*r)
        flat(Front(m, c, end, c+side), "carving", curl, .13*r)


def wreath(w, c, h, r, d):
    shape = s.Point(c, h).buffer(r, quad_segs=3)
    flat(w, "ashlar", shape.difference(shape.buffer(-.34*r)), d+.016)
    for t in np.arange(8)*np.pi/4:
        w.bump("carving", c+.83*r*np.cos(t), h+.83*r*np.sin(t), .28*r, d+.02, .12, 4)


# The five bays behind the colonnade. The end two have glazed doors.
pitch = 4.22
bays = np.arange(-2, 3)*pitch
openings = [s.box(c-1.22, y0, c+1.22, y1) for c in bays for y0, y1 in ((1.28, 5.45), (6.92, 10.59), (11.93, 14.52))]
flat(f, "stone", s.box(-10.45, DEEP, 10.45, 14.72).difference(s.union_all(openings)), -5.3)
for i, opening in enumerate(openings):
    x0, y0, x1, y1 = opening.bounds
    x = (x0+x1)/2
    f.reveal("ashlar", opening, -5.75, -5.3)
    if i % 3 == 0 and abs(x) < 5:
        gate(f, x, y0, y1, 1.22, -5.72, 4)
    else:
        pane(f, x, y0, y1, 1.22, -5.72, 5, 4)
    f.surround("stone", opening, .19, -5.3, -5.14, False)
    if i % 3:
        f.box("carving", x-1.64, x+1.64, y0-.24, y0, -5.31, -4.68, (4,))
        for h in (y0+.09, y0+.72):
            f.box("bronze", x-1.51, x+1.51, h, h+.05, -4.81, -4.75)
        for c in np.linspace(x-1.49, x+1.49, 16):
            panel(f, "bronze", c-.022, c+.022, y0, y0+.75, -4.768)
        for q in (-1, 1):
            f.box("bronze", x+q*1.51-.03, x+q*1.51+.03, y0+.71, y0+.77, -5.3, -4.76)
        for q in (-1, 0, 1):
            disc(f, "gold", x+q*.91, y0+.41, .145, -4.745)
    if i % 3 != 2:
        f.cornice("carving", x-1.6, x+1.6, y1+.18, y1+.54, .43, -5.3)
        for q in (-1, 1):
            c = x+q*1.46
            f.box("stone", c-.14, c+.14, y1-.34, y1+.28, -5.31, -4.95, (4,))
            f.bump("carving", c, y1+.04, .14, -4.95)
for x in (-1.5*pitch, -.5*pitch, .5*pitch, 1.5*pitch):
    column(f, x, -1.14, 1.28, 14.72, .79)
    f.box("stone", x-.53, x+.53, 1.28, 14.72, -5.31, -5.07, (0, 1, 4))
for sign in (-1, 1):
    x = sign*13
    a, b = sorted([sign*10.36, sign*(f.width-.32)])
    f.box("stone", a, b, DEEP, 14.72, -5.32, -.25, (0, 1, 4))
    # The short return meets the inset corner just behind the wing.
    f.box("stone", *sorted([sign*15.17, sign*f.width]), DEEP, 14.72, -.45, 0, (0, 1, 4))
    plaque(f, x, 7.15, 1.03, 5.53, -.25)
    for c in (x-1.71, x+1.71):
        f.box("stone", c-.78, c+.78, 1.28, 14.7, -.27, .015, (0, 1, 4))
        f.box("carving", c-.86, c+.86, 1.28, 1.76, -.26, .135)
        for q in np.linspace(-.65, .65, 8):
            f.lathe("stone", c+q, .015, [(.068, 1.76), (.068, 13.24)], 3, half=True)
        capital(f, c, 14.72, .09, 1)
    wreath(f, x, 13.87, .7, -.24)
    f.box("stone", x-2.54, x+2.54, DEEP, 1.28, -.29, 2.44, (0, 4))
    f.box("carving", x-2.55, x+2.55, 1.28, 1.36, -.2, 2.45)
# The tread edges are open to the street. The lamp socles form the side walls.
f.box("stone", -10.47, 10.47, DEEP, 1.28, -5.76, .25, (0, 4))
for i in range(6):
    h = 1.28 - i*.158
    f.sweep("stone", [(.25+.37*i, h), (.62+.37*i, h), (.62+.37*i, h-.158 if i<5 else DEEP)][::-1],
            -10.47, 10.47, False)


def lamp(x):
    d = 1.36
    f.box("stone", x-.96, x+.96, 1.36, 1.55, d-.95, d+.95)
    f.lathe("bronze", x, d, [(.94, 1.55), (.91, 1.66), (.71, 1.74), (.82, 1.86), (.6, 1.99),
                             (.28, 2.09), (.35, 2.23), (.17, 2.36), (.18, 3.22), (.24, 3.26), (.18, 3.32), (.3, 3.46),
                             (.27, 3.76), (.16, 3.81), (.12, 4.48)], 8)
    f.bump("bronze", x, 3.59, .22, d+.24, .17, 8)
    f.lathe("gold", x, d, [(.17, 4.25), (.14, 4.32)], 8)
    for q in (-1, 1):
        f.beam("bronze", (x, 3.52), (x+q*.75, 3.74), .14, .22, d)
        f.beam("bronze", (x+q*.38, 3.58), (x+q*.65, 4.08), .11, .13, d)
        f.bump("bronze", x+q*.52, 2.02, .14, d+.42, .19)
    for q in (-1, 0, 1):
        c, y = x+q*.65, 4.03 if q else 4.43
        f.lathe("bronze", c, d, [(.06, y-.18), (.18, y), (.16, y+.11)], 6)
        f.lathe("carving", c, d, [(.155, y+.11), (.235, y+.57)], 6)
        f.lathe("bronze", c, d, [(.26, y+.56), (.26, y+.65), (.08, y+.77), (.035, y+.88)], 6)
        f.lathe("gold", c, d, [(.033, y+.82), (.062, y+.88), (.016, y+.95)], 5)
        for a in np.arange(6)*np.pi/3:
            m.beam("bronze", f.at(c+.16*np.cos(a), y+.1, d+.16*np.sin(a)),
                   f.at(c+.24*np.cos(a), y+.59, d+.24*np.sin(a)), .031, .031, f.normal)


for x in (-13, 13):
    lamp(x)
    f.lathe("carving", x, -.45, [(.093, 20.24), (.052, 29.6)], 8)
    f.lathe("gold", x, -.45, [(.045, 29.6), (.109, 29.7), (.02, 29.8)], 6)

# Entablature and balustrade across the portico, in front of the attic.
f.box("stone", -f.width, f.width, 14.72, 17.97, -5.37, -.06, (1, 4))
f.sweep("carving", [(-.06, 14.72), (.1, 14.72), (.14, 14.91), (.14, 15.08), (.23, 15.14),
                    (.23, 15.25), (-.06, 15.28)], -f.width, f.width)
for x in (-14.95, -10.72, 10.72, 14.95):
    wreath(f, x, 15.88, .33, -.06)
for x in np.linspace(-15.08, 15.08, 36):
    f.box("carving", x-.185, x+.185, 16.83, 17.36, .33, .78, (1, 4))
f.sweep("stone", [(-.06, 16.43), (.16, 16.54), (.16, 16.71), (.4, 16.77), (.4, 17.25), (.91, 17.29),
                  (.91, 17.58), (1.04, 17.73), (1.04, 17.98), (-5.38, 18.02)], -15.71, 15.71)
f.box("stone", -15.56, 15.56, 17.98, 18.64, -.91, .16)
f.box("lead", -15.64, 15.64, 19.99, 20.22, -.97, .22)
f.box("carving", -15.6, 15.6, 19.84, 20, -.97, .21)
for c in bays:
    for x in np.linspace(c-1.38, c+1.38, 7):
        f.lathe("carving", x, -.32, [(.15, 18.64), (.218, 19.03), (.19, 19.27), (.092, 19.56), (.17, 19.84)], 4)
for x in np.arange(-1.5, 2)*pitch:
    f.box("stone", x-.5, x+.5, 18.64, 19.84, -.88, .09, (0, 1))
for q in (-1, 1):
    a, b = sorted([q*10.06, q*15.56])
    f.box("stone", a, b, 18.64, 19.84, -.88, .09, (0, 1))
    plaque(f, 12.9*q, 19.24, 1.31, .32, .09)

# The projecting tower base sits over the attic windows, behind the balustrade.
f.box("stone", -12.8, 12.8, 17.94, 26.48, -13, -5.45, (0, 2, 4))
attic = [s.box(x-.77, 18.91, x+.77, 22.12) for x in bays]
f.relief("stone", s.box(-12.8, 17.97, 12.8, 26.48).difference(s.union_all(attic)), -5.45, -5.17, "holes")
for x in bays:
    pane(f, x, 18.91, 22.12, .77, -5.41, 5, 3)
f.cornice("stone", -12.94, 12.94, 22.12, 23.24, .53, -5.17)
f.cornice("carving", -12.96, 12.96, 25.47, 26.53, .61, -5.17)
f.box("stone", -11.4, 11.4, 26.48, 27.4, -20.0, -5.67, (0,))
f.box("stone", -9.41, 9.41, 27.4, 28.03, -19.49, -5.79, (0,))
for x in np.linspace(-11.65, 11.65, 13):
    disc(f, "ashlar", x, 24.86, .47, -5.15)
    f.bump("carving", x, 24.86, .39, -5.13, .13, 8)
    f.bump("stone", x, 24.86, .16, -5, .08)
    swag = s.LineString([(x+.78*np.cos(a), 24.82-.72*np.sin(a)) for a in np.linspace(.15, np.pi-.15, 7)])
    f.relief("carving", swag.buffer(.15, cap_style="flat", join_style="mitre"), -5.17, -4.96)

# A separate frame on each side of the tower, zero at the centre of the cap.
axis = centre - f.out*12.57
tower = [Front(m, axis, axis+u, axis-v) for u, v in
         ((f.along, f.out), (-f.out, f.along), (-f.along, -f.out), (f.out, -f.along))]
t = tower[0]


def course(profile, material="stone"):
    """Mitred square courses, including the shallow stepped pyramid at the top."""
    for w in tower:
        for (r, h), (r1, h1) in zip(profile, profile[1:]):
            a, b = w.at(-r, h, r), w.at(r, h, r)
            c, d = w.at(r1, h1, r1), w.at(-r1, h1, r1)
            m.add(material, [[a, b, c], [a, c, d]])


def carving(w, path, n=6, material="carving"):
    """Tapered stone volumes. Each section gives position across, up, out and radius."""
    points = np.array([w.at(x, h, d) for x, h, d, r in path])
    axis = points[-1] - points[0]
    axis /= np.linalg.norm(axis)
    a = np.cross(axis, w.normal if abs(axis @ w.normal) < .9 else (0, 1, 0))
    a /= np.linalg.norm(a)
    b = np.cross(axis, a)
    dirs = [a*np.cos(k)+b*np.sin(k) for k in np.arange(n)*2*np.pi/n]
    rings = [p+np.array(dirs)*row[-1] for p, row in zip(points, path)]
    for lo, hi in zip(rings, rings[1:]):
        m.add(material, [[lo[i-1], lo[i], hi[i]] for i in range(n)] + [[lo[i-1], hi[i], hi[i-1]] for i in range(n)])
    for i in range(1, n-1):
        m.add(material, [[rings[0][0], rings[0][i+1], rings[0][i]], [rings[-1][0], rings[-1][i], rings[-1][i+1]]])


def figure():
    # Neptune's cloak, bent forward knee, raised left hand, trident and anchor.
    t.relief("stone", s.Polygon([(-.9, 33), (-1.25, 35.94), (-.77, 36.53), (.97, 36.91),
                                  (1.53, 35.05), (1.24, 35.11), (1.37, 34.38), (.74, 32.98), (.09, 32.6)]), 5.48, 5.96)
    for x in (-.92, .75, 1.09):
        carving(t, [(x*.82, 33.09, 6, .065), (x, 34.97, 6, .19), (x*.69, 36.49, 6, .08)], 4)
    carving(t, [(-.27, 32.56, 6.84, .15), (-.35, 33.45, 6.7, .22), (-.38, 33.93, 6.66, .21),
                (-.4, 34.45, 6.65, .34), (-.36, 34.92, 6.58, .36), (-.27, 35.17, 6.55, .25)], 10)
    carving(t, [(.93, 33.03, 7.3, .13), (.61, 33.68, 7.36, .23), (.43, 34.03, 7.41, .22),
                (.35, 34.42, 7.12, .345), (.29, 34.92, 6.61, .375), (.21, 35.16, 6.56, .26)], 10)
    for x, y, d in ((-.26, 32.55, 6.8), (.95, 33.02, 7.24)):
        carving(t, [(x, y, d-.17, .15), (x+.09, y-.08, d+.32, .12)])

    # Broad, shallow rib cage, rising towards the extended arm.
    angle = np.arange(12)*np.pi/6
    torso = []
    for x, h, d, width, depth, slope in [
            (0, 34.56, 6.6, .36, .32, 0), (-.07, 34.94, 6.59, .65, .47, 0),
            (-.05, 35.18, 6.57, .63, .49, .02), (-.04, 35.39, 6.57, .59, .43, .03),
            (-.01, 35.66, 6.56, .64, .47, .04), (.02, 35.92, 6.56, .69, .44, .06),
            (.04, 36.08, 6.56, .75, .49, .09), (.05, 36.32, 6.53, .81, .45, .14),
            (.06, 36.51, 6.53, .52, .32, .11), (.05, 36.64, 6.55, .21, .2, 0)]:
        torso.append([t.at(x+width*np.cos(a), h+slope*np.cos(a), d+depth*np.sin(a)) for a in angle])
    # Flatten the front across the sternum.
    for row in torso[4:8]:
        for i in (2, 4):
            row[i] += .066*t.normal
    for ring in (torso[0], torso[-1][::-1]):
        m.add("carving", [[ring[0], ring[i], ring[i+1]] for i in range(1, 11)])
    for lo, hi in zip(torso, torso[1:]):
        m.add("carving", [[lo[i], lo[i-1], hi[i-1]] for i in range(12)] + [[lo[i], hi[i-1], hi[i]] for i in range(12)])

    # High forehead, swept hair, brow and a beard in separate locks.
    carving(t, [(.03, 36.38, 6.59, .2), (.05, 36.88, 6.65, .22), (.05, 37.14, 6.63, .33),
                (.06, 37.36, 6.62, .32), (.06, 37.49, 6.61, .23), (.06, 37.54, 6.6, .1)], 12)
    carving(t, [(.09, 37.27, 6.9, .055), (.14, 37.12, 7.03, .066), (.14, 37.09, 7, .048)])
    carving(t, [(.04, 36.61, 6.95, .07), (.09, 36.93, 6.88, .235), (.08, 37.08, 6.88, .19)], 9)
    for q in (-1, 1):
        carving(t, [(.09, 37.23, 6.95, .045), (.1+q*.11, 37.26, 6.92, .055), (.08+q*.21, 37.24, 6.84, .035)], 5)
        carving(t, [(.05+q*.24, 36.93, 6.53, .075), (.05+q*.325, 37.12, 6.57, .119),
                    (.04+q*.29, 37.33, 6.59, .092), (.05+q*.17, 37.46, 6.57, .06)])
        carving(t, [(.04+q*.31, 36.88, 6.6, .043), (.05+q*.36, 37.07, 6.68, .089),
                    (.04+q*.28, 37.28, 6.77, .068), (.04+q*.25, 37.38, 6.69, .059)], 5)
        carving(t, [(.05+q*.19, 36.72, 6.9, .037), (.07+q*.23, 36.98, 6.81, .09),
                    (.06+q*.28, 37.16, 6.69, .069)], 5)
        carving(t, [(.06+q*.06, 36.55, 6.99, .027), (.07+q*.11, 36.79, 7.04, .081),
                    (.1+q*.06, 36.94, 7.08, .058)], 5)
        carving(t, [(.13, 37.06, 7.04, .047), (.12+q*.105, 37.04, 7.03, .05),
                    (.1+q*.17, 36.97, 6.97, .031)], 5)
    carving(t, [(.38, 36.27, 6.58, .31), (.78, 36.54, 6.74, .26), (1.18, 36.98, 6.95, .18),
                (1.47, 37.38, 7.21, .18), (1.68, 37.77, 7.44, .115), (1.83, 37.93, 7.56, .135)])
    carving(t, [(1.78, 37.92, 7.54, .074), (2.08, 38.15, 7.73, .042)])
    carving(t, [(-.38, 36.27, 6.51, .26), (-1.11, 35.83, 6.56, .21), (-.66, 35.33, 7.01, .16)])
    t.bump("carving", -.66, 35.35, .187, 6.98, .21)
    t.beam("stone", (-.41, 35.06), (-1.83, 36.92), .105, .13, 7.06)
    t.beam("carving", (-1.97, 36.39), (-1.36, 36.86), .12, .12, 7.06)
    for u in (-1, 0, 1):
        x, y = -1.66+u*.28, 36.63+u*.21
        carving(t, [(x, y, 7.06, .068), (x-.32, y+.44, 7.06, .022)], 4)
    carving(t, [(-.46, 32.37, 7.32, .11), (.45, 32.53, 7.35, .19), (1.38, 33.03, 7.33, .17),
                (1.68, 33.53, 7.32, .024)])
    flat(t, "carving", s.Polygon([(1, 33.22), (1.73, 33.58), (1.53, 32.93)]), 7.53)


# Deep reveals on three sides of the open stage. Paired outlying piers
# carry the short side entablatures independently of the higher arch.
t.box("ashlar", -5.92, 5.92, 27.95, 38.29, -5.68, 3.24, (0, 1))
for q in (-1, 1):
    x = q*4.36
    t.box("stone", x-1.62, x+1.62, 28, 38.17, 3.2, 6.12, (0, 1, 4))
    plaque(t, x, 32.89, .98, 3.66, 6.12)
    t.box("stone", x-1.77, x+1.77, 28, 28.37, 3.1, 6.29)
    t.cornice("carving", x-1.85, x+1.85, 37.41, 38.3, .46, 6.08)
    for k in (-1, 1):
        capital(t, x+1.54*k, 37.48, 6.24, .5)
    for d in (-1, 1):
        for k in (3.27, 5.49):
            a = q*8.04
            t.box("stone", a-.47, a+.47, 28.03, 37.45, d*k-.47, d*k+.47, (0, 1))
            for y0, y1, b in ((28.03, 28.32, .56), (36.47, 36.66, .5), (37.15, 37.48, .64)):
                t.box("carving", a-b, a+b, y0, y1, d*k-b, d*k+b, (0, 1, 4))
            if k > 5 and d > 0:
                capital(t, a, 37.32, 5.98, .51)
for w in tower[1:]:
    d = 5.68 if w is tower[2] else 5.92
    for x in (-4.99, -2.81, 2.81, 4.99):
        w.box("stone", x-.57, x+.57, 28.03, 37.53, d-.1, d+.46, (0, 1, 4))
        capital(w, x, 37.38, d+.46, .55)
    for x in (-1.41, 0, 1.41):
        pane(w, x, 29.01, 36.87, .59, d+.012, 6, 1)
    w.box("stone", -5.99, 5.99, 37.39, 38.28, d-.39, d+.47, (0, 4))
    if w is tower[2]:
        for x in (-4.46, 4.46):
            plaque(w, x, 40, .73, .54, 6.01)
        w.cornice("stone", -6.09, 6.09, 38.17, 38.54, .33, 5.95)
for w in (tower[1], tower[3]):
    w.box("stone", -6.03, 6.03, 37.38, 38.22, 5.55, 8.64, (4,))
    w.cornice("carving", -6.17, 6.17, 37.66, 38.38, .26, 8.59)
    w.box("stone", -5.9, 5.9, 38.22, 39.02, 5.69, 8.4, (0,))
    w.box("stone", -2.73, 2.73, 38.86, 39.86, 5.83, 8.36, (0, 4))
    w.cornice("stone", -2.86, 2.86, 39.76, 40.1, .29, 8.15)
    for x in (-5.1, 5.1):
        w.box("stone", x-.76, x+.76, 39, 39.38, 6.04, 8.14)
        w.lathe("carving", x, 7.21, [(.71, 39.38), (.49, 39.77), (.37, 40.44), (.55, 40.68), (.25, 40.8), (.05, 41.02)], 6)
    wreath(w, 0, 39.07, .76, 8.42)
    for q in (-1, 1):
        w.garland("carving", min(q*.57, q*2.44), max(q*.57, q*2.44), 39.33, .54, 8.41, .22, 5)

# Half dome and shell with a projecting archivolt.
arch = t.opening(0, 2.74, 27.99, 40.91, True, 16)
t.relief("stone", s.box(-6, 38.17, 6, 41.7).difference(arch), 3.21, 6.12, "holes")
t.box("stone", -6, 6, 38.14, 41.7, -6, 3.23, (0, 1))
t.box("ashlar", -2.78, 2.78, 38.14, 38.17, 3.19, 6.11, (1, 2, 4))
for q in (-1, 1):
    t.box("ashlar", q*2.65-.1, q*2.65+.1, 37.35, 38.17, 3.2, 6.06)
for q in (-1, 1):
    panel(tower[q], "stone", *sorted([q*-6.12, q*-3.23]), 38.17, 41.7, 6)
    plaque(t, q*4.46, 40, .73, .54, 6.13)
    for a in (.46, .86, 1.25):
        t.bump("carving", q*(3.25-.42*a), 40.98-a*.41, .22, 6.13, .2)
for r, depth in ((3.08, 6.23), (2.9, 6.33)):
    rim = t.opening(0, r, 37, 38.17+r, True, 16).difference(arch).intersection(s.box(-4, 38.17, 4, 42))
    t.relief("carving", rim, 6.12, depth)
t.bump("carving", 0, 41.05, .48, 6.29, .28, 8)
for q in (-1, 1):
    t.beam("carving", (q*.18, 41), (q*.8, 41.36), .19, .27, 6.44)


def shell(a):
    return [t.at(2.74*np.cos(k)*np.cos(a), 38.17+2.74*np.sin(k)*np.cos(a), 6.12-2.74*np.sin(a))
            for k in np.arange(17)*np.pi/16]


for j in range(4):
    u, v = shell(j*np.pi/8), shell((j+1)*np.pi/8)
    for k in range(16):
        m.add("ashlar", [[u[k], u[k+1], v[k]]])
        if j<3:
            m.add("ashlar", [[u[k+1], v[k+1], v[k]]])
for q in (-1, 1):
    t.box("stone", q*2.28-.26, q*2.28+.26, 28, 38.17, 3.2, 4.46)
    capital(t, q*2.28, 37.49, 4.51, .45)
    t.box("ashlar", q*2.28-.38, q*2.28+.38, 37.44, 38.17, 3.21, 5.23)
t.box("stone", -1.82, 1.82, 28.02, 31.49, 3, 6.98)
plaque(t, 0, 30.05, 1.21, 1.08, 6.98)
t.lathe("carving", 0, 6.24, [(1.32, 31.49), (1.03, 31.8), (.85, 32.18), (1, 32.24), (.92, 32.49), (.02, 32.49)], 12)
for q in (-1, 1):
    t.bump("stone", q*1.67, 28.72, .61, 6.82, .7, 7)
    t.bump("carving", q*1.72, 29.79, .26, 6.84, .38)
figure()

# Horse emerging from the west group and a reclining lion to the east.
for i, q in ((3, -1), (1, 1)):
    w = tower[i]
    carving(t, [(q*7.84, 28.15, 5.7, .88), (q*9.15, 28.34, 5.82, 1.01), (q*10.41, 28.66, 5.9, .64)])
    if q < 0:
        carving(t, [(-9.31, 28.45, 5.8, .65), (-9.81, 29.91, 5.95, .58), (-10.41, 30.57, 6.01, .41)])
        carving(t, [(-10.27, 30.38, 6.04, .45), (-10.72, 30.17, 6.18, .43), (-11.36, 29.57, 6.43, .23)])
        for d in (5.77, 6.32):
            carving(t, [(-10.2, 30.39, d, .17), (-10.43, 30.93, d, .025)], 4)
            carving(t, [(-9.84, 28.8, d, .3), (-11.11, 28.94, d, .19), (-11.6, 28.37, d, .13)], 5)
    else:
        carving(t, [(10.45, 28.13, 5.94, .47), (10.71, 29.02, 6, .71), (10.95, 29.54, 6, .48)])
        carving(t, [(10.62, 29.16, 6, .5), (11.36, 29.21, 6.11, .44), (11.82, 28.94, 6.15, .22)])
        for d in (5.78, 6.25):
            carving(t, [(9.4, 28.48, d, .32), (10.69, 28.09, d, .16), (11.32, 28.04, d, .22)], 5)
        for x in (10.28, 10.55, 10.85):
            carving(t, [(x, 28.55, 6.57, .082), (x+.08, 29.32, 6.52, .19), (x, 29.68, 6.14, .092)], 5)
    for x in (-1.68, 1.04):
        # One arm holds a ship's wheel, the other figure points out to sea.
        carving(w, [(x, 27.4, 9.28, .75), (x+.42, 29.25, 9.62, .55), (x, 30.09, 8.97, .77),
                    (x-.27, 31.68, 8.85, .56), (x-.1, 31.99, 8.91, .18)], 7)
        carving(w, [(x-.11, 31.78, 8.94, .2), (x-.1, 32.36, 9, .39), (x, 32.72, 8.92, .21)])
        carving(w, [(x-.65, 31.59, 8.88, .24), (x-.97, 30.69, 9.29, .19), (x-.24, 30.37, 9.58, .14)])
        if x < 0:
            carving(w, [(x+.22, 31.5, 8.86, .23), (x+.86, 32.15, 9.17, .19), (x+1.2, 33, 9.48, .12)])
        else:
            carving(w, [(x+.23, 31.5, 8.91, .22), (x+.94, 30.93, 9.45, .19), (x+.6, 30.2, 9.74, .12)])
            wheel = s.Point(x+.41, 30.22).buffer(.74, quad_segs=3)
            w.relief("stone", wheel.difference(wheel.buffer(-.11)), 9.67, 9.81)
            for a in range(3):
                u, v = .84*np.cos(a*np.pi/3), .84*np.sin(a*np.pi/3)
                w.beam("carving", (x+.41-u, 30.22-v), (x+.41+u, 30.22+v), .08, .13, 9.74)
            w.bump("carving", x+.41, 30.22, .18, 9.8)
            carving(w, [(x-.19, 27.36, 9.53, .42), (x-.67, 28.95, 10.04, .37), (x-.16, 29.61, 9.64, .51)])
        for k in (-.25, .17):
            carving(w, [(x+k, 27.51, 9.96, .09), (x+.44+k, 29.25, 10.04, .14), (x+k, 29.91, 9.6, .11)], 4)

course([(5.95, 41.7), (6.24, 41.7), (6.24, 41.93), (6.74, 42.09), (6.74, 42.33),
        (6.92, 42.48), (6.92, 42.73), (5.88, 42.73), (5.88, 43.14), (5.6, 43.35),
        (5.6, 44.97), (5.81, 45.13), (5.81, 45.33), (5.16, 45.33), (5.16, 46.05),
        (4.91, 46.18), (4.91, 46.46), (4.59, 46.46)])
for w in tower:
    plaque(w, 0, 44.15, 3.24, .5, 5.61, .084)
    for q in (-1, 1):
        x = q*4.52
        w.box("stone", x-1, x+1, 43.01, 45.2, 5.5, 5.83, (4,))
        disc(w, "ashlar", x, 44.22, .53, 5.85)
        w.bump("carving", x, 44.22, .4, 5.88, .22, 8)
        w.bump("stone", x, 44.22, .175, 6.06, .18)
        if w in (tower[0], tower[2]):
            w.box("stone", x-.74, x+.74, 45.3, 46.51, 3.78, 5.32, (0,))
            w.lathe("stone", x, 4.52, [(.61, 46.51), (.86, 46.78), (.86, 46.89), (.36, 46.89),
                                       (.32, 47.88), (.01, 48.13)], 5)
    slots = [s.box(x-.27, 46.82, x+.27, 48.93) for x in (-1.16, 0, 1.16)]
    w.relief("stone", s.box(-4.59, 46.46, 4.59, 49.13).difference(s.union_all(slots)), 3.95, 4.59, "holes")
    for x in (-1.16, 0, 1.16):
        pane(w, x, 46.82, 48.93, .27, 4, 2, 1)
    for x in (-1.74, -.58, .58, 1.74):
        w.box("stone", x-.22, x+.22, 46.71, 48.93, 4.57, 4.73, (0, 1, 4))
        w.bump("ashlar", x, 48.14, .27, 4.73, .25)
        w.box("carving", x-.29, x+.29, 48.4, 48.75, 4.59, 4.91, (1, 4))
    w.cornice("stone", -2.17, 2.17, 48.87, 49.44, .41, 4.59)
    for x in np.linspace(-3.3, 3.3, 5):
        shape = s.LineString([(x+u, 51.93-.34*(1-(u/.81)**2)) for u in np.linspace(-.81, .81, 5)])
        flat(w, "ashlar", shape.buffer(.087, cap_style="flat", join_style="mitre"), 4.14)
course([(4.59, 49.13), (4.74, 49.32), (4.74, 49.59), (4.45, 49.59), (4.45, 50.46),
        (4.09, 50.46), (4.09, 52.21), (4.18, 52.21), (4.18, 52.38), (3.63, 52.38),
        (3.63, 52.62), (2.84, 52.62), (2.84, 52.91), (2, 52.91), (2, 53.25),
        (1.21, 53.25), (1.21, 53.55), (.5, 53.55), (.5, 53.92)])
t.box("stone", -.5, .5, 53.77, 53.92, -.5, .5, (0, 2, 3, 4, 5))

# Street elevations. The wings step forward at the corners. Return the
# mouldings around the short lengths of masonry between the longer runs.
walls = [Front(m, a, b, a+np.array([a[1]-b[1], b[0]-a[0]])) for a, b in zip(outer, np.roll(outer, -1, axis=0))]
normals = np.array([w.out for w in walls])
mitres = normals + np.roll(normals, 1, axis=0)
mitres /= (mitres*normals).sum(axis=1)[:, None]
profile = [(0, 14.72), (.12, 14.72), (.12, 15.12), (.2, 15.24), (.2, 15.4), (.04, 15.4),
           (.04, 16.78), (.28, 16.87), (.28, 17.29), (.44, 17.39), (.44, 17.7), (.54, 17.81),
           (.54, 18), (0, 18), (0, 22.04), (.24, 22.21), (.24, 22.45), (0, 22.45),
           (0, 25.92), (.31, 26.12), (.31, 26.47), (-.36, 26.47)]


def corner(i, depth, h):
    x, y = outer[i] + depth*mitres[i]
    return (x, h, -y)


for j, w in enumerate(walls):
    if j == 18:
        continue
    for a, b in zip(profile, profile[1:]):
        if a == (0, 18):
            continue
        k = (j+1) % len(outer)
        u, v, r, z = corner(j, *a), corner(k, *a), corner(k, *b), corner(j, *b)
        m.add("stone", [[u, v, r], [u, r, z]])
    W = w.width
    secondary = j in (14, 22)
    count = {2: 13, 7: 13, 12: 7, 24: 7}.get(j, 3 if W>8 else 0)
    xs = [(i+.5)*W/count for i in range(count)]
    holes = []
    for x in xs if not secondary else ():
        # Continuous black frames in deep stone reveals.
        for y0, y1, half in ((.84, 5.29, .96), (6.86, 10.59, 1.03), (11.86, 14.29, .98)):
            holes.append(s.box(x-half, y0, x+half, y1))
            pane(w, x, y0, y1, half, -.29, 3 if y0<11 else 2)
        w.box("carving", x-1.27, x+1.27, 10.68, 10.99, -.01, .29, (4,))
        w.box("stone", x-1.16, x+1.16, 6.54, 6.86, -.01, .24, (4,))
        panel(w, "ashlar", x-1.07, x+1.07, 11.09, 11.55, .024)
        panel(w, "stone", x-.99, x+.99, 11.15, 11.49, .045)
    if secondary:
        x = W/2
        holes.append(s.box(x-2.64, .24, x+2.64, 14.62))
        w.reveal("ashlar", holes[0], -2.14)
        panel(w, "stone", x-2.64, x+2.64, .24, 14.62, -2.11)
        for q in (-1, 1):
            column(w, x+q*1.69, -1.04, .41, 14.63, .69)
        for y0, y1 in ((6.82, 10.68), (11.8, 14.42)):
            pane(w, x, y0, y1, 1.23, -2.08, 5, 4)
            w.cornice("stone", x-1.57, x+1.57, y0-.46, y0, .47, -2.1)
        gate(w, x, .3, 4.63, 1.07, -.36, 2)
        w.relief("stone", s.box(x-1.76, .24, x+1.76, 5.98).difference(s.box(x-1.07, .24, x+1.07, 4.63)), -2.14, -.1)
        w.surround("carving", s.box(x-1.07, .24, x+1.07, 4.63), .16, -.1, .04, False)
        w.cornice("stone", x-1.92, x+1.92, 5.64, 6.25, .24, -.1)
        w.bump("carving", x, 6.58, .41, -.23, .37, 8)
        petals = s.Point(x, 6.58).buffer(.62, quad_segs=4)
        w.relief("stone", petals.difference(petals.buffer(-.12)), -.49, -.12)
        for c in (x-.94, x+.94):
            w.bump("carving", c, 6.37, .31, -.28, .37, 6)
            w.box("stone", c-.53, c+.53, 6.18, 6.36, -.51, -.17, (0, 4))
        for c in np.linspace(x-1.81, x+1.81, 24):
            panel(w, "ashlar", c-.038, c+.038, 5.89, 6.12, .129)
        for q in (-1, 1):
            c = x+1.49*q
            w.box("carving", c-.15, c+.15, 4.99, 5.92, -.16, .135, (4,))
            w.garland("stone", c-.39, c+.39, 5.26, .21, -.05, .098, 5)
        plaque(w, x, 20.99, 2.24, .78, .02)
        wreath(w, x, 22.04, .95, .15)
        w.garland("carving", x-2.12, x+2.12, 21.67, 1.91, .13, .21, 15)
        for q in (-1, 1):
            w.bump("carving", x+1.97*q, 21.89, .34, .07, .57)
            w.beam("stone", (x+q, 22.04), (x+q*2.63, 22.6), .26, .36, .19)
    w.relief("stone", s.box(0, DEEP, W, 14.72).difference(s.union_all(holes)), -.33, 0, "none" if secondary else "holes")
    if count:
        if not secondary:
            for x in np.linspace(.26, W-.26, count+1):
                h = .23 if x < .3 or x > W-.3 else .47
                w.box("stone", x-h, x+h, 6.22, 14.07, 0, .32, (0, 1, 4))
                w.box("carving", x-h-.08, x+h+.08, 14.07, 14.72, 0, .41, (0, 1, 4))
                disc(w, "ashlar", x, 14.35, h*.51, .43, 1)
            w.sweep("carving", [(0, 5.81), (.12, 5.89), (.12, 6.05), (.43, 6.17), (.43, 6.35), (0, 6.35)], 0, W)
        spans = [(0, W/2-2.64), (W/2+2.64, W)] if secondary else list(zip([0]+[x+.96 for x in xs], [x-.96 for x in xs]+[W]))
        for a, b in spans:
            for y in np.arange(.42, 14.59 if secondary else 5.85, .54):
                panel(w, "ashlar", a, b, y, y+.048, .013)
        w.sweep("stone", [(0, .19), (.11, .19), (.11, .56), (0, .65)], 0, W)
    small = [] if secondary else [s.box(x-.74, 18.92, x+.74, 21.22) for x in xs]
    w.relief("stone", s.box(0, 18, W, 22.04).difference(s.union_all(small)), -.23, 0, "holes")
    for p in small:
        pane(w, p.centroid.x, 18.92, 21.22, .74, -.21, 2)

# The attic returns behind the open roof terrace at either end.
for q in (-1, 1):
    a, b = sorted([q*12.8, q*f.width])
    f.box("stone", a, b, 18, 26.47, -5.51, -1.65, (0, 4))
    x = q*15.37
    f.box("stone", x-.34, x+.34, 14.67, 26.46, -4.72, -.04, (0, 4))
    f.box("stone", x-.36, x+.36, 25.99, 26.47, -4.73, .12, (4,))
    f.cornice("stone", a, b, 25.94, 26.47, .24, -1.65)
    f.box("stone", a, b, 18.01, 20.18, -1.7, -.4, (0, 2, 4))

# OSM includes a diagonal arm across the court. It stops at the rotunda
# roof, well below the high ring of flats. Keep the original walls below.
inner = court[[0, 1, 2, 3, 4, 5, 6, 10, 11, 12, 13, 14]]
for j, (a, b) in enumerate(zip(court, np.roll(court, -1, axis=0))):
    w = Front(m, a, b, a+np.array([a[1]-b[1], b[0]-a[0]]))
    h = 16.61 if 6 <= j < 10 else 26.47
    panel(w, "stone", 0, w.width, DEEP, h, 0)
    if w.width > 4:
        for x in np.arange(1.95, w.width-1, 3.55):
            for y in np.arange(2, h-2.63, 4.55):
                panel(w, "glass", x-.95, x+.95, y, y+2.62, .03)


def deck(name, polygon, height):
    for tri in s.get_parts(s.constrained_delaunay_triangles(polygon)):
        m.add(name, [[(x, height, -y) for x, y in list(s.geometry.polygon.orient(tri).exterior.coords)[:3]]])


deck("lead", s.Polygon(inner).difference(s.Polygon(court)), 16.61)
a, b = court[6], court[10]
back = Front(m, a, b, a+np.array([a[1]-b[1], b[0]-a[0]]))
panel(back, "stone", 0, back.width, 16.61, 26.47, 0)
terrace = [centre+f.along*x+f.out*d for x, d in ((-15.6, -1.64), (-12.8, -1.64), (-12.8, -5.17),
                                               (12.8, -5.17), (12.8, -1.64), (15.6, -1.64))]
deck("lead", s.Polygon([*outer[:19], *terrace, *outer[19:]], [inner]).buffer(0), 26.455)

# The levels on the DSM rise from 40 m OD around the perimeter to 50 m
# on the north-west shoulder, falling back to 45 m behind the tower.
def roof_ring(rows):
    return np.array([(.993*x-.12*y, h, -.12*x-.993*y) for x, y, h in rows])


def strip(a, b, name):
    for u, v, r, z in zip(a, np.roll(a, -1, axis=0), np.roll(b, -1, axis=0), b):
        m.add(name, [[u, v, r], [u, r, z]])


edge = roof_ring([(-30, -29, 29.8), (1, -29, 29.6), (30, 0, 29.4), (30, 30, 29.7), (-30, 30, 29.7)])
eaves = roof_ring([(-27, -27.9, 33.35), (1, -27.9, 32.1), (28, -.9, 32.2), (28, 27, 33.8), (-27, 27, 34)])
ridge = roof_ring([(-22, -24, 34.41), (-3, -24, 33.18), (23, 2, 33.68), (23, 22, 35.15), (-19, 22, 36.53)])
lip = roof_ring([(-19.5, -21, 34.6), (-2, -21, 33.55), (20, 1, 32.11), (20, 19.7, 34.86), (-19.5, 19.7, 36.61)])
for top, bottom in ((edge, 26.42), (eaves, 29.56)):
    low = top.copy()
    low[:, 1] = bottom if top is edge else edge[:, 1]-.06
    strip(low, top, "copper")
    for i, (a, b) in enumerate(zip(low, np.roll(low, -1, axis=0))):
        w = Front(m, a[[0, 2]]*[1, -1], b[[0, 2]]*[1, -1], (0, 0))
        n = round(w.width/2.05)
        for k in range(n):
            h = top[i, 1]+(top[(i+1)%5, 1]-top[i, 1])*(k+.5)/n
            panel(w, "glass" if k%5 in (1, 2, 3) else "lead", k*w.width/n, (k+1)*w.width/n-.055,
                  bottom+.29, h-.24, .018)
            if k%5 in (0, 4):
                panel(w, "copper", k*w.width/n+.018, (k+1)*w.width/n-.089, bottom+.32, h-.26, .032)
sill = eaves.copy()
sill[:, 1] = edge[:, 1]
strip(edge, sill, "lead")

low = lip.copy()
low[:, 1] = 26.41
strip(lip, low, "copper")
deck("lead", s.Polygon(inner).difference(s.Polygon(low[:, [0, 2]]*[1, -1])), 26.43)
for a, b in zip(low, np.roll(low, -1, axis=0)):
    w = Front(m, a[[0, 2]]*[1, -1], b[[0, 2]]*[1, -1], a[[0, 2]]*[2, -2])
    for x in np.arange(1.5, w.width-.8, 2.67):
        panel(w, "glass", x-.87, x+.87, 27.03, 29.3, .034)
        panel(w, "glass", x-.87, x+.87, 30.26, 32, .034)
for i in range(5):
    for u in np.linspace(0, 1, 13, endpoint=False):
        # Break each slope into narrow panels so the standing seams follow the curved surface.
        a, b, c = ([(1-v)*r[i]+v*r[(i+1)%5] for r in (eaves, ridge, lip)]
                   for v in (u, u+.0018, u+1/13))
        for j in (0, 1):
            for left, right, finish in ((a, b, "copper"), (b, c, "lead")):
                m.add(finish, [[left[j], right[j], right[j+1]], [left[j], right[j+1], left[j+1]]])

# No photographs inside the court. The DSM gives a smooth, almost flat
# circular roof about 18 m across at 31 m OD, inside a lower annulus.
drum = Front(m, (0, -1.6), (1, -1.6), (0, 0))
drum.lathe("lead", 0, 0, [(.1, 6.13), (10.9, 6.13), (10.9, 6.71), (8.87, 6.71)], 32)
drum.lathe("glass", 0, 0, [(8.87, 6.71), (8.87, 17.31)], 32)
drum.lathe("copper", 0, 0, [(9, 17.25), (9, 17.61), (8.6, 17.61), (8.6, 17.52)], 32)
deck("lead", s.Point(0, -1.6).buffer(8.62, quad_segs=8), 17.52)

m.save(Path(__file__).with_suffix(".glb"))
