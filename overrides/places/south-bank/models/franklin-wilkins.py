"""Franklin-Wilkins Building. The survey picks out three long light wells,
two banks of roof plant and the higher central roofs. Bay divisions estimated."""
from bank import U, V
from kit import Wall
from waterloo import build


def college(m):
    ring = [(-20.7, -51.8), (62.5, .5), (35.8, 51.3), (-72.8, -5.4), (-67.4, -14.4),
            (-61.7, -11.1), (-52.7, -26.6), (-41.8, -19.6)]
    for f in m.walls(ring, "stock", 21.2):
        if f.length < 6:
            continue
        f.box("stone", 0, f.length, 20.5, 21.4, 0, .38)
        m.windows(f, 1, 20.4, 6, 3.5, "stone")
        if not m.far:
            f.box("stone", 0, f.length, 4.2, 4.6, .15, .32)
            for x in range(2, int(f.length), 10):
                f.box("stock", x - .44, x + .44, 0, 20.5, .15, .44)
            if f.length > 50:
                x = f.length / 2
                f.box("stone", x - 6, x + 6, 0, 5.1, .25, .65)
                f.box("iron", x - 4, x + 4, -.2, 4.2, .65, .72)
                f.box("stone", x - 7, x + 7, 4.7, 5.25, .6, 2)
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
