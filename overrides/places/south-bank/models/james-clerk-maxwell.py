"""James Clerk Maxwell Building. High central plant and lower returns from
the survey. The panel and mullion spacing is estimated."""
from waterloo import build


def college(m):
    ring = [(-6.6, -18.7), (-.8, -26.8), (10.8, -21.4), (8.9, -17.2), (16.7, -13.3),
            (18.8, -17.4), (28.2, -12.8), (-2.1, 26.5), (-27, 10.2), (-27.3, 8.8),
            (-21.2, .3), (-19.3, 0), (-16.2, 2.1), (-4, -15), (-6.2, -16.7)]
    for f in m.walls(ring, "stone", 27.6):
        if f.length < 5:
            continue
        m.windows(f, .5, 27.4, 8, 3.2, "roof")
        f.box("white", 0, f.length, 26.8, 27.8, 0, .38)
        if not m.far:
            for x in range(0, int(f.length), 6):
                f.box("stone", x, x + .5, -1, 27.6, .07, .42)
            f.box("iron", 0, f.length, 3.8, 4.1, .22, .58)
    m.prism("roof", [(-19, 9), (-1, -18), (17, -8), (-3, 20)], 27.6, 31, "roof")
    m.prism("stone", [(-12, 8), (0, -10), (11, -3), (-2, 14)], 31, 33.6, "roof")
    m.prism("iron", [(-4, 4), (0, -2), (4, 1), (0, 7)], 33.6, 35.6)


build(__file__, college)
