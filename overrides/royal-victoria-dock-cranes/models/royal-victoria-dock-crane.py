"""Stothert and Pitt dock crane with a tubular portal, 12 of the 14 at the Royal Victoria Dock. The front is the jib's side.
The sizes come from cameras fitted to photos 01 to 05, 08 and 11, with the mapped houses behind as the scale.
The jib stands at 82 degrees and points straight at the water in every photo, so portal and house share one turn."""

from pathlib import Path

import numpy as np
from crane import STEEL, Crane, mix

OUT = Path(__file__).parent
B, G = 2.55, 2.03                          # half the wheelbase along the quay, half the gauge of the rails
KNEE, COLLAR = 5.15, 12.25                 # heights where the legs bend and where they meet
F1, F6 = (2.0, 3.42, 21.4), (.5, 5.36, 40.0)      # front chord of the jib at its lowest and highest frame
B1, B6 = (2.0, 1.38, 21.65), (.5, 4.85, 40.1)     # back chord
END, HUB = (2.0, 3.0, 17.75), (2.0, .55, 18.2)    # front end and pivot of the side beam
CORNERS = [(x, y) for x in (-1, 1) for y in (-1, 1)]
flip = lambda p: (-p[0], *p[1:])


def body(m, far=False):
    """The parts that both files share: house, ballast and counterweights."""
    notch = [(-1.55, 13.85), (-1.05, 13.85), (-1.05, 17.35)]
    if far:
        m.side("steel", [(-2.9, 13.15), (-1.95, 13.15), *notch, (-2.9, 17.1)], -1.5, 1.5)
    else:
        curve = [(-1.5, -2.55), (-.8, -2.95), (0, -3.05), (.8, -2.95), (1.5, -2.55)]
        m.plan("steel", [*curve, (1.5, -1.9), (-1.5, -1.9)], 13.15, 17.1)
        m.side("steel", [(-1.95, 13.15), *notch, (-1.95, 17.18)], -1.5, 1.5)
    front = [(1.6, 1.75), (-1.6, 1.75)] if far else [(1.6, 1.15), (1.15, 1.75), (-1.15, 1.75), (-1.6, 1.15)]
    m.plan("steel", [(-1.6, -1.1), (1.6, -1.1), *front], 13.8, 17.0)
    if not far:
        m.solid("steel", [(x, y, 17.0) for x, y in [(-1.6, -1.1), (1.6, -1.1), *front]],
                [(x * .87, y if y < 0 else y - .25, 17.45) for x, y in [(-1.6, -1.1), (1.6, -1.1), *front]])
    m.box("steel", -1.5, 1.5, -1.15, .95, 16.9 if far else 17.4, 18.05)
    for x in (-1, 1):
        a, b = sorted((1.68 * x, 2.36 * x))
        m.side("steel", [(-.35, 15.25), (1.6, 13.7), (1.1, 12.85), (-.85, 14.4)], a, b)
    # The cab has a pointed front and gets narrower towards its floor.
    top = [(1.15, 1.7, 16.4), (1.15, 2.05, 16.4), (.78, 2.47, 16.4), (0, 2.75, 16.4),
           (-.78, 2.47, 16.4), (-1.15, 2.05, 16.4), (-1.15, 1.7, 16.4)]
    if far:
        top = [q for q in top if q[1] in (1.7, 2.47)]
    low = [(x * .74, 1.7 + (y - 1.7) * .85, 14.15) for x, y, _ in top]
    m.solid("steel", low, top)
    if far:
        return
    m.solid("steel", [(x * .7, 1.7 + (y - 1.7) * .55, 13.6) for x, y, _ in low], low)
    return low, top


def saddle(m):
    """Four wide arms from the middle to the legs, with an arch on every side."""
    steps = np.linspace(0, 1, 6)
    rise = lambda u: 4.5 - .95 * (1 - np.sqrt(1 - .92 * u ** 2)) / (1 - np.sqrt(.08))
    for sx, sy in CORNERS:
        for notch, reach in (((0, 1.55 * sy), (B - .3, G)), ((1.35 * sx, 0), (B, G - .3))):
            leg = np.array(reach) * (sx, sy)
            t, tip = [], np.array((B * sx, G * sy))
            for u, v in zip(steps, steps[1:]):
                q = [np.array(notch) + (leg - notch) * k for k in (u, v)]
                o = [tip * k for k in (u, v)]
                p = lambda xy, h: (xy[0], h, -xy[1])
                a, b, c, d = p(o[0], rise(u)), p(o[1], rise(v)), p(q[1], rise(v)), p(q[0], rise(u))
                A, D_, C, D = p(o[0], 5.35), p(o[1], 5.35), p(q[1], 5.35), p(q[0], 5.35)
                t += [[a, c, b], [a, d, c], [A, D_, C], [A, C, D], [d, C, c], [d, D, C]]
            t = np.array(t)
            t = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6]
            if (sx * sy > 0) != (notch[0] == 0):
                t = t[:, ::-1]
            m.add("steel", t)


def portal(m):
    for x, y in CORNERS:
        # Each foot has two wheels in a steel body, with the ends of the axles outside.
        e, n = x * B, y * G
        foot = [(-.98, .2), (-.5, .08), (.5, .08), (.98, .22), (.98, .7), (.45, .78), (-.45, .66), (-.98, .74)]
        ring = lambda w: [(e + a * x, n + w, h) for a, h in foot]
        m.solid("steel", ring(-.27), ring(.27))
        for a in (-.6, .6):
            m.box("dark", e + a - .24, e + a + .24, n - .1, n + .1, -.02, .3)
        m.footing(e, n)
        for a, h in ((-.72, .5), (-.42, .25), (.08, .38), (.55, .33)):
            m.tube("steel", (e + a * x, n - .33, h), (e + a * x, n + .33, h), .085, n=6)
        m.box("dark", e - .16, e + .16, n - .22, n + .22, .6, .85)
        m.box("steel", e - .43, e + .43, n - .43, n + .43, .8, .97)
        ring = lambda cx, cy, h, r=.35: [(cx + r * np.cos(t), cy + r * np.sin(t), h) for t in np.arange(12) * np.pi / 6]
        m.solid("steel", ring(e, n, .97), ring(e, n, KNEE))
        m.solid("steel", ring(e, n, KNEE), ring(.95 * x, .76 * y, COLLAR + .1))
    saddle(m)
    m.tube("steel", (0, 0, 5.3), (0, 0, COLLAR + .1), .7, n=16)
    m.tube("steel", (0, 0, 7.3), (0, 0, 7.42), .75, n=16)
    m.tube("steel", (0, 0, COLLAR), (0, 0, 13.0), 1.52, n=20)
    m.tube("dark", (0, 0, 12.9), (0, 0, 13.85), 1.35, n=16)
    # A door in the column and a guarded step on both sides along the quay.
    m.box("steel", .55, .82, -.36, .36, 5.4, 7.25)
    for x in (-1, 1):
        a, b = sorted((.5 * x, 1.4 * x))
        m.box("steel", a, b, -.75, .75, 5.36, 5.44)
        posts = [(.75 * x, -.95), (1.42 * x, -.7), (1.42 * x, .7), (.75 * x, .95)]
        for h in (5.95, 6.45):
            m.path("steel", [(*q, h) for q in posts], .05)
        for q in posts:
            m.tube("steel", (*q, 5.3), (*q, 6.5), .05)


def jib(m):
    f = lambda t: mix(F1, F6, t)
    b = lambda t: mix(B1, B6, t)
    levels = [(h - 21.4) / 18.6 for h in (21.4, 24.95, 28.8, 32.8, 36.45, 40.0)]
    for side in (lambda p: p, flip):
        for chord in (f, b):
            m.tube("steel", side(chord(0)), side(chord(levels[3])), .1)
            m.tube("steel", side(chord(levels[3])), side(chord(1.2)), .08)
        # Below the first frame the front chord runs to the end of the side beam.
        mid = mix(B1, END, .5)
        m.tube("steel", side(F1), side(END), .11)
        m.tube("steel", side(B1), side(END), .1)
        m.tube("steel", side(B1), side((2.0, .75, 18.3)), .1)
        m.tube("steel", side(mid), side((2.0, 1.1, 18.2)), .08)
        beam = [(.1, 18.0), (3.0, 17.5), (3.12, 17.72), (3.05, 18.0), (.1, 18.5)]
        m.side("steel", beam, *sorted((side((1.88, 0, 0))[0], side((2.12, 0, 0))[0])))
        m.disc("steel", side(HUB)[0], HUB[1], 18.22, .2, .17, 8)
        # Two struts carry the counterweight.
        m.tube("steel", side(END), side((2.02, 1.55, 13.7)), .09)
        m.tube("steel", side((2.0, 2.75, 17.6)), side((2.02, -.45, 14.85)), .09)
        for t in levels:
            m.tube("steel", side(f(t)), side(b(t)), .075)
    for k, t in enumerate(levels):
        if k == 0:
            for p in (f(t), b(t)):
                m.tube("steel", p, flip(p), .13)
        else:
            m.tube("steel", f(t), flip(b(t)), .065)
            m.tube("steel", flip(f(t)), b(t), .065)
    m.tube("steel", mix(B1, END, .5), flip(mix(B1, END, .5)), .19, n=8)
    m.tube("steel", (-1.9, .9, 18.22), (1.9, .9, 18.22), .17, n=8)
    head = lambda t, w: [(w, *f(t)[1:]), (-w, *f(t)[1:]), (-w, *b(t)[1:]), (w, *b(t)[1:])]
    m.solid("steel", head(1.13, .4), head(1.235, .24))
    m.disc("steel", 0, 5.78, 44.8, .43, .2, 12)


def frame(m):
    """The A-frame on the house, with its sheaves, platforms and ladder."""
    top, foot = 25.2, 17.95
    front = lambda x, h: (x * np.interp(h, (foot, top), (1.42, .36)), np.interp(h, (foot, top), (.5, 1.2)), h)
    back = lambda x, h: (x * np.interp(h, (foot, top), (1.42, .36)), np.interp(h, (foot, top), (-1.1, .85)), h)
    for x in (-1, 1):
        for leg in (front, back):
            m.tube("steel", leg(x, foot), leg(x, top), .1)
        m.tube("steel", front(x, 19.0), back(x, 19.0), .07)
        m.disc("steel", x * 1.42, -1.15, 18.15, .16, .12, 8)
    for h in (19.0, 21.0):
        for leg in (front, back):
            m.tube("steel", leg(-1, h), leg(1, h), .09)
    m.box("steel", -1.05, 1.05, -.2, 1.15, 21.2, 21.42)
    m.path("steel", [(-1.0, .2, 22.5), (-1.0, -.45, 22.5), (1.0, -.45, 22.5), (1.0, .2, 22.5)], .05)
    for x in (-1, 1):
        m.tube("steel", (x, -.45, 21.45), (x, -.45, 22.55), .05)
        m.tube("steel", (x, .2, 21.6), (x, .2, 22.55), .05)
    m.path("steel", [(-1.35, .3, 18.9), (-1.35, -1.05, 18.9), (1.35, -1.05, 18.9), (1.35, .3, 18.9)], .05)
    for x in (-1.35, 0, 1.35):
        m.tube("steel", (x, -1.05, 18.0), (x, -1.05, 18.95), .05)
    # The rod that luffs the jib.
    m.tube("steel", (0, -1.0, 22.9), (0, 1.0, 21.0), .09)
    m.tube("steel", (0, .9, 21.1), (0, 2.1, 19.75), .12, n=6)
    m.box("dark", -.35, .35, .3, 1.1, 20.75, 21.35)
    m.box("dark", -.36, .36, .8, 1.75, 24.45, 25.5)
    m.box("steel", -1.0, 1.0, .75, 1.85, 25.5, 25.62)
    for x in (-.2, .2):
        m.disc("dark", x, 1.72, 25.4, .55, .14, 12)
    for x in (-1, 1):
        rail = [(.35 * x, .8), (.97 * x, .8), (.97 * x, 1.8), (.35 * x, 1.8)]
        for h in (26.0, 26.4):
            m.path("steel", [(*q, h) for q in rail], .05)
        for q in rail:
            m.tube("steel", (*q, 25.6), (*q, 26.45), .05)
    for x in (-.2, .2):
        m.tube("steel", (x, .1, 21.6), (x, .75, 25.5), .05)
    for h in np.arange(22.0, 25.3, .5):
        f = np.interp(h, (21.6, 25.5), (.1, .75))
        m.tube("steel", (-.2, f, h), (.2, f, h), .05)


def windows(m, low, top):
    """Glass just outside the cab's walls. The gaps between the panes are its frame."""
    low, top = np.asarray(low), np.asarray(top)
    for i in range(1, 5):
        q = np.array([low[i], low[i + 1], top[i + 1], top[i]])
        out = np.cross(q[1] - q[0], q[3] - q[0]); out *= .025 / np.linalg.norm(out)
        if np.dot(out, q.mean(0) - (0, 1.8, 15.3)) < 0:
            out = -out
        at = lambda u, v: (q[0] * (1 - u) + q[1] * u) * (1 - v) + (q[3] * (1 - u) + q[2] * u) * v
        for v0, v1 in ((.05, .72), (.77, .95)) if i % 2 == 0 else ((.05, .37), (.41, .72), (.77, .95)):
            c = [at(u, v) for u, v in ((.08, v0), (.92, v0), (.92, v1), (.08, v1))]
            m.solid("glass", [p - out for p in c], [p + out for p in c])


full = Crane(STEEL)
windows(full, *body(full))
portal(full)
jib(full)
frame(full)
full.box("dark", -1.0, 1.0, -2.0, 1.5, 13.7, 13.82)
full.save(OUT / "royal-victoria-dock-crane.glb")

# The simple file: solid parts with the way through the portal open, and the long bars of the jib and the A-frame.
CHORD, CROSS = .11, .16                    # half the width of a square bar, and the radius of a three-sided one
far = Crane({"steel": STEEL["steel"], "stone": STEEL["stone"]})
body(far, True)
for x, y in CORNERS:
    e, n = x * B, y * G
    far.box("steel", e - .5, e + .5, n - .28, n + .28, 0, .9)
    far.footing(e, n)
    square = lambda cx, cy, h: [(cx + a * .32, cy + b * .32, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    far.solid("steel", square(e, n, .9), square(e, n, KNEE))
    far.solid("steel", square(e, n, KNEE), square(.95 * x, .76 * y, COLLAR + .1))
far.box("steel", -B, B, -G, G, 4.35, 5.35)
far.tube("steel", (0, 0, 5.3), (0, 0, COLLAR + .1), .6)
far.tube("steel", (0, 0, COLLAR), (0, 0, 13.85), 1.5, n=6)
for x in (-1, 1):
    far.tube("steel", (1.7 * x, 2.6, 18.0), (2.0 * x, .9, 13.9), .25)
front, back = (lambda t: mix(F1, F6, t)), (lambda t: mix(B1, B6, t))
for side in (lambda p: p, flip):
    far.tube("steel", side(front(0)), side(front(1.2)), CHORD, CHORD * .6)
    far.tube("steel", side(back(0)), side(back(1.2)), CHORD, CHORD * .6)
    far.tube("steel", side(F1), side(END), CHORD)
    far.tube("steel", side(B1), side(END), CHORD)
    far.tube("steel", side((1.42, .5, 17.95)), side((.36, 1.2, 25.2)), CHORD)
    far.tube("steel", side((1.42, -1.1, 17.95)), side((.36, .85, 25.2)), CHORD)
    for t in (0, .4, .8):
        far.tube("steel", side(front(t)), side(back(t)), CROSS, n=3)
for t in (0, .2, .4, .6, .8, 1):
    far.tube("steel", front(t), flip(front(t)), CROSS, n=3)
for p in (END, mix(B1, END, .5), (1.27, .6, 19.0)):
    far.tube("steel", p, flip(p), CROSS, n=3)
far.box("steel", -.9, .9, -.2, 1.15, 20.95, 21.6)
far.box("steel", -.7, .7, .75, 2.2, 24.6, 25.95)
far.solid("steel", [(x, y, 42.4) for x, y in ((-.36, 5.25), (.36, 5.25), (.36, 5.6), (-.36, 5.6))],
          [(x, y, 44.5) for x, y in ((-.2, 5.55), (.2, 5.55), (.2, 5.9), (-.2, 5.9))])
far.disc("steel", 0, 5.78, 44.8, .44, .2, 6)
far.save(OUT / "royal-victoria-dock-crane-far.glb")
