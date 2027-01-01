"""The sundial pillar in the middle of Seven Dials, 1989, after the design of Edward Pierce of 1694.
OSM node/344093927 gives the place, and way/566231141 the round step, 6.7 m wide. The survey shows the steps but not the thin
pillar, so its height of 12.2 m comes from a photo, measured with the width of the step. The other sizes come from the photos.
Six dials of blue enamel look out of the block. The pillar itself is the seventh. Their figures are left out."""
from pathlib import Path

import numpy as np
from kit import Model

MATERIALS = {"stone": (0xC3BCAB, 0, .85), "stone:step": (0x8E8B84, 0, .9), "blue": (0x34509A, .1, .35), "gold": (0xB48A35, .6, .35)}
TURN = np.radians(20)                                   # one dial looks to the south, a little to the west, as in the photo


def v(q, h):
    return np.array([q[0], h, -q[1]])


def ring(n, r, turn=0.):
    t = turn + (np.arange(n)+.5)*2*np.pi/n
    return [r/np.cos(np.pi/n)*np.array([np.cos(q), np.sin(q)]) for q in t]


def turned(m, name, rows, n, turn=0., top=True):
    """A shape through rows of (half its width, height)."""
    for (a, h), (b, g) in zip(rows, rows[1:]):
        p, q = ring(n, a, turn), ring(n, b, turn)
        for k in range(n):
            j = (k+1) % n
            m.add(name, [t for t in ([v(p[k], h), v(p[j], h), v(q[j], g)], [v(p[k], h), v(q[j], g), v(q[k], g)])
                         if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-7])
    if top:
        p, h = ring(n, rows[-1][0], turn), rows[-1][1]
        for k in range(1, n-1):
            m.add(name, [v(p[0], h), v(p[k], h), v(p[k+1], h)])


def dial(m, turn, far):
    """An upright oval of enamel with a gold rod that throws the shadow."""
    out, side = np.array([np.cos(turn), np.sin(turn)]), np.array([-np.sin(turn), np.cos(turn)])
    t = np.arange(8 if far else 16)*2*np.pi/(8 if far else 16)
    oval = lambda d, k: [v(out*d + side*.2*k*np.cos(q), 10.44+.32*k*np.sin(q)) for q in t]
    front, back = oval(.42, 1), oval(.33, 1)
    for k in range(1, len(t)-1):
        m.add("blue", [front[0], front[k], front[k+1]])
        m.add("blue", [back[0], back[k+1], back[k]])
    for k in range(len(t)):
        j = (k+1) % len(t)
        m.add("blue", [[back[k], back[j], front[j]], [back[k], front[j], front[k]]])
    if not far:
        inner, edge = oval(.425, .8), oval(.425, .87)
        for k in range(len(t)):                         # a thin gold line round the figures
            j = (k+1) % len(t)
            m.add("gold", [[edge[k], edge[j], inner[j]], [edge[k], inner[j], inner[k]]])
        m.beam("gold", v(out*.42, 10.6), v(out*.58, 10.38), .03, .03, v(side, 0))


def build(far=False):
    m = Model(MATERIALS)
    n = 16 if far else 40
    turned(m, "stone:step", [(3.33, -2.5), (3.33, .25)], n)
    turned(m, "stone:step", [(2.8, .2), (2.8, .45)], n)
    square = np.pi/4 + TURN - np.pi/4                   # the square parts look the same way as the first dial
    turned(m, "stone", [(1.5, .3), (1.5, .85), (1.42, .95), (1.42, 1.08)] if not far else [(1.5, .3), (1.5, 1.08)], 4, square)
    pedestal = [(1.02, 1), (1.02, 1.3), (.95, 1.4), (.82, 1.5), (.82, 2.85), (.9, 2.93), (1.0, 3.0), (1.0, 3.14)]
    turned(m, "stone", pedestal if not far else [(.95, 1), (.82, 1.5), (.82, 2.85), (1.0, 2.95), (1.0, 3.14)], 4, square)
    r = 10 if far else 24
    turned(m, "stone", [(.52, 3.1), (.52, 3.25), (.46, 3.32), (.42, 3.4), (.42, 5.4), (.36, 8.75), (.36, 8.85)] if not far else [(.46, 3.1), (.42, 5), (.36, 8.85)], r)
    turned(m, "stone", [(.41, 8.85), (.41, 8.92), (.37, 8.95), (.37, 9.1), (.5, 9.28)] if not far else [(.36, 8.85), (.5, 9.28)], r)
    turned(m, "stone", [(.55, 9.24), (.63, 9.34), (.63, 9.44)], 4, square)
    turned(m, "stone:step", [(.5, 9.24), (.55, 9.25)], 4, square, False)
    if not far:
        for k in range(16):                             # the carved eggs under the top
            t = k*np.pi/8
            c = np.array([np.cos(t), np.sin(t)])
            m.beam("stone", v(c*.42, 9.1), v(c*.52, 9.24), .1, .08, v(c, 0))
    turned(m, "stone", [(.34, 9.44), (.34, 9.5), (.36, 9.62), (.28, 9.78), (.2, 9.86), (.24, 9.92), (.36, 10.05)] if not far else [(.36, 9.44), (.2, 9.86), (.36, 10.05)], r, 0, False)
    turned(m, "stone", [(.27, 10), (.34, 10.12), (.34, 10.7), (.27, 10.84)], 6, TURN-np.pi/2)
    for k in range(6):
        dial(m, TURN-np.pi/2 + k*np.pi/3 + np.pi/3, far)
    turned(m, "stone", [(.25, 10.8), (.22, 10.95), (.09, 11.92), (.05, 11.98)], 6, TURN-np.pi/2)
    turned(m, "gold", [(.02, 11.96), (.08, 12), (.11, 12.09), (.08, 12.17), (.02, 12.21)], 6 if far else 12)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "seven-dials.glb")
    build(True).save(here / "seven-dials-far.glb")
