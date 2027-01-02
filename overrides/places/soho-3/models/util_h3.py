from block import *


def quad(f, name, pts):
    """A four cornered face from (along, height, out) points, turned to the street or upwards."""
    p = [f.at(*q) for q in pts]
    for t in ([p[0], p[1], p[2]], [p[0], p[2], p[3]]):
        n = np.cross(t[1] - t[0], t[2] - t[0])
        up = np.array([0, 1, 0])
        ref = up if abs(n[1]) > .7 * np.linalg.norm(n) else f.normal
        f.m.add(name, [t if n @ ref > 0 else t[::-1]])


def bow(f, frame, x0, x1, y0, y1, out=.13, back=-.16, side=.28, cols=4, rows=3):
    """A canted shop window with glazing bars and its stall riser."""
    pts = [(x0, back), (x0 + side, out), (x1 - side, out), (x1, back)]
    for k, ((a, da), (b, db)) in enumerate(zip(pts, pts[1:])):
        face = lambda n, h0, h1, o=0: quad(f, n, [(a, h0, da + o), (b, h0, db + o), (b, h1, db + o), (a, h1, da + o)])
        face("clear", y0, y1)
        face(frame, .04, y0)
        face(frame, y1 - .08, y1, .012)
        face(frame, y0, y0 + .08, .012)
        for j in range(1, rows):
            h = y0 + (y1 - y0) * j / rows
            face(frame, h - .018, h + .018, .012)
        n = cols if k == 1 else 1
        for i in range(n + 1):
            t = i / n
            s_, d_ = a + (b - a) * t, da + (db - da) * t
            quad(f, frame, [(s_ - .02, y0, d_ + .016), (s_ + .02, y0, d_ + .016), (s_ + .02, y1, d_ + .016), (s_ - .02, y1, d_ + .016)])
    for h in (y0, y1):
        quad(f, frame, [(x0, h, back), (x0 + side, h, out), (x1 - side, h, out), (x1, h, back)])


def arched(x0, x1, y0, y1, rise, n=6):
    """A window with a curved head."""
    r = [((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(np.pi * i / n), y1 - rise + rise * np.sin(np.pi * i / n)) for i in range(n + 1)]
    return s.Polygon([(x0, y0), (x1, y0), *r])


for _n in ("lintel", "shopwin", "lamp", "cafe", "lights", "counter"):
    setattr(House, _n, getattr(Block, _n))


def _save(h):
    """At most 12 materials: the least used colour goes to the nearest one."""
    m = h.m
    count = lambda n: len(m.tris[n]) and sum(len(t) for t in m.tris[n])
    rgb = lambda n: np.array([m.materials[n][0] >> k & 255 for k in (16, 8, 0)])
    while len(used := [n for n in m.tris if count(n)]) > 12:
        least = min((n for n in used if n not in ("clear", "glass", "slate", *getattr(h, "keep", ()))), key=count)
        near = min((n for n in used if n not in ("clear", "glass", least)), key=lambda n: np.linalg.norm(rgb(n) - rgb(least)))
        print("merged", least, "into", near)
        m.tris[near] += m.tris[least]
        m.tris[least] = []
    m.save(HERE / f"{h.key}.glb")


House.save = _save
Block.save = _save
