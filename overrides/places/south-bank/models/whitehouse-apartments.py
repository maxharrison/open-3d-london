"""The Whitehouse, the former downstream block of the Shell Centre. Pale stone with rows of small windows and a green
glazed top floor under a flat cornice. The four-storey entrance wraps a court against the much higher ranges. The plan
and the heights come from OSM and the survey, the order of the fronts from photos of the court side."""
from waterloo import build


def apartments(m):
    m.tint("stone:pale", 0xDDD6C7)
    m.tint("green", 0x4F7F68)
    court = [(-14.6, -18), (-8.9, -14.4), (-2.9, -12.5), (3.3, -11.6), (9.5, -11.8),
             (14.3, -13.6), (18.9, -17.5), (25.5, -26.2), (33.1, -21.3), (3.3, 25.7),
             (-1.6, 22.6), (-5.8, 18.3), (-8.8, 21.5), (-32.1, -2.6), (-26.6, -7.5), (-24.3, -4.7)]
    wings = [(13.9, -77.7), (19.7, -67.2), (24.9, -59), (40.1, -41.5), (57.5, -28.3),
             (15.9, 39.6), (.7, 29.9), (33.1, -21.3), (25.5, -26.2), (17, -34.5),
             (4.7, -50.9), (.2, -57.8), (-5.3, -68.5)]
    for f in m.walls(court, "stone:pale", 17):
        f.box("stone:pale", 0, f.length, 16.4, 17.2, 0, .4, (4,))
        if f.length > 3:
            m.grid(f, 0, f.length, 0, 16.4, 4, 3.3, 1.9, 1.1, 1.9, "stone:pale", panes=1)
    for f in m.walls(wings, "stone:pale", 45):
        w = f.length
        f.box("stone:pale", 0, w, 40.6, 41.2, 0, .4, (4,))
        f.box("stone:pale", 0, w, 44.5, 45.2, 0, .95, (4,))
        m.grid(f, 0, w, 0, 40.6, 12, 2.95, 1.3, 1.05, 1.65, "stone:pale", cols=1, panes=1)
        m.grid(f, 0, w, 41.2, 44.5, 1, 2.95, 2.45, .5, 2.5, "green", "green", cols=2, panes=1)


build(__file__, apartments)
