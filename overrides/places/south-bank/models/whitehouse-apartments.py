"""The Whitehouse. The four-storey entrance wraps a court against the much
higher riverside and south ranges. Bay counts and balcony depths are estimates."""
from waterloo import build


def apartments(m):
    court = [(-14.6, -18), (-8.9, -14.4), (-2.9, -12.5), (3.3, -11.6), (9.5, -11.8),
             (14.3, -13.6), (18.9, -17.5), (25.5, -26.2), (33.1, -21.3), (3.3, 25.7),
             (-1.6, 22.6), (-5.8, 18.3), (-8.8, 21.5), (-32.1, -2.6), (-26.6, -7.5), (-24.3, -4.7)]
    wings = [(13.9, -77.7), (19.7, -67.2), (24.9, -59), (40.1, -41.5), (57.5, -28.3),
             (15.9, 39.6), (.7, 29.9), (33.1, -21.3), (25.5, -26.2), (17, -34.5),
             (4.7, -50.9), (.2, -57.8), (-5.3, -68.5)]
    for ring, h, n in [(court, 17, 4), (wings, 45, 11)]:
        for f in m.walls(ring, "white", h):
            if f.length < (11 if m.far else 4):
                continue
            m.windows(f, 1, h - 1, n, 3.25, "white")
            if not m.far:
                f.box("white", 0, f.length, h - .62, h, 0, .42)
                for i in range(1, n):
                    z = 1 + (h - 2) * i / n
                    f.box("stone", 0, f.length, z - .6, z - .44, 0, .29)


build(__file__, apartments)
