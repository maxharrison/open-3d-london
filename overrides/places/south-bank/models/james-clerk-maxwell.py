"""James Clerk Maxwell Building, the former Waterloo Bridge House. Red brick over a ground floor of pale stone, white
windows between brick piers, and a set back top floor. Heights and the roof come from the survey, the order of the
floors and bays from the photo of the Waterloo Road side. The other sides repeat it."""
from waterloo import build


def college(m):
    m.tint("brick:red", 0x86594F)
    ring = [(-6.6, -18.7), (-.8, -26.8), (10.8, -21.4), (8.9, -17.2), (16.7, -13.3),
            (18.8, -17.4), (28.2, -12.8), (-2.1, 26.5), (-27, 10.2), (-27.3, 8.8),
            (-21.2, .3), (-19.3, 0), (-16.2, 2.1), (-4, -15), (-6.2, -16.7)]
    for f in m.walls(ring, "brick:red", 27.6):
        w = f.length
        f.box("stone", 0, w, -1, 4.7 if w < 3.4 else 0, 0, .3, (4,))
        f.box("stone", 0, w, 4.4, 4.75, 0, .42, (4,))
        f.box("stone", 0, w, 23.75, 24.25, 0, .6, (4,))
        f.box("stone", 0, w, 27.3, 27.75, 0, .3, (4,))
        if w < 3.4:
            continue
        m.grid(f, 0, w, 0, 4.4, 1, 3.3, 2.1, .85, 2.75, "stone", cols=3, panes=3, depth=.3)
        piers = m.grid(f, 0, w, 4.75, 23.75, 6, 3.3, 2.1, .8, 1.95, "brick:red", cols=3)
        m.grid(f, 0, w, 24.25, 27.3, 1, 3.3, 1.9, .7, 1.7, "brick:red", cols=3)
        for x in piers[1:-1]:
            f.box("brick:red", x - .32, x + .32, 4.75, 23.4, .2, .42, (4,))
            if not m.far:
                f.box("stone", x - .36, x + .36, 23.1, 23.75, .2, .56, (4,))
    m.prism("brick:red", [(-19, 9), (-1, -18), (17, -8), (-3, 20)], 27.6, 31, "roof")
    m.prism("brick:red", [(-12, 8), (0, -10), (11, -3), (-2, 14)], 31, 33.6, "roof")
    m.prism("iron", [(-4, 4), (0, -2), (4, 1), (0, 7)], 33.6, 35.6)


build(__file__, college)
