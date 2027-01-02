from block import *
import shapely.affinity


def start(key, mats, view, H=None):
    h = Block(key, BASE | {"in": (0xe0d8c8, 0, .9), "stucco:in": (0xe6d6b6, 0, .85), "lamp": (0xffd890, 0, .4)} | mats, [view], H)
    h.keep = ("stucco", "lamp")
    return h


def px(h, x0, x1, ytop, ybot):
    return h.rect(x0, x1, ytop, ybot)


def arched(h, x0, x1, ytop, ybot, rise=None):
    """An opening with a round or segmental head."""
    a, b, y0, y1 = h.X(x0), h.X(x1), h.Y(ybot), h.Y(ytop)
    r = (b - a) / 2
    up = r if rise is None else h.Y(ytop) - h.Y(ytop + rise)
    t = np.linspace(0, np.pi, 7)
    return s.Polygon([(a, y0), (b, y0), *zip((a + b) / 2 + r * np.cos(t), y1 - up + up * np.sin(t))])


def sill(h, w, name="stone", out=.09):
    x0, y0, x1, _ = w.bounds
    h.f.box(name, x0 - .08, x1 + .08, y0 - .1, y0, -.05, out, (0, 4))


def ring(h, name, w, width=.1, out=.04):
    r = w.buffer(width, join_style="mitre", mitre_limit=1.5).difference(w)
    h.f.relief(name, r, 0, out)


def foliage(h, x0, x1, y, n, d=.05, names=("green", "green:light"), r=.16, high=.12):
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        h.f.bump(names[k % len(names)], c, y + high * ((k * 7) % 4) / 3, r * (.8 + .4 * ((k * 5) % 3) / 2), d, .1, 3)


def stock(h, x0, x1, names, shelves=(1.1, 1.7), n=7):
    h.goods(x0, x1, shelves, names, n)
    h.lights(x0, x1, 2.35, -.9, 3)
