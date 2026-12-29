"""Hayward Gallery. Survey roof heights and OSM plan, estimated roof lantern
spacing and entrance setback. The high walk runs north to the concert halls."""
import numpy as np

from bank import build


def gallery(m):
    b = m.box
    m.slab("stucco", -3, 12.8, [(-17, 24), (-17, 14), (-8, 14), (-8, -23),
                                  (20, -23), (20, -12), (23, -12), (23, 14),
                                  (19, 14), (19, 22), (14, 26), (9, 21), (-4, 21), (-4, 24)])
    b("stucco", -20, -8, -3, 13.3, -23, -10)
    b("stucco", -23, -8, -3, 13.7, 1, 19)
    b("dark", -27, -23, -3, 5.5, 0, 9)
    b("stucco", -28, -7, 11, 20.8, -2, 9)
    b("stucco", -7, 20, 12.8, 20.8, -23, -3)
    # Smooth shafts rise through the board-marked galleries. The small
    # louvres sit below a thin coping, clear of the lanterns on either side.
    for x, d, w, z in [(-7, -11, 7.8, 23.1), (-16, 10, 6.1, 22.3), (13, -1, 5.6, 21.2)]:
        b("stucco", x, x + w, 12.8, z, d, d + w)
        b("stucco:lip", x - .12, x + w + .12, z, z + .23, d - .12, d + w + .12)
        if not m.far:
            for i in (.22, .68):
                t = x + w * i
                b("dark", t, t + .81, z - 2, z - 1.45, d + w, d + w + .06)
                for h in np.arange(z - 1.95, z - 1.45, .12):
                    b("steel", t, t + .81, h, h + .035, d + w + .06, d + w + .1)
            for h in (z - 4, z - 1):
                b("roof", x, x + w, h, h + .045, d + w, d + w + .02)
    # Keep the pyramids in the distant silhouette too. Their aluminium
    # arrises meet at a single point above the four panes.
    for x, d, nx, ny in [(-27.7, -1.6, 6, 3), (1.8, -22.1, 5, 5)]:
        pitch = 3.38 if nx == 6 else 3.56
        b("roof", x - .2, x + nx * pitch, 20.8, 21, d - .2, d + ny * pitch)
        for i in range(nx):
            for j in range(ny):
                a, c = x + i * pitch, d + j * pitch
                peak = m.face.at(a + pitch / 2, 23.3, c + pitch / 2)
                corners = [m.face.at(a + t * pitch, 21, c + r * pitch)
                           for t, r in [(0, 0), (1, 0), (1, 1), (0, 1)]]
                for k, start in enumerate(corners):
                    m.add("glass" if k in (1, 2) else "steel", [start, corners[(k + 1) % 4], peak])
                    if not m.far:
                        m.beam("steel", start, peak, .105, .09, [0, 1, 0])
    # Entrance canopy, deep fascia and the small round service stair.
    b("stucco:lip", -28.2, -7, 11, 12.2, -2.18, -2)
    b("stucco:lip", -28.2, -28, 11, 12.2, -2, 9)
    b("steel", -23.6, -23, 10.85, 11.12, 1, 19)
    for z in (2, 5.95):
        ring = [(-24.6 + 2.1 * np.cos(t), -14 + 2.1 * np.sin(t))
                for t in np.linspace(0, 2 * np.pi, 20, endpoint=False)]
        m.slab("ochre", z - .82, z, ring)
    b("ochre", -24.9, -24.3, -2, 5.95, -14.3, -13.7)
    # Public entrance below the overhang and service frontage under the deck.
    b("stucco", -34, -20, 5.42, 6, -28, 20)
    b("stucco", -20, -8, 5.42, 6, -10, 1)
    b("stucco", -34, -17, 5.42, 6, 20, 25)
    b("stucco", -34, 14, 5.42, 6, 25, 32)
    b("stucco", -34, -33.7, 6, 7, -28, 32)
    # The open high walk continues beyond the gallery to the two halls.
    # Their origin is (-19.8, 65.7) in this frame.
    b("stucco", -22.8, 12.2, 4.25, 5, 31.7, 37.7)
    b("stucco", -23.8, -11.8, 4.25, 5, 37.7, 46.7)
    b("stucco", -33.8, -22.8, 4.25, 5, 31.7, 46.7)
    m.stairs((-45.8, 34.7), (-33.8, 34.7), 3.6, -.4, 5)
    m.stairs((-19.8, 35.7), (-19.8, 31.9), 5, 5, 6)
    m.stairs((-32, -40), (-32, -28), 3, -.3, 6)
    for d in range(-24, 29, 8):
        b("stucco", -31, -30, -3, 5.42, d, d + 1)
    m.front((-23, 1), (-23, 18), (0, 0), 6, 11, 10)
    m.front((-20, -10), (-8, -10), (0, -20), 6, 11, 7)
    b("ochre", -22.8, -20, 0, 5.35, -19, -14)
    b("dark", -23.1, -22.8, -.3, 4.5, -18.7, -14.3)
    if not m.far:
        for z in np.arange(11.6, 20.8, .48):
            b("stucco:lip", -28.03, -28, z, z + .026, -2, 9)
            b("stucco:lip", -28, -7, z, z + .026, -2.04, -2)
        for x in range(-19, 19, 3):
            b("dark", x, x + 2.65, 7.8, 9.3, -23.1, -23)
        for d in range(-27, 30, 2):
            b("dark", -34.02, -34, 5.48, 6.95, d, d + .04)


build(__file__, gallery)
