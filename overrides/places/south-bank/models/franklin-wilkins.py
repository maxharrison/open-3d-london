"""Franklin-Wilkins Building, the former Cornwall House. Ochre render with tall piers, white windows of small panes and
a grey ground floor. The survey picks out three long light wells, two banks of roof plant and the higher central roofs.
The order of the front comes from photos of Stamford Street, the other sides repeat it."""
from bank import U, V
from kit import Wall
from waterloo import build


def college(m):
    ring = [(-20.7, -51.8), (62.5, .5), (35.8, 51.3), (-72.8, -5.4), (-67.4, -14.4),
            (-61.7, -11.1), (-52.7, -26.6), (-41.8, -19.6)]
    m.tint("stucco:ochre", 0xB0945F)
    m.tint("stucco:pillar", 0xCDB07A)
    m.tint("stucco:grey", 0x9A9C9C)
    for f in m.walls(ring, "stucco:ochre", 21.2):
        w = f.length
        f.box("stucco:pillar", 0, w, 17.7, 18.3, 0, 1.1, (4,))
        f.box("stucco:pillar", 0, w, 20.7, 21.5, 0, .5, (4,))
        if w < 6:
            f.box("stucco:grey", 0, w, -1, 4, 0, .3, (4,))
            continue
        n = round(w / 8.6)
        m.grid(f, 0, w, 4.4, 17.7, 4, w / n / 2, 2.9, .75, 2.05, "stucco:ochre", cols=6, panes=4, depth=.25)
        m.grid(f, 0, w, 18.3, 20.7, 1, w / n / 2, 2.9, .5, 1.6, "stucco:ochre", cols=6, panes=3, depth=.25)
        f.box("stucco:grey", 0, w, 3.7, 4.4, 0, .9, (4,))
        f.box("stucco:grey", 0, w, -1, .5, 0, .3, (4,))
        f.box("iron", 0, w, .5, 3.7, 0, .12, (4,))
        for i in range(0, 2 * n + 1, 1 + m.far):
            x = i * w / n / 2
            a, b = max(0, x - .55), min(w, x + .55)
            f.box("stucco:ochre" if i % 2 else "stucco:grey", a, b, .5, 3.7, .1, .3, (0, 1, 4))
            # Every second pillar is a broad one with a capital.
            if i % 2 == 0:
                f.box("stucco:pillar", a, b, 4.4, 17.7, .25, .85, (0, 1, 4))
                if not m.far:
                    f.box("stucco:pillar", max(0, a - .15), min(w, b + .15), 16.5, 17.7, .25, 1, (1, 4))
            elif not m.far:
                f.box("stucco:pillar", a + .2, b - .2, 4.4, 17.7, .25, .45, (0, 1, 4))
        # The grey frame round the door in Stamford Street.
        if w > 90:
            f.box("stucco:grey", w / 2 - 2.6, w / 2 - 2, -1, 11, .3, 1, (4,))
            f.box("stucco:grey", w / 2 + 2, w / 2 + 2.6, -1, 11, .3, 1, (4,))
            f.box("stucco:grey", w / 2 - 2.6, w / 2 + 2.6, 10.4, 11, .3, 1, (4,))
            f.box("iron", w / 2 - 2, w / 2 + 2, -.2, 10.4, .3, .62, (4,))
    b = Wall(m, (0, 0), U, -V).box
    for x, y in [(-42, -34), (-25, -1), (7, 31), (40, 53)]:
        b("roof", x, y, 21.2, 24.6, -19, 18)
        b("stone", x + 1, y - 1, 24.6, 26.4, -10, 7)
        if not m.far:
            for t in range(x + 2, y - 1, 4):
                b("iron", t, t + 1.8, 26.4, 27.2, -7, 4)
    for d in (-25, 17):
        b("roof", -42, 51, 21.2, 24.2, d, d + 6)


build(__file__, college)
