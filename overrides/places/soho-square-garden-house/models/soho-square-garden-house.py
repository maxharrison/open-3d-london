"""The half-timbered hut in the middle of Soho Square, 1925: an upper floor on posts, a steep roof with eight sides and a wing with
a gable on two of them.
OSM way/40952629 gives the outline of the roof. Trees hide the hut from the survey, so the heights come from a photo taken in
front of it: 2 m to the upper floor, 3.35 m to the eaves and 6.8 m to the top, about .2 m either way. The gables look along the path
to the statue. The timbers follow the photos. The hut is locked, so the far file is solid between the posts."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"white": (0xCDC9BD, 0, .85), "timber": (0x2B2826, 0, .8), "tile": (0x5B4A3F, 0, .9), "glass": (0x3D4548, .1, .3)}
FOOT = -2
# The eaves as (east, north), anticlockwise from the west corner of the gable to the statue
EAVES = [(-2.39, 1.79), (-3.25, -.61), (-1.93, -3.2), (.39, -3.75), (3.2, -2.34), (4, .03), (2.78, 2.37), (.37, 3.17)]
C = np.mean(EAVES, axis=0)
ALONG = np.array([-.4478, .8942])                       # to the statue
ACROSS = np.array([.8942, .4478])
JETTY, EAVE, TOP = 2.0, 3.35, 6.8


def ring(k):
    """The outline of the eaves, made smaller."""
    return [C + (np.array(p)-C)*k for p in EAVES]


def v(q, h):
    return np.array([q[0], h, -q[1]])


def roof(m, far):
    """Eight slopes that get flatter at the eaves."""
    rows = [(1, EAVE), (.78, 3.98), (.03, TOP)]
    for (a, h), (b, g) in zip(rows, rows[1:]):
        p, q = ring(a), ring(b)
        for k in range(8):
            j = (k+1) % 8
            m.add("tile", [[v(p[k], h), v(p[j], h), v(q[j], g)], [v(p[k], h), v(q[j], g), v(q[k], g)]])
    p = ring(1)
    for k in range(1, 7):                               # the underside
        m.add("timber", [v(p[0], EAVE-.02), v(p[k+1], EAVE-.02), v(p[k], EAVE-.02)])
    if far:
        return
    for k in range(8):                                  # the round tiles on the edges
        a, b, c = v(ring(1)[k], EAVE+.05), v(ring(.78)[k], 4.03), v(ring(.03)[k], TOP+.02)
        for x, y in ((a, b), (b, c)):
            m.beam("tile", x, y, .16, .1, [0, 1, 0])
    m.prism("tile", [C + .14*np.array([np.cos(t), np.sin(t)]) for t in np.arange(8)*np.pi/4], TOP-.1, TOP+.12)


def post(m, q, h0, h1, half=.1):
    m.prism("timber", [q + half*(a*ALONG + b*ACROSS) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], h0, h1)


def side(m, a, b, far, wing):
    """One side of the upper floor, with the arch between two posts and the wall behind it."""
    f = Front(m, a, b, C)
    w = f.width
    f.relief("white", s.box(0, JETTY, w, EAVE), 0, 0, "none")
    if far:
        f.relief("white", s.box(0, FOOT, w, JETTY), 0, 0, "none")
        f.relief("timber", s.box(0, JETTY-.06, w, JETTY+.16), .03, .03, "none")
        f.relief("glass", s.box(w*.25, 2.72, w*.75, 3.18), .03, .03, "none")
        f.relief("timber", s.box(0, FOOT, w, .1), .03, .03, "none")
        for c in np.linspace(.1, w-.1, 4):
            f.relief("timber", s.box(c-.08, .1, c+.08, 2.7), .03, .03, "none")
        return
    f.box("timber", 0, w, JETTY-.08, JETTY+.16, -.12, .06)
    f.box("timber", 0, w, EAVE-.14, EAVE, -.05, .05, (4,))
    if not wing:
        f.box("timber", w*.2, w*.8, 2.6, 2.7, 0, .05, (4,))
        f.relief("glass", s.box(w*.22, 2.7, w*.78, EAVE-.14), .01, .01, "none")
        for c in np.linspace(w*.22, w*.78, 5):
            f.box("timber", c-.03, c+.03, 2.7, EAVE-.14, 0, .05, (0, 1, 4))
        for c in np.linspace(w*.22, w*.78, 4):
            f.box("timber", c-.05, c+.05, JETTY+.16, 2.6, 0, .04, (0, 1, 4))
        for c in (.06, w*.12, w*.88, w-.06):
            f.box("timber", c-.06, c+.06, JETTY+.16, EAVE-.14, 0, .04, (0, 1, 4))
    # The arch: two curved braces below the beam
    hole = s.Polygon([(.14, 0), (w-.14, 0), (w-.14, 1.2), *((w/2+(w/2-.14)*np.cos(t), 1.2+.68*np.sin(t)) for t in np.linspace(0, np.pi, 11)[1:-1]), (.14, 1.2)])
    f.relief("timber", s.box(.1, 1.25, w-.1, JETTY-.06).difference(hole), -.1, .02)
    # The wall stands .75 m behind the posts, white between dark timbers
    p, q = f.a - f.out*.75, f.b - f.out*.75
    g = Front(m, p, q, C)
    g.relief("white", s.box(-.05, FOOT, w+.05, JETTY), 0, 0, "none")
    g.box("timber", 0, w, FOOT, .1, 0, .04, (0, 4))
    for c in np.linspace(.35, w-.35, max(3, round(w/.62))):
        g.box("timber", c-.05, c+.05, .1, JETTY, 0, .03, (0, 1, 4))


def wing(m, look, far):
    """The part that leans out over a door, with a gable."""
    out = ALONG*look
    half, front, back = 1.25, 3.3, 1.2
    at = lambda x, y: C + ACROSS*x + out*y
    f = Front(m, at(-half, front), at(half, front), C)
    w = 2*half
    peak = 4.75
    for x in (-half, half):                             # the two walls beside the gable
        g = Front(m, at(x, back), at(x, front), C)
        g.relief("white", s.box(0, JETTY-.05, g.width, EAVE), 0, 0, "none")
        for a, b, c, d in ((0, JETTY-.05, g.width, JETTY+.15), (g.width-.14, JETTY, g.width, EAVE), (0, 2.65, g.width, 2.75)):
            g.relief("timber", s.box(a, b, c, d), .03, .03, "none")
    m.add("timber", [[v(at(-half, back), JETTY-.05), v(at(half, back), JETTY-.05), v(at(half, front), JETTY-.05)][::1 if look < 0 else -1],
                     [v(at(-half, back), JETTY-.05), v(at(half, front), JETTY-.05), v(at(-half, front), JETTY-.05)][::1 if look < 0 else -1]])
    face = s.Polygon([(0, JETTY-.05), (w, JETTY-.05), (w, EAVE), (w/2, peak-.1), (0, EAVE)])
    f.relief("white", face, 0, 0, "none")
    f.relief("timber", face.difference(face.buffer(-.13, join_style="mitre")), .04, .04, "none")
    f.relief("timber", s.box(0, 3.25, w, 3.4), .05, .05, "none")
    f.relief("glass", s.box(.2, 2.65, w-.2, 3.25), .03, .03, "none")
    f.relief("timber", s.box(.1, 2.55, w-.1, 2.65), .05, .05, "none")
    if not far:
        for c in np.linspace(.2, w-.2, 6):
            f.box("timber", c-.035, c+.035, 2.65, 3.25, 0, .06, (0, 1, 4))
        for c in np.linspace(.4, w-.4, 4):
            f.box("timber", c-.05, c+.05, JETTY+.1, 2.55, 0, .05, (0, 1, 4))
        f.relief("timber", s.box(w/2-.05, 3.4, w/2+.05, 4.55), .04, .04, "none")
        for k in (-1, 1):                               # curved timbers in the gable
            f.relief("timber", s.LineString([(w/2, 3.55), (w/2+.28*k, 3.8), (w/2+.42*k, 4.1)]).buffer(.045, cap_style="flat"), .04, .04, "none")
            c = w/2+k*(half-.06)                        # and the braces under it
            f.relief("timber", s.Polygon([(c-.05, JETTY-.05), (c+.05, JETTY-.05), (c+.05, JETTY-.15), (c-.05, JETTY-.15)]), 0, .02)
            m.beam("timber", v(at(k*(half-.08), 2.45), 1.15), v(at(k*(half-.08), front-.1), JETTY-.05), .14, .14, v(ACROSS, 0))
    # The roof of the wing runs into the main roof
    over, deep = .22, .28
    for k in (-1, 1):
        low = EAVE-over*(peak-EAVE)/half
        a, b = v(at(k*(half+over), front+deep), low), v(at(0, front+deep), peak)
        c, d = v(at(0, .9), peak), v(at(k*(half+over), 1.4), low)
        t = np.array([[a, b, c], [a, c, d]])
        up = np.cross(b-a, c-a)[1] > 0
        m.add("tile", t if up else t[:, ::-1])
        e = [p - [0, .1, 0] for p in (a, b, c, d)]
        t = np.array([[e[0], e[1], e[2]], [e[0], e[2], e[3]]])
        m.add("timber", t[:, ::-1] if up else t)
        t = np.array([[a, b, e[1]], [a, e[1], e[0]]])
        m.add("tile", t if np.dot(np.cross(b-a, e[1]-a), v(out, 0)) > 0 else t[:, ::-1])
    # The door below it, two dark leaves
    d = 2.5 if not far else 2.75
    g = Front(m, at(-.95, d), at(.95, d), C)
    g.relief("timber", s.box(0, FOOT, 1.9, JETTY-.02), 0, 0, "none")
    if not far:
        for x in (-.95, .95):
            h = Front(m, at(x, 1.5), at(x, d), C)
            h.relief("timber", s.box(0, FOOT, h.width, JETTY-.02), 0, 0, "none")
        for c in (.5, 1.4):
            g.relief("timber", s.box(c-.38, .15, c+.38, 1.85), 0, .04)


def build(far=False):
    m = Model(MATERIALS)
    roof(m, far)
    outer = ring(.88)
    for k in range(8):
        a, b = outer[(k+1) % 8], outer[k]
        side(m, a, b, far, k in (3, 7))
        if not far:
            post(m, outer[k] + (C-outer[k])*.02, FOOT, JETTY)
    for look in (-1, 1):
        wing(m, look, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "soho-square-garden-house.glb")
    build(True).save(here / "soho-square-garden-house-far.glb")
