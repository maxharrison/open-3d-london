"""Former IBM building. Recessed offices around two courts. The scan catches
the refurbishment in progress. Upper setback depths and framing are estimates."""
from bank import U, V, build
from kit import Wall


def offices(m):
    b = m.box
    m.slab("concrete", -3, 7, [(-30, 68), (33, 67), (33, 8), (15, 8), (15, -13),
                                (34, -12), (34, -67), (-31, -67)])
    b("roof", -30, 15, 7, 8, -62, 64)
    for lo, hi in [(-62, -47), (-20, 20), (47, 64)]:
        b("glass", -30, 14, 8, 19, lo, hi)
    for x in (-30, 7):
        b("glass", x, x + 7, 8, 19, -62, 64)
    b("roof", -20, 10, 19, 24, -12, 11)
    b("concrete", -14, 3, 24, 29.8, 2, 10)
    for d in (-62, 13):
        b("glass", 15, 30, 7, 11, d, d + 49)
        b("edge", 15, 30, 11, 11.25, d, d + 49)
    for a, c, lo, levels in [((-30, 64), (14, 64), 7.8, 3), ((-30, -62), (-30, 64), 7.8, 3),
                             ((14, -62), (-30, -62), 7.8, 3), ((14, 64), (14, -62), 7.8, 3),
                             ((-30, 68), (33, 67), .4, 2), ((-31, -67), (-30, 68), .4, 2),
                             ((34, -67), (-31, -67), .4, 2), ((33, 67), (33, 8), .4, 2),
                             ((34, -12), (34, -67), .4, 2)]:
        f = Wall(m, a[0] * U + a[1] * V, c[0] * U + c[1] * V, -8 * U)
        n = round(f.length / 4.5)
        for j in range(levels):
            z = lo + 3.7 * j
            f.box("glass", 0, f.length, z, z + 2.8, -.03, .1)
            f.box("concrete", 0, f.length, z + 2.8, z + 3.7, -.1, .48)
            if not m.far:
                f.box("edge", 0, f.length, z + 2.7, z + 2.82, .08, .57)
                for i in range(n):
                    t = i * f.length / n
                    f.box("concrete", t, t + .43, z, z + 2.8, .08, .5)
                    f.box("steel", t + 2.23, t + 2.31, z, z + 2.8, .1, .2)
    for d in (-46, 20):
        for t in range(0, 26, 5):
            b("steel", -23, 7, 8, 8.26, d + t, d + t + .14)
    for x in range(-27, 34, 6):
        b("concrete", x, x + .6, -3, 7, 68, 68.6)


build(__file__, offices)
