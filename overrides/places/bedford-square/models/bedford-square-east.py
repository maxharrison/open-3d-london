"""The east side of Bedford Square, nos 1 to 10: nine brick houses and a wide one of stucco. terrace.py draws the houses."""

from pathlib import Path

from terrace import BRICK, IRON, RED, WHITE, House, Size, build

LEVEL = 27.2                                # where the entry puts y = 0
ORIGIN = 529912, 181700
PALACE = Size(parapet=41.2, roof=((.35, 41.2), (.35, 40.8), (.75, 40.8), (1.45, 43.4), (4, 44.7), (6.6, 43.9), (10.8, 44.8), (14.2, 44)), chimney=46)
BROWN = {"front": BRICK, "balcony": "each"}
HOUSES = [  # from north to south, which is from no 10 to no 1
    House(1.05, 10.24, (2,), (27.29, 27.28), ((10.24, 15.6), (1.05, 15.6)), front=BRICK, base=BRICK, crown="balustrade"),
    House(10.24, 19.26, (2,), (27.23, 27.22), ((19.26, 16.3), (10.24, 16.3)), base=BRICK, **BROWN),
    House(19.26, 27.18, (2,), (27.14, 27.15), ((27.18, 16.5), (19.26, 16.5)), **BROWN),
    House(27.18, 35.63, (2,), (27.22, 27.19), ((35.63, 16.7), (27.18, 16.7)), colour=RED, **BROWN),
    House(35.63, 53.36, (2,), (27.28, 27.28), ((53.36, 17.6), (35.63, 17.6)), size=PALACE, bays=5, dormers=4, columns=(39.17, 42.72, 46.27, 49.82), rise=2.1),
    House(53.36, 61.91, (0,), (27.23, 27.23), ((61.91, 15.2), (60.3, 16.1), (58.9, 15.9), (57.7, 15.3), (56.8, 14.7), (56.7, 17.4), (53.36, 17.4)), front=BRICK, arch=RED, balcony="whole"),
    House(61.91, 71.36, (0,), (27.25, 27.21), ((71.36, 19.4), (61.91, 19.4)), front=BRICK),
    House(71.36, 79.69, (0,), (27.25, 27.22), ((79.69, 15), (71.36, 15)), front=BRICK),
    House(79.69, 87.53, (0,), (27.27, 27.26), ((87.53, 14.2), (83, 14.2), (83, 15.2), (79.69, 15.2)), front=BRICK, balcony="each", crown="balustrade"),
    House(87.53, 96.43, (1,), (27.23, 27.19), ((96.43, 14), (87.53, 14)), front=BRICK, arch=RED, crown="panel", door="portal"),
]
PARTS = [(10.24, 14, 16.1, 18.3, 32.5), (79.69, 85.1, 15, 21.1, 31.2), (85.1, 87.53, 14, 18.7, 31), (93.5, 96.43, 13.8, 18.9, 31)]


def bay(t):
    """The side of no 10 in Montague Place, with a bay of two floors below a white cornice."""
    t.side(1.05, -1, HOUSES[0].size, () if t.simple else (6,))
    t.box(BRICK, .1, 1.1, 4.2, 7.8, 24.3, 36.6)
    if not t.simple:
        t.box(WHITE, -.15, 1.1, 3.95, 8.05, 36.2, 36.6, ())
        t.box(WHITE, -.1, 1.1, 4, 8, 31.7, 32.2, ())
    f = t.face((.1, 0), (.1, 1), (1, 0))
    for v in (5.1, 6.9):
        for z in ((28.8, 31.2), (33, 35.2)):
            t.plain(f, v, *z)


build(Path(__file__), (529878.90 - ORIGIN[0], 181741.08 - ORIGIN[1]), (.58402, -.81174), LEVEL, HOUSES, PARTS, 1.3, wrap=(2.4, 0),
      areas=[(-1.35, .1, 0, 15.6, 27.25, ("left", "back"))], extra=bay)
