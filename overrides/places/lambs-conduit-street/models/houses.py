"""The houses of Lamb's Conduit Street, one model each, built from two lists.

fronts.json has what somebody read from a photo of each front, in metres: windows, doors, bands, shopfront and name.
houses.json has the plan from OSM and the roofs, chimneys and the pavement from the 1 m survey. x goes along a front from left to
right as seen from the street, h counts from the pavement and d goes out of the wall. The backs are on no photo, so they are plain.

Run it with the number of a house, or without one for all of them."""
import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[2] / "tools")]
from kit import Front, Model
from letters import text

FOOT = -2.6                                             # below the pavement
SLAB = .35                                              # thickness of the front wall
DEEP = .13                                              # from the wall to the panes
ROUGH = {"brick": .9, "stone": .85, "stucco": .85, "glass": .2, "slate": .75, "paint": .6}
# The page shows sunlit brick brighter and more orange than it is in the list of colours.
SUN = {"brick": (.8, .84, .9)}


def number(colour):
    return [int(colour[i:i+2], 16) for i in (1, 3, 5)]


class Parts(Model):
    """A model whose materials are (finish, colour). join() makes the 8 materials that a file may have out of them."""
    def __init__(self):
        self.tris, self.materials = defaultdict(list), {}

    def join(self, most=8):
        area = lambda k: sum(np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1).sum() for t in self.tris[k])
        group = {k: (k, area(k)) for k in self.tris if self.tris[k]}
        while len(group) > most:
            keys = [k for k in group if k[0] != "glass"]
            far = lambda a, b: np.linalg.norm(np.subtract(number(a[1]), number(b[1]))) * min(group[a][1], group[b][1])**.25 + 60*(a[0] != b[0])
            a, b = min(((a, b) for i, a in enumerate(keys) for b in keys[:i]), key=lambda q: far(*q))
            a, b = sorted((a, b), key=lambda k: -group[k][1])
            group[a] = a, group[a][1] + group[b][1]
            self.tris[a] += self.tris.pop(b)
            del group[b]
        tris, self.tris = self.tris, {}
        for (finish, colour) in group:
            r, g, b = (round(c*m) for c, m in zip(number(colour), SUN.get(finish, (1, 1, 1))))
            name = f"{finish}:{colour[1:]}"
            self.materials[name] = (r << 16 | g << 8 | b, 0, ROUGH[finish])
            self.tris[name] = tris[finish, colour]


def opening(box, head):
    x0, x1, h0, h1 = box
    half, c = (x1-x0)/2, (x0+x1)/2
    if head == "square":
        return s.box(x0, h0, x1, h1)
    rise = min(half, h1-h0) if head == "arch" else min(.22*half, h1-h0)
    t = np.linspace(0, np.pi, 9)
    return s.Polygon([(x0, h0), (x1, h0), *zip(c+half*np.cos(t), h1-rise+rise*np.sin(t))])


class House:
    def __init__(self, plan, front):
        self.plan, self.read, self.m = plan, front, Parts()
        a, b = (np.array(p) for p in plan["front"])
        self.origin = np.round((a+b)/2)
        self.a, self.b, self.width = a-self.origin, b-self.origin, np.linalg.norm(b-a)
        self.along = (self.b-self.a)/self.width
        self.back = np.array([-self.along[1], self.along[0]])
        self.ring = s.Polygon(np.array(plan["ring"])-self.origin)
        self.wall = {"brick": "brick", "stone": "stone", "render": "stucco"}[front["material"]], front["colour"]
        self.rear = "brick", "#8f7c62"
        left, right = front["wall"]
        scale = self.width/(right-left)
        self.x = lambda q: float(np.clip((q-left)*scale, 0, self.width))
        self.h = lambda q: q-front["base"]
        self.box = lambda r: (self.x(r[0]), self.x(r[1]), self.h(r[2]), self.h(r[3]))
        self.top = self.h(front["top"])

    def at(self, x, d):
        return self.a+self.along*x+self.back*d

    def front(self):
        f, r, w, m = Front(self.m, self.a, self.b, self.at(self.width/2, 5)), self.read, self.width, self.m
        ground, sign = r["ground"], r["ground"].get("sign")
        holes = []
        for floor in r["floors"]:
            white = "paint", floor["frame"] or "#eeeeee"
            for window in floor["windows"]:
                box = self.box(window)
                if box[1]-box[0] < .2 or box[3]-box[2] < .2:
                    continue
                shape = opening(box, floor["head"])
                holes.append(shape)
                cols, rows = (min(6, max(1, int(n))) for n in floor["panes"])
                f.window(shape, -DEEP, cols, rows, glass=("glass", "#3c4449"), wood=white, split=(box[2]+box[3])/2 if rows % 2 == 0 else None)
                f.box(("stone", "#d8d2c4"), max(0, box[0]-.07), min(w, box[1]+.07), box[2]-.1, box[2], -.05, .07, (3,))
                trim, paint = floor["trim"], floor["trim_colour"] or "#e6e2d8"
                if trim == "flat":
                    f.surround(("paint", paint), shape, .12, 0, .04, False)
                elif trim == "brick":
                    ring = shape.buffer(.2, join_style="mitre").difference(shape).intersection(s.box(box[0]-.2, box[3]-.35*(floor["head"] != "square"), box[1]+.2, box[3]+.25))
                    f.relief(("brick", paint), ring.intersection(s.box(0, 0, w, 99)), .008, .012, "none")
                elif trim == "hood":
                    f.surround(("paint", paint), shape, .1, 0, .04, False)
                    f.box(("paint", paint), max(0, box[0]-.22), min(w, box[1]+.22), box[3]+.16, box[3]+.32, 0, .14)
        # The ground floor: a painted front where there is a shop, and else a wall of its own colour.
        lowest = min((q.bounds[1] for q in holes), default=3.6)
        high = self.h(sign["box"][3])+.06 if sign else min(lowest-.25, 3.6)
        high = float(np.clip(high, 2.4, lowest-.12))
        low, panel = [], ("paint" if sign else {"brick": "brick", "stone": "stone", "render": "stucco"}[r["material"]] if ground["colour"] == r["colour"] else "stucco", ground["colour"])
        out = .06 if sign else .02
        for window in ground["windows"]:
            box = self.box(window)
            box = box[0], box[1], max(box[2], .12), min(box[3], high-.1)
            if box[1]-box[0] < .25 or box[3]-box[2] < .25:
                continue
            shape = s.box(*(box[i] for i in (0, 2, 1, 3)))
            low.append(shape)
            lights = max(1, round((box[1]-box[0])/1.25))
            f.window(shape, -DEEP, lights, 1 if sign else 3, .05, .07, ("glass", "#30383c"), ("paint", ground["colour"] if sign else "#eeeeee"))
        for x0, x1, h0, h1, colour in ground["doors"]:
            box = self.box((x0, x1, h0, h1))
            box = box[0], box[1], 0, min(box[3], high-.1)
            if box[1]-box[0] < .4:
                continue
            shape = s.box(box[0], FOOT, box[1], box[3]).difference(s.union_all(low)) if low else s.box(box[0], FOOT, box[1], box[3])
            shape = max(s.get_parts(shape), key=lambda q: q.area)
            if shape.area < .8:
                continue
            low.append(shape)
            f.relief(("paint", colour), shape, -.11, -.11, "none")
            x0, _, x1, _ = shape.bounds
            f.box(("stone", "#8c8880"), x0, x1, FOOT, .1, -.12, .05, (0, 3))
            for k in (0, 1):
                f.relief(("paint", colour), s.box(x0+.14, .35+k*.95, x1-.14, .35+k*.95+.75*(box[3] > 1.9)), -.11, -.08)
        body = s.box(0, FOOT, w, self.top)
        f.relief(self.wall, s.box(0, high, w, self.top).difference(s.union_all(holes)), -SLAB, 0)
        f.relief(panel, s.box(0, FOOT, w, high).difference(s.union_all(low)) if low else s.box(0, FOOT, w, high), -SLAB, out)
        if sign:
            box = self.box(sign["box"])
            box = box[0], box[1], max(2., min(box[2], high-.2)), high
            f.box(("paint", sign["colour"]), *box, 0, .12)
            f.box(panel, 0, w, high, high+.07, 0, .15)
            word = text(sign["name"], box[0]+.15, box[1]-.15, box[2]+.22*(box[3]-box[2]), box[3]-.22*(box[3]-box[2])) if sign["name"] else None
            if word:
                f.relief(("paint", sign["letters"]), word, .135, .135, "none")
        for h0, h1, colour in r["bands"]:
            h0, h1 = self.h(h0), self.h(h1)
            if h0 > high and h1 <= self.top+.3 and h1-h0 > .04:
                free = s.box(0, h0, w, h1).difference(s.union_all([q.buffer(.02) for q in holes]))
                f.relief((self.wall[0], colour), free, 0, .1 if h1-h0 > .2 else .06)
        barriers = []
        awning = ground.get("awning")
        if awning:
            x0, x1, h0, h1 = self.box(awning[:4])
            h0, h1 = max(h0, 2.15), max(h1, 2.5)
            reach, stripe = min(1.2, .7+(h1-h0)*.6), awning[5]
            n = max(1, round((x1-x0)/.22)) if stripe else 1
            for k in range(n):
                p, q = x0+(x1-x0)*k/n, x0+(x1-x0)*(k+1)/n
                paint = "paint", stripe if stripe and k % 2 else awning[4]
                lo, hi = h0+.18, max(h1, h0+.35)
                for c in ([(p, hi, .13), (p, lo, reach), (q, lo, reach), (q, hi, .13)], [(p, lo, reach), (p, h0, reach), (q, h0, reach), (q, lo, reach)]):
                    v = np.array([f.at(*c[i]) for i in (0, 1, 2, 0, 2, 3)]).reshape(2, 3, 3)
                    m.add(paint, np.concatenate([v, v[:, ::-1]]))
            barriers.append(((x0, reach), (x1, reach), 2.1, 2.6))
        if r["railings"]:
            doors = sorted(self.box(d[:4])[:2] for d in ground["doors"])
            at = 0
            for x0, x1 in [*doors, (w, w)]:
                if x0-.15-at > .6:
                    f.railing(("paint", "#1d1f22"), at+.02, x0-.15, 0, 1.05, .7)
                    f.box(("stone", "#a29c90"), at+.02, x0-.15, FOOT, .08, .6, .8, (0,))
                    barriers.append(((at, .7), (x0-.15, .7), 0, 1.1))
                at = x1+.15
        return barriers

    def body(self):
        """The rest of the house: the roofs as the survey has them, one behind the other."""
        m, roofs, slate = self.m, self.plan["roofs"], ("slate", "#55585c")
        main = roofs[0]
        level = self.top-.3
        for k, (d0, d1, h) in enumerate(roofs):
            strip = s.Polygon([self.at(-30, SLAB if k == 0 else d0), self.at(60, SLAB if k == 0 else d0), self.at(60, d1+.6*(k == len(roofs)-1)), self.at(-30, d1+.6*(k == len(roofs)-1))])
            piece = self.ring.intersection(strip)
            h = min(level, max(h, self.top-1.2)) if k == 0 else max(3.3, h)
            for p in s.get_parts(piece):
                if p.geom_type == "Polygon" and p.area > .5:
                    m.prism(self.rear if k else self.rear, list(s.geometry.polygon.orient(p.simplify(.05)).exterior.coords)[:-1], FOOT, h, slate)
        # The gap between the front wall and the body on each side
        for p in s.get_parts(self.ring.intersection(s.Polygon([self.at(-.01, 0), self.at(-.01, SLAB), self.at(self.width+.01, SLAB), self.at(self.width+.01, 0)]))):
            pass
        # A steep slate roof behind the front, where the survey is well above the top of the wall
        if main[2] > self.top+1.2:
            run = s.Polygon([self.at(.05, 0), self.at(self.width-.05, 0), self.at(self.width-.05, main[1]), self.at(.05, main[1])])
            rise, e = min(main[2], self.top+3)-level, lambda x, d, h: (*self.at(x, d), h)
            c = [e(.05, .5, level), e(self.width-.05, .5, level), e(self.width-.05, main[1], level), e(.05, main[1], level),
                 e(.05, 1.4, level+rise), e(self.width-.05, 1.4, level+rise), e(self.width-.05, main[1]-.8, level+rise), e(.05, main[1]-.8, level+rise)]
            m.hexa(slate, [(x, h, -y) for x, y, h in c], (0,))
        else:
            for x in (0, self.width-.22):               # party walls that stand above the roof
                q = [self.at(x, SLAB), self.at(x+.22, SLAB), self.at(x+.22, main[1]-.02), self.at(x, main[1]-.02)]
                q = self.ring.intersection(s.Polygon(q))
                if q.geom_type == "Polygon" and q.area > .3:
                    m.prism(self.rear, list(q.exterior.coords)[:-1], level-.5, self.top-.04)
        for x, d0, d1, h in self.plan["chimneys"]:
            x0, x1 = (0, .55) if x < 1 else (self.width-.55, self.width)
            d0, d1, h = d0-.5, max(d1+.5, d0+.8), min(h, self.top+2.6)
            m.prism(self.rear, [self.at(*q) for q in ((x0, d0), (x1, d0), (x1, d1), (x0, d1))], level-.5, h)
            n = max(2, round((d1-d0)/.45))
            for k in range(n):
                c, q = d0+(k+.5)*(d1-d0)/n, (x0+x1)/2
                m.prism(("brick", "#9a5a3c"), [self.at(q+i*.11, c+j*.11) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], h, h+.45)
        # Plain windows at the back and on open sides, as high as those of the front
        rows = [(self.box(f["windows"][0])[2:]) for f in self.read["floors"] if f["windows"]]
        last = [(self.at(self.width, main[1]), self.at(0, main[1]), roofs[1][2] if len(roofs) > 1 else 0)] if len(roofs) > 1 else []
        for p, q in self.plan["sides"]:
            last.append((np.array(p)-self.origin, np.array(q)-self.origin, 0))
        for p, q, above in last:
            long = np.linalg.norm(q-p)
            mid = s.Point((p+q)/2)
            inside = np.array(self.ring.representative_point().coords[0])
            depth = float(((p+q)/2-self.a)@self.back)
            under = next((z[2] for z in roofs if z[0] <= depth <= z[1]+.7), main[2])
            under = self.top if depth < main[1]+.7 else max(3.3, under)
            f = Front(m, p, q, inside)
            n = int(long/2.6)
            for h0, h1 in rows:
                if h1 > under-.3 or h0 < above+.3:
                    continue
                for k in range(n):
                    c = (k+.5)*long/n
                    shape = s.box(c-.5, h0, c+.5, h1)
                    f.relief(("glass", "#3c4449"), shape, .03, .03, "none")
                    f.relief(("paint", "#eeeeee"), shape.buffer(.07, join_style="mitre").difference(shape).union(s.box(c-.5, (h0+h1)/2-.03, c+.5, (h0+h1)/2+.03)), .04, .04, "none")

    def save(self, name):
        barriers = self.front()
        self.body()
        self.m.join()
        drop = self.plan["pavement"]-self.plan["base"]
        self.m.tris = {k: [t+[0, drop, 0] for t in v] for k, v in self.m.tris.items()}
        path = HERE / f"{name}.glb"
        self.m.save(path)
        f = lambda q: [round(float(v), 2) for v in self.at(q[0], -q[1])+self.origin]
        return path, [{"line": [f(a), f(b)], "base": round(base+drop, 2), "height": round(height+drop, 2)} for a, b, base, height in barriers]


def main():
    fronts = {f["no"]: f for f in json.loads((HERE / "fronts.json").read_text())["fronts"]}
    plans = {p["no"]: p for p in json.loads((HERE / "houses.json").read_text())}
    entries = []
    for no, front in fronts.items():
        if sys.argv[1:] and no not in sys.argv[1:]:
            continue
        house = House(plans[no], front)
        name = f"lambs-conduit-{no.lower().replace(', ', '-').replace(' ', '-')}"
        path, barriers = house.save(name)
        plan = plans[no]
        entries.append({"type": "Feature", "id": f"local:model-{name}", "geometry": {"type": "Point", "coordinates": [int(v) for v in house.origin]}, "properties": {
            "action": "add", "file": f"models/{path.name}", "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "replaces": {plan["id"]: plan["version"]},
            **({"barriers": barriers} if barriers else {}),
            "source": f"OSM {plan['id']} v{plan['version']} for the plan and the name, EA 1 m LiDAR for the heights, and the listed photo for the front.",
            "photos": front["photos"], "reason": "A real front on Lamb's Conduit Street, read from a photo. The back is a guess."}})
    if not sys.argv[1:]:
        whole = {"type": "FeatureCollection", "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::27700"}}, "features": entries}
        (HERE.parent / "models.geojson").write_text(json.dumps(whole, indent=2, ensure_ascii=False)+"\n")


if __name__ == "__main__":
    main()
