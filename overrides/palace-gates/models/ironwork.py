"""The palace gates. Plan coordinates are metres from E529000 N179000, heights above OD.
Work in one frame per stretch, then move the finished mesh to its entry's origin.
"""

from pathlib import Path

import numpy as np
from kit import Front, Model

PALETTE = {"iron": (0x20232a, .32, .46), "gold": (0xffcc58, .38, .32), "bronze": (0x47554f, .45, .55),
           "stone": (0xd9cfc0, 0, .84), "carving": (0xe7decf, 0, .79), "course": (0xb3a99b, 0, .84),
           "pane": (0x99acb3, .36, .19)}


def frame(m, centre, along):
    a = np.array(centre)
    return Front(m, a, a + along, a + [-along[1], along[0]])


def save(m, script, origin, level):
    for parts in m.tris.values():
        for p in parts:
            p -= [origin[0], level, -origin[1]]
    m.save(Path(script).with_suffix(".glb"))


def foil(f, colour, points, d=0):
    """A two-sided flat strip or convex ornament, for the fine ironwork."""
    p = f.map(points, d)
    t = np.stack([np.tile(p[0], (len(p) - 2, 1)), p[1:-1], p[2:]], 1)
    f.m.add(colour, np.concatenate([t, t[:, ::-1]]))


def ribbon(f, colour, points, width, d=0):
    """Follow a curve with mitred joints."""
    p = np.array(points)
    v = np.diff(p, axis=0)
    v = v[:, ::-1] * [-1, 1] / np.linalg.norm(v, axis=1)[:, None]
    n = np.vstack([v[0], (v[1:] + v[:-1]) / 2, v[-1]]) * width / 2
    for a, b, u, w in zip(p, p[1:], n, n[1:]):
        foil(f, colour, [a-u, b-w, b+w, a+u], d)


def spear(f, x, y, r=.069, h=.29, ornate=False):
    foil(f, "gold", [(x, y), (x+r, y+.39*h), (x, y+h), (x-r, y+.39*h)], .004)
    if ornate:
        for q in (-1, 1):
            foil(f, "gold", [(x, y+.14*h), (x+q*r*1.8, y+.44*h), (x+q*r, y+.61*h)], .008)


def lantern(f, x, y, d=0):
    f.lathe("iron", x, d, [(.14, y), (.186, y+.07), (.17, y+.11)], 5)
    f.lathe("pane", x, d, [(.16, y+.11), (.275, y+.71)], 5)
    for a in np.arange(5)*2*np.pi/5:
        c, s = np.cos(a), np.sin(a)
        a, b = f.at(x+.166*c, y+.08, d+.166*s), f.at(x+.28*c, y+.73, d+.28*s)
        v = f.at(-.023*s, 0, .023*c)-f.at(0, 0, 0)
        strip = np.array([[a-v, a+v, b+v], [a-v, b+v, b-v]])
        f.m.add("iron", np.concatenate([strip, strip[:, ::-1]]))
    f.lathe("iron", x, d, [(.29, y+.69), (.325, y+.77), (.235, y+.82), (.075, y+1.02)], 5)
    f.lathe("gold", x, d, [(.075, y+1.015), (.03, y+1.14)], 5)


def lamps(f, x, y, cluster):
    f.lathe("iron", x, 0, [(.29, y), (.17, y+.19), (.235, y+.34), (.088, y+.54), (.066, y+1.67)], 7)
    lantern(f, x, y+1.66)
    if cluster:
        for a, b in ((.74, 0), (-.74, 0), (0, .74), (0, -.74)):
            f.m.beam("iron", f.at(x, y+1.27, 0), f.at(x+a, y+1.48, b), .095, .09,
                     f.normal if a else [f.along[0], 0, -f.along[1]])
            lantern(f, x+a, y+.89, b)


def courses(f, x, y, rows):
    for colour, w, bottom, top in rows:
        f.box(colour, x-w, x+w, y+bottom, y+top, -w, w)


def pier(f, x, y, h, centre):
    """Moulded plinth, framed panel, carving and broken arched cornice."""
    courses(f, x, y, [("course", 1.06, -4, .38), ("stone", 1, .38, .71), ("carving", 1.035, .71, .83),
                      ("stone", .9, .83, h-1.64), ("carving", .967, h-1.64, h-1.51),
                      ("stone", .94, h-1.51, h-.98), ("course", 1.06, h-.98, h-.83),
                      ("carving", 1.2, h-.83, h-.66), ("stone", .8, h-.66, h-.32)])
    for q in (-1, 1):
        for a in (-.737, .737):
            f.box("carving", x+a-.065, x+a+.065, y+.83, y+h-1.64, q*.89, q*.977, (0, 1))
        f.box("carving", x-.68, x+.68, y+.92, y+1.025, q*.896, q*.957)
    top = y+h
    if centre:
        for a, b in zip(np.linspace(-.76, .76, 7)[:-1], np.linspace(-.76, .76, 7)[1:]):
            f.beam("carving", (x+a, top-.76+.36*(1-(a/.76)**2)), (x+b, top-.76+.36*(1-(b/.76)**2)), .19, 2.5, 0)
    for q in (-1, 1):
        f.bump("carving", x+.43*q, top-.17, .34, .61, .24, 7)
        f.bump("stone", x+.43*q, top-.16, .17, .8, .1)
        f.beam("carving", (x+.47*q, top-2.06), (x, top-3.04), .158, .15, .964)
        for k in range(4):
            f.bump("carving", x+q*(.42-.102*k), top-2.13-.245*k, .14, 1, .115)
    f.bump("carving", x, top-2.16, .34, .915, .185, 7)
    f.bump("stone", x, top-1.6, .32, .97, .19, 7)
    f.box("carving", x-.43, x+.43, top-1.85, top-1.73, .92, 1.18)
    f.box("carving", x-.394, x+.394, top-.32, top+.14, -.41, .41)
    lamps(f, x, top+.14, True)


def crest(f, x, y, size):
    """Plain shield in a wreath, a crown and fans of gilded leaves."""
    def plate(colour, coords, d):
        foil(f, colour, [(x+a*size, y+b*size) for a, b in coords], d)
    plate("bronze", [(-.51, .33), (0, .56), (.51, .33), (.45, -.33), (0, -.67), (-.45, -.33)], .08)
    plate("gold", [(-.29, .29), (.29, .29), (.24, -.19), (0, -.42), (-.24, -.19)], .1)
    plate("gold", [(-.34, .67), (-.24, .37), (.24, .37), (.34, .67), (0, .79)], .105)
    for q in (-1, 1):
        for k in range(8):
            a = k/7
            b = .68*np.sin(1.73*a)
            c = -.76+1.15*a*a
            plate("gold", [(q*b, c), (q*(b+.14), c+.015), (q*(b+.33-.18*a), c+.06+.38*a)], .117)
        ribbon(f, "gold", [(x+q*size*a, y+size*b) for a,b in [(0, -.77), (.5, -.61), (.7, -.27), (.72, .34)]], .068, .11)
    f.bump("gold", x, y-.75*size, .14*size, .084)


def leaf(f, y, width, h, rise, pitch=.17):
    """One leaf, from hinge to meeting stile. The two halves form a shallow ogee."""
    def arch(t):
        return y+h+rise*(.5-.5*np.cos(np.pi*t))
    for x in (.055, width-.055):
        f.box("iron", x-.055, x+.055, y+.09, arch(x/width), -.07, .07)
    n = round(width/pitch)
    for k in range(1, n):
        x = k*width/n
        f.box("iron", x-.023, x+.023, y+.1, arch(k/n), -.024, .024, (0, 1))
        spear(f, x, arch(k/n), .06, .37, True)
        ribbon(f, "iron", [(x-.5*width/n, y+.13), (x-.5*width/n, y+1.27)], .037)
    for z in (.14, .66, 1.08, 2.54, 2.78):
        f.box("iron", 0, width, y+z-.038, y+z+.038, -.053, .053)
    for z in (0, -.32, -.63):
        pts = [(a*width, arch(a)+z) for a in np.linspace(0, 1, 9)]
        ribbon(f, "iron", pts, .102 if not z else .066, .031)
    for a in np.arange(.5,n)/n:
        x, v = a*width, arch(a)-.16
        ribbon(f, "iron", [(x-.085, v), (x, v-.13), (x+.085, v)], .046, .034)
    crest(f, width*.52, y+3.54, min(1.1, width*.33))


def gateway(script, origin, centre, axis, main=False):
    m = Model(PALETTE)
    f = frame(m, centre, axis)
    y, w, h = (5.97, 3.54, 7.96) if main else (5.96, 3.03, 6.72)
    for q in (-1, 1):
        pier(f, q*(w+.91), y, h, main)
        # Fold the leaves into the forecourt, just past a right angle.
        hinge = centre + q*f.along*w
        leaf(frame(m, hinge, -f.out+.09*q*f.along), y, w, 4.67 if main else 4.31, 1.18 if main else .86)
        end = w+4.27
        x = q*end
        courses(f, x, y, [("course", .77, -4, .44), ("stone", .65, .44, 3.85),
                          ("carving", .72, 3.85, 4), ("stone", .68, 4, 4.55),
                          ("course", .79, 4.55, 4.67), ("carving", .89, 4.67, 4.84)])
        if main:
            lamps(f, x, y+4.84, False)
        else:
            f.lathe("stone", x, 0, [(.62, y+4.84), (.51, y+5.1), (.32, y+5.23), (.42, y+5.86),
                                     (.235, y+6.37), (.03, y+6.44)], 7)
            f.bump("carving", x, y+6.23, .285, .19, .36, 7)
        for k in range(6):
            f.bump("carving", x+.09*(-1)**k, y+3.61-.211*k, .18-.012*k, .65, .13)
        # Smaller closed pedestrian wicket either side of the carriage gate.
        a, b = w+1.78, end-.63
        for k in range(11):
            t = (k+.5)/11
            z = y+3.47+1.25*(1-t)**2
            c = q*(a+(b-a)*t)
            ribbon(f, "iron", [(c, y+.13), (c, z)], .058)
            spear(f, c, z, .063, .32, True)
        for z in (.16, .83, 2.56, 2.84):
            f.box("iron", q*a, q*b, y+z, y+z+.064, -.051, .051)
        for z in (3.24, 3.47):
            ribbon(f, "iron", [(q*(a+(b-a)*t), y+z+1.25*(1-t)**2) for t in np.linspace(0, 1, 7)], .075, .034)
    save(m, script, origin, 6.32)


def finial(f, y):
    courses(f, 0, y, [("course", .78, -4, .42), ("stone", .66, .42, 4.25),
                      ("carving", .74, 4.25, 4.37), ("course", .81, 4.37, 4.53),
                      ("carving", .87, 4.53, 4.68)])
    f.lathe("stone", 0, 0, [(.35, y+4.68), (.51, y+5.06), (.43, y+5.37), (.17, y+5.49),
                           (.21, y+5.59), (.035, y+5.81)], 6)
    f.bump("carving", 0, y+3.59, .39, .66, .13, 6)
    f.box("carving", -.41, .41, y+3.92, y+4.04, .653, .81)


def fence(m, points, pitch, height=3.69):
    """Sloping stone coping and four rails. A heavier standard every twelve pickets."""
    for (e, n, y), (u, v, z) in zip(points, points[1:]):
        f = frame(m, (e, n), (u-e, v-n))
        w = f.length
        for name, bottom, top, r in [("course", -4, .31, .214), ("stone", .31, .445, .246),
                                     ("iron", .55, .62, .052), ("iron", 1.24, 1.29, .043),
                                     ("iron", height-.34, height-.28, .053), ("iron", height-.058, height, .065)]:
            m.hexa(name, [f.at(x, a+h, d) for h in (bottom, top) for x, a, d in
                          ((0, y, r), (w, z, r), (w, z, -r), (0, y, -r))], (0, 3, 5) if bottom == -4 else (3, 5))
        count = round(w/pitch)
        for i in range(count):
            t = (i+.5)/count
            x, a = t*w, y*(1-t)+z*t
            heavy = i%12 == 6
            if heavy:
                f.box("iron", x-.058, x+.058, a+.44, a+height+.04, -.06, .06, (0,))
            else:
                ribbon(f, "iron", [(x, a+.44), (x, a+height)], .057)
            if heavy:
                spear(f, x, a+height-.015, .105, .44, True)
            else:
                foil(f, "gold", [(x-.079, a+height), (x+.079, a+height), (x, a+height+.32)])


def return_gate(m, a, b):
    f = frame(m, a[:2], np.subtract(b[:2], a[:2]))
    for x, y in ((0, a[2]), (f.length, b[2])):
        courses(f, x, y, [("course", .55, -4, .39), ("stone", .48, .39, 3.92), ("carving", .62, 3.92, 4.16)])
        f.lathe("stone", x, 0, [(.24, y+4.16), (.38, y+4.53), (.05, y+4.89)], 6)
    w = f.length-.96
    for h in (.16, .94, 2.53):
        f.box("iron", .48, w+.48, a[2]+h, a[2]+h+.076, -.055, .055)
    for k in range(23):
        x = .48+k*w/22
        z = a[2]+3.72+.49*np.sin(k*np.pi/22)
        ribbon(f, "iron", [(x, a[2]+.16), (x, z)], .06 if k != 11 else .13)
        spear(f, x, z)
    for h in (3.48, 3.72):
        ribbon(f, "iron", [(.48+t*w, a[2]+h+.49*np.sin(t*np.pi)) for t in np.linspace(0, 1, 9)], .077, .037)
