"""Build a 3D model of a patch of London from an OSM extract.

Run: nix shell nixpkgs#blender -c blender -b --factory-startup -P build.py -- data/map.osm out
"""
import bpy, bmesh, math, random, sys, os, types
import numpy as np
import xml.etree.ElementTree as ET
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

argv = sys.argv[sys.argv.index("--") + 1:]
OSM, OUT = argv[0], argv[1]
TEX = os.path.join(OUT, "tex")
os.makedirs(TEX, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from landmarks import LANDMARKS  # OSM way id -> builder of a hand-built model that replaces the generated one
random.seed(1)

S, W, N, E = 51.5150, -0.1350, 51.5205, -0.1260
LAT0, LON0 = (S + N) / 2, (W + E) / 2
# TILE="S,W,N,E" builds one tile of the wider map (tools/tiles.py). The projection keeps the Bloomsbury origin,
# so tiles line up, and each building, area or landmark goes to the one tile that holds its centroid.
TILE = os.environ.get("TILE")
if TILE:
    S, W, N, E = map(float, TILE.split(","))
KX, KY = 111320 * math.cos(math.radians(LAT0)), 110540


def proj(lat, lon):
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


XMIN, YMIN = proj(S, W)
XMAX, YMAX = proj(N, E)

# ---------------------------------------------------------------- OSM parsing
root = ET.parse(OSM).getroot()
nodes, ntags, ways, wtags, rels = {}, {}, {}, {}, []
for e in root:
    t = {x.get("k"): x.get("v") for x in e.iter("tag")}
    if e.tag == "node":
        nodes[e.get("id")] = proj(float(e.get("lat")), float(e.get("lon")))
        if t:
            ntags[e.get("id")] = t
    elif e.tag == "way":
        ways[e.get("id")] = [nd.get("ref") for nd in e.iter("nd")]
        wtags[e.get("id")] = t
    elif e.tag == "relation":
        rels.append(([(m.get("type"), m.get("ref"), m.get("role")) for m in e.iter("member")], t))


def num(v, default=None):
    if v is None:
        return default
    try:
        return float(v.split(";")[0].replace("m", "").strip())
    except ValueError:
        return default


def inside(p, m=0):
    return XMIN - m <= p[0] <= XMAX + m and YMIN - m <= p[1] <= YMAX + m


def signed_area(p):
    return sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) / 2


def pip(pt, poly):
    x, y, c = pt[0], pt[1], False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i - 1], poly[i]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def centroid(p):
    return (sum(q[0] for q in p) / len(p), sum(q[1] for q in p) / len(p))


def coords(ids):
    if any(i not in nodes for i in ids):
        return None
    pts = [nodes[i] for i in ids]
    if pts[0] == pts[-1]:
        pts = pts[:-1]
    out = []
    for q in pts:  # drop duplicate consecutive points
        if not out or (q[0] - out[-1][0]) ** 2 + (q[1] - out[-1][1]) ** 2 > 1e-4:
            out.append(q)
    return out if len(out) >= 3 else None


def assemble(wids):
    segs = [ways[w][:] for w in wids if w in ways]
    rings = []
    while segs:
        cur = segs.pop(0)
        while cur[0] != cur[-1]:
            for i, s in enumerate(segs):
                if s[0] == cur[-1]:
                    cur = cur + s[1:]
                elif s[-1] == cur[-1]:
                    cur = cur + s[::-1][1:]
                elif s[-1] == cur[0]:
                    cur = s + cur[1:]
                elif s[0] == cur[0]:
                    cur = s[::-1] + cur[1:]
                else:
                    continue
                segs.pop(i)
                break
            else:
                break
        if cur[0] == cur[-1]:
            rings.append(cur)
    return rings


# Areas: (tags, outer, [inners]) with outer CCW and inners CW.
areas = []


def add_area(tags, outer, inners):
    if abs(signed_area(outer)) < 1:
        return
    if signed_area(outer) < 0:
        outer = outer[::-1]
    inners = [r if signed_area(r) < 0 else r[::-1] for r in inners]
    areas.append((tags, outer, inners))


for wid, ids in ways.items():
    if len(ids) > 3 and ids[0] == ids[-1]:
        c = coords(ids)
        if c:
            add_area(wtags[wid] | {"osm:way": wid}, c, [])
for members, t in rels:
    if t.get("type") != "multipolygon":
        continue
    outers = [c for c in (coords(r) for r in assemble([m[1] for m in members if m[0] == "way" and m[2] == "outer"])) if c]
    inners = [c for c in (coords(r) for r in assemble([m[1] for m in members if m[0] == "way" and m[2] == "inner"])) if c]
    for o in outers:
        add_area(t, o, [i for i in inners if pip(i[0], o)])

# ---------------------------------------------------------------- materials
CSS = {"white": "#efede6", "grey": "#8a8a8a", "gray": "#8a8a8a", "darkgrey": "#555555", "darkgray": "#555555",
       "lightgrey": "#c8c8c8", "lightgray": "#c8c8c8", "black": "#262626", "brown": "#7a4a2e", "red": "#9b3a2a",
       "beige": "#d8c8a6", "yellow": "#d9c27a", "tan": "#c8a67a", "sandybrown": "#c89a6a", "silver": "#b8bcc0",
       "blue": "#4a6a90", "orange": "#c07a40", "green": "#5a7a50", "maroon": "#6a2a20", "cream": "#efe6cc",
       "pink": "#d8a0a0", "ivory": "#f0ecdc", "wheat": "#e0cfa8", "khaki": "#c8b98a", "dimgray": "#696969",
       "slategray": "#708090", "darkslategray": "#2f4f4f", "gainsboro": "#dcdcdc", "whitesmoke": "#f0f0f0",
       "linen": "#f0e8dc", "burlywood": "#d0aa78", "peru": "#b07a46", "sienna": "#8a4a2a", "darkred": "#7a2020",
       "light_brown": "#a07850", "lightbrown": "#a07850", "darkbrown": "#5a3a28", "red-brown": "#8a4030"}
MATERIAL_COL = {"brick": "#7e5440", "stone": "#cfc6b0", "glass": "#5a7080", "concrete": "#a8a49c",
                "plaster": "#e6e0d0", "metal": "#9aa0a6", "wood": "#8a6a4a", "sandstone": "#d4c09a",
                "limestone": "#ddd5c0", "render": "#e3ddcf", "stucco": "#ece6d6", "steel": "#8a9096"}


def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def colour(s):
    if not s:
        return None
    s = s.strip().lower().replace(" ", "")
    s = CSS.get(s, s)
    if s.startswith("#") and len(s) == 4:
        s = "#" + "".join(ch * 2 for ch in s[1:])
    if s.startswith("#") and len(s) == 7:
        try:
            return tuple(lin(int(s[i:i + 2], 16) / 255) for i in (1, 3, 5))
        except ValueError:
            return None
    return None


_mats = {}
UVS = {}  # material -> function(point) -> uv, used when a face gets no explicit UVs


def plain_mat(name, rgb, rough=0.8, emit=0.0, metal=0.0):
    key = (name, rgb, rough, emit)
    if key in _mats:
        return _mats[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*rgb, 1)
    _mats[key] = m
    return m


def tex_mat(name, tex, tint=(1.0, 1.0, 1.0), rough=0.85, uv=None):
    """Image texture (optionally multiplied by a tint, which glTF exports as baseColorFactor) plus roughness map
    and, when the texture has relief, a normal map."""
    tint = tuple(round(c, 3) for c in tint)
    key = (name, tint)
    if key in _mats:
        return _mats[key]
    img, rimg, *nimg = tex
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = img
    out = it.outputs["Color"]
    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        ins = [s for s in mix.inputs if s.type == "RGBA"]
        nt.links.new(out, ins[0])
        ins[1].default_value = (*tint, 1)
        out = [s for s in mix.outputs if s.type == "RGBA"][0]
    nt.links.new(out, b.inputs["Base Color"])
    if rimg:
        rt = nt.nodes.new("ShaderNodeTexImage")
        rt.image = rimg
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(rt.outputs["Color"], sep.inputs[0])
        nt.links.new(sep.outputs["Green"], b.inputs["Roughness"])
    else:
        b.inputs["Roughness"].default_value = rough
    if nimg:
        ni, nm = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeNormalMap")
        ni.image = nimg[0]
        nt.links.new(ni.outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(px)
    avg = px.reshape(-1, 4)[::7, :3].mean(0)
    m.diffuse_color = (*(lin(a) * c for a, c in zip(avg, tint)), 1)
    if uv:
        UVS[m] = uv
    _mats[key] = m
    return m


# ---------------------------------------------------------------- procedural textures
# Facade tiles are two bays wide and one floor tall; pixel row 0 is the bottom of the floor.
# Every facade tile keeps u < 0.03 and v > 0.93 as plain wall, used for short walls and parapets
# (WALL_ROOF_UV and PLAIN_V give that region in the 2 x 2-tile facade sheets).
trng = np.random.default_rng(3)
TW, TH = 512, 256
TS = 1024  # ground and roof textures are TS x TS pixels per tile


def hx(s):
    return np.array([int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)])


class Tex:
    def __init__(self, base, rough=0.88, noise=0.025, w=TW, h=TH):
        self.w, self.h = w, h
        self.c = np.empty((h, w, 3))
        self.c[:] = hx(base) if isinstance(base, str) else base
        self.c *= 1 + trng.normal(0, noise, (h, w, 1))
        self.r = np.full((h, w), rough)
        self.z = np.zeros((h, w))  # relief in metres, negative is recessed; saved as a normal map

    def sl(self, u0, v0, u1, v1):
        return slice(int(round(v0 * self.h)), max(int(round(v1 * self.h)), int(round(v0 * self.h)) + 1)), \
            slice(int(round(u0 * self.w)), max(int(round(u1 * self.w)), int(round(u0 * self.w)) + 1))

    def rect(self, u0, v0, u1, v1, col, rough=None, noise=0.0, z=None):
        ys, xs = self.sl(u0, v0, u1, v1)
        if z is not None:
            self.z[ys, xs] = z
        reg = self.c[ys, xs]
        reg[:] = hx(col) if isinstance(col, str) else col
        if noise:
            reg *= 1 + trng.normal(0, noise, reg.shape[:2] + (1,))
        if rough is not None:
            self.r[ys, xs] = rough

    def mul(self, u0, v0, u1, v1, k):
        ys, xs = self.sl(u0, v0, u1, v1)
        self.c[ys, xs] *= k

    def glass(self, u0, v0, u1, v1, tone=None):
        """Dark glazing with a sky reflection gradient (lighter towards the top)."""
        ys, xs = self.sl(u0, v0, u1, v1)
        n = ys.stop - ys.start
        g = np.linspace(0, 1, max(n, 1))[:, None, None] ** 1.6
        lo, hi = (hx("#1e252d"), hx("#5d6c7a")) if tone is None else tone
        k = trng.uniform(0.85, 1.15)
        self.c[ys, xs] = (lo + (hi - lo) * g) * k
        self.r[ys, xs] = 0.06
        self.z[ys, xs] = -0.09

    def save(self, name):
        """Colour as JPEG (kept as JPEG in the GLB, much smaller than PNG), roughness as PNG, relief as a normal map."""
        imgs, maps = [], [("", self.c, "JPEG"), ("_rough", self.r, "PNG")]
        if self.z.any():
            z = self.z
            for ax in (0, 1, 0, 1):  # soften the steps into bevels a few pixels wide
                z = (np.roll(z, 1, ax) + z + np.roll(z, -1, ax)) / 3
            gy, gx = np.gradient(z / 0.011)  # a pixel of a wall texture is about 11 mm
            n = np.dstack((-gx, -gy, np.ones_like(z)))
            maps.append(("_normal", n / np.linalg.norm(n, axis=2, keepdims=True) / 2 + 0.5, "JPEG"))
        for suffix, arr, fmt in maps:
            arr = np.clip(arr, 0, 1)
            rgba = np.ones((self.h, self.w, 4), np.float32)
            rgba[..., :3] = arr[..., None] if arr.ndim == 2 else arr
            img = bpy.data.images.new(name + suffix, self.w, self.h)
            img.pixels.foreach_set(rgba.ravel())
            img.filepath_raw = os.path.abspath(os.path.join(TEX, name + suffix + (".jpg" if fmt == "JPEG" else ".png")))
            img.file_format = fmt
            img.save(quality=85)
            if suffix:
                img.colorspace_settings.name = "Non-Color"
            img.pack()
            imgs.append(img)
        return tuple(imgs)


def bay(b, u):
    return (b + u) / 2


def sash(t, u0, v0, u1, v1, frame="#ece9e2", nx=3, ny=2, blind=0.0):
    """Two-part sash window with glazing bars; nx x ny panes per sash."""
    fu, fv = 3 / t.w, 3 / t.h
    t.mul(u0 - fu, v0, u1 + fu, v1 + fv, 0.55)  # reveal shadow
    t.rect(u0, v0, u1, v1, frame, 0.5, z=-0.07)
    mid = (v0 + v1) / 2
    for s0, s1 in ((v0 + fv, mid - fv / 2), (mid + fv / 2, v1 - fv)):
        t.glass(u0 + fu, s0, u1 - fu, s1)
        for i in range(1, nx):
            x = u0 + (u1 - u0) * i / nx
            t.rect(x - fu / 3, s0, x + fu / 3, s1, frame, 0.5)
        for j in range(1, ny):
            y = s0 + (s1 - s0) * j / ny
            t.rect(u0 + fu, y - fv / 3, u1 - fu, y + fv / 3, frame, 0.5)
    if blind:
        t.rect(u0 + fu, v1 - fv - (v1 - v0) * blind * 0.5, u1 - fu, v1 - fv, "#d9d2c3", 0.8, 0.02)
    t.mul(u0 + fu, v1 - 4 * fv, u1 - fu, v1 - fv, 0.6)  # lintel shadow on the glass


def brick(base):
    t = Tex(base, noise=0.0)
    rows, cols = 44, 24  # courses per floor, bricks per tile
    y = np.arange(t.h)[:, None]
    x = np.arange(t.w)[None, :]
    course = y * rows // t.h
    fy = (y * rows / t.h) % 1
    xi = x * cols / t.w + 0.5 * (course % 2)
    bid = (course * 100 + np.floor(xi) % cols).astype(int)
    tone = trng.choice([0.62, 0.8, 0.9, 1.0, 1.08, 1.15], size=rows * 100 + 100, p=[0.05, 0.15, 0.25, 0.3, 0.17, 0.08])
    c = hx(base) * tone[bid][..., None] * (1 + trng.normal(0, 0.04, (t.h, t.w, 1)))
    mortar = (fy < 0.18) | ((xi % 1) < 0.05)
    t.z = np.where(mortar, -0.006, 0.0)
    t.c = np.where(mortar[..., None], hx("#a9a294") * (1 + trng.normal(0, 0.03, (t.h, t.w, 1))), c)
    return t


def georgian(base):
    t = brick(base)
    for b in (0, 1):
        t.rect(bay(b, .31), .84, bay(b, .69), .90, hx(base) * 1.18, noise=0.05)  # gauged brick arch
        t.rect(bay(b, .30), .17, bay(b, .70), .20, "#d6d0c2", 0.8, z=0.04)  # stone sill
        sash(t, bay(b, .33), .20, bay(b, .67), .84, blind=trng.uniform(0, 0.6))
    return t


def stucco_ground():
    t = Tex("#ece6d7", noise=0.012)
    for k in range(1, 9):
        t.rect(0, k / 9.4, 1, k / 9.4 + 2 / TH, hx("#ece6d7") * 0.78, z=-0.02)  # channelled rustication
    t.rect(0, .93, 1, 1, "#f4f0e6", 0.7)
    t.mul(0, .925, 1, .935, 0.6)
    sash(t, bay(0, .32), .20, bay(0, .68), .80, nx=3, ny=2, blind=0.3)
    t.rect(bay(0, .30), .17, bay(0, .70), .20, "#d6d0c2", z=0.04)
    # front door with fanlight and stone surround
    t.rect(bay(1, .28), 0, bay(1, .72), .86, "#e9e4d8", 0.7)
    t.mul(bay(1, .28), 0, bay(1, .72), .86, 0.85)
    door = trng.choice(["#1b1c1e", "#1d2c24", "#1c2436", "#4a1c1c"])
    t.rect(bay(1, .34), 0, bay(1, .66), .66, door, 0.35, z=-0.12)
    for v in (.08, .36):
        t.mul(bay(1, .37), v, bay(1, .48), v + .24, 1.6)
        t.mul(bay(1, .52), v, bay(1, .63), v + .24, 1.6)
    t.rect(bay(1, .34), .68, bay(1, .66), .80, "#ece9e2", 0.5)
    t.glass(bay(1, .36), .69, bay(1, .64), .79)
    for k in range(1, 5):
        x = bay(1, .36 + .28 * k / 5)
        t.rect(x - 0.002, .69, x + 0.002, .79, "#ece9e2")
    return t


def render_wall():
    t = Tex("#f2efe8", noise=0.012)
    t.mul(0, .935, 1, .945, 0.8)
    for b in (0, 1):
        t.mul(bay(b, .27), .18, bay(b, .73), .88, 0.86)  # architrave
        t.rect(bay(b, .25), .86, bay(b, .75), .90, "#f7f5ef", z=0.05)  # window hood
        t.mul(bay(b, .25), .855, bay(b, .75), .865, 0.6)
        sash(t, bay(b, .31), .21, bay(b, .69), .84, frame="#f2f0ea", nx=1, ny=1, blind=trng.uniform(0, 0.5))
    return t


def stone_wall():
    t = Tex("#f3f0e8", noise=0.02)
    for k in range(1, 7):
        t.mul(0, k / 7, 1, k / 7 + 1 / TH, 0.85)
    for k in range(8):
        t.mul(k / 8, 0, k / 8 + 1 / TW, 1 / 7, 0.88)
    for b in (0, 1):
        t.mul(bay(b, .23), .2, bay(b, .77), .84, 0.8)
        t.rect(bay(b, .26), .22, bay(b, .74), .82, "#3a3c3f", 0.4)
        t.glass(bay(b, .275), .235, bay(b, .725), .66)
        t.glass(bay(b, .275), .685, bay(b, .725), .805)
        t.rect(bay(b, .497), .235, bay(b, .503), .805, "#3a3c3f", 0.4)
        t.rect(bay(b, .24), .19, bay(b, .76), .22, "#f7f4ee", z=0.04)
    return t


def modern_wall():
    t = Tex("#efefec", noise=0.01)
    t.mul(0, .2, 1, .2 + 1 / TH, 0.85)
    for b in (0, 1):
        t.rect(bay(b, .07), .27, bay(b, .93), .92, "#2d3033", 0.4)
        t.glass(bay(b, .085), .285, bay(b, .495), .905)
        t.glass(bay(b, .505), .285, bay(b, .915), .905)
    return t


def glass_wall():
    t = Tex("#38414a", rough=0.5, noise=0.01)
    for k in range(4):
        u0 = k / 4
        t.glass(u0 + .01, .16, u0 + .24, .995, (hx("#22303c"), hx("#6f8394")))
        t.rect(u0, 0, u0 + (.008 if k % 2 else .012), 1, "#a7acb1", 0.4)
    t.rect(0, .12, 1, .16, "#a7acb1", 0.4)
    t.rect(0, .93, 1, .935, "#2c343c")
    return t


def concrete_wall():
    t = Tex("#e4e2dc", noise=0.05, rough=0.92)
    for b in (0, 1):
        for u0, u1 in ((.10, .44), (.56, .90)):
            t.mul(bay(b, u0 - .03), .24, bay(b, u1 + .03), .86, 0.75)
            t.rect(bay(b, u0), .26, bay(b, u1), .84, "#2a2c2e", 0.4)
            t.glass(bay(b, u0 + .015), .27, bay(b, u1 - .015), .83)
    return t


def shopfront(fascia, letters):
    t = Tex(fascia, rough=0.45, noise=0.015)
    t.rect(0, .93, 1, 1, "#e8e3d6", 0.7)
    t.mul(0, .925, 1, .935, 0.5)
    t.mul(0, .755, 1, .765, 0.5)
    x = .25 + trng.uniform(-.1, .1)
    while x < .72:  # fascia lettering
        w = trng.uniform(.008, .022)
        t.rect(x, .81, x + w, .87, letters, 0.4)
        x += w + trng.uniform(.004, .01) + (trng.uniform(.01, .03) if trng.random() < 0.15 else 0)
    t.rect(.035, 0, .965, .11, hx(fascia) * 0.7 if isinstance(fascia, str) else fascia)
    t.glass(.05, .12, .965, .74, (hx("#3a3632"), hx("#8b8478")))
    for _ in range(14):  # window displays
        u0, v0 = trng.uniform(.25, .9), trng.uniform(.13, .3)
        t.rect(u0, v0, u0 + trng.uniform(.02, .07), v0 + trng.uniform(.05, .22),
               0.35 + 0.25 * trng.uniform(0, 1, 3) * trng.uniform(0.3, 1), 0.2, 0.03)
    for u in (.25, .27, .58, .78):
        t.rect(u, .11, u + .008, .74, fascia, 0.4)
    t.rect(.05, .62, .965, .63, fascia, 0.4)
    t.glass(.065, 0, .235, .6, (hx("#2a2826"), hx("#6a655d")))  # recessed door
    t.mul(.05, .11, .25, .74, 0.8)
    return t


def lobby_wall():
    t = Tex("#2f3236", rough=0.35, noise=0.02)
    for k in range(4):
        t.glass(k / 4 + .02, .02, k / 4 + .23, .86, (hx("#2b2f33"), hx("#77828c")))
    t.rect(0, .88, 1, 1, "#585c61", 0.4)
    return t


def smooth_noise(n, size, h=None, ny=None):
    """Tileable value noise: an ny x n random grid (default n x n), smoothly upsampled to h x size pixels."""
    h, ny = h or size, ny or n
    g = trng.normal(0, 1, (ny, n))

    def axis(cells, px):
        x = np.arange(px) * cells / px
        i0 = x.astype(int)
        f = x - i0
        return i0, (i0 + 1) % cells, f * f * (3 - 2 * f)

    y0, y1, fy = axis(ny, h)
    x0, x1, fx = axis(n, size)
    rows = g[y0] * (1 - fy)[:, None] + g[y1] * fy[:, None]
    return rows[:, x0] * (1 - fx)[None, :] + rows[:, x1] * fx[None, :]


def fbm(w, h, cells, octaves=4, ny=None):
    """Tileable multi-octave noise (roughly unit variance), for weathering that has no single dominant scale."""
    ny = ny or cells
    return sum(smooth_noise(cells * 2 ** k, w, h, ny * 2 ** k) * 0.55 ** k for k in range(octaves)) / 1.4


def sheet(gen):
    """Facade sheet of 4 bays x 2 floors: four independently drawn 2-bay tiles (so blinds, doors and
    brick tones differ), plus soot streaks and tone patches that span the whole sheet."""
    t = Tex("#000000", noise=0.0, w=2 * TW, h=2 * TH)
    for j in (0, 1):
        for i in (0, 1):
            s = gen()
            t.c[j * TH:(j + 1) * TH, i * TW:(i + 1) * TW] = s.c
            t.r[j * TH:(j + 1) * TH, i * TW:(i + 1) * TW] = s.r
            t.z[j * TH:(j + 1) * TH, i * TW:(i + 1) * TW] = s.z
    t.c *= (1 + 0.05 * fbm(2 * TW, 2 * TH, 2, 3, 1))[..., None]
    streaks = smooth_noise(40, 2 * TW, 2 * TH, 2)  # many cells across, few down: vertical rain streaks
    t.c *= (1 - 0.07 * np.clip(streaks, 0, None))[..., None]
    return t


def flatten(t, frac=0.08):
    """Divide out brightness variation coarser than frac of the tile width. A tile's own large blotches
    repeat every tile and read as a grid from a distance; without them the repeat is not visible."""
    ky, kx = np.fft.fftfreq(t.h)[:, None], np.fft.fftfreq(t.w)[None, :]
    gauss = np.exp(-2 * (np.pi * frac * t.w) ** 2 * (kx ** 2 + ky ** 2))  # Gaussian blur, wrapping round the tile
    lum = t.c.mean(-1)
    low = np.real(np.fft.ifft2(np.fft.fft2(lum) * gauss))
    t.c *= (lum.mean() / np.maximum(low, 1e-3))[..., None]
    return t


def paving(base, fx, fy, jitter=0.05):
    """Flagstones in an fx x fy grid per tile (tile size set by the material's UV scale)."""
    t = Tex(base, rough=0.92, noise=0.03, w=TS, h=TS)
    y = np.arange(TS)[:, None]
    x = np.arange(TS)[None, :]
    row = y * fy // TS
    col = (x * fx / TS + 0.5 * (row % 2)).astype(int) % fx
    tone = trng.normal(1, jitter, (fy, fx))
    tone[trng.random((fy, fx)) < 0.05] *= 1.1  # a few newer replacement flags
    t.c *= tone[row, col][..., None]
    joint = ((y * fy / TS) % 1 < 0.025) | ((x * fx / TS + 0.5 * (row % 2)) % 1 < 0.02)
    t.c[joint] *= 0.72
    t.c *= (1 + 0.06 * fbm(TS, TS, 6))[..., None]
    t.c[smooth_noise(64, TS) > 2.3] *= 0.8  # small stains
    return flatten(t)


def noise_tex(base, n=0.06, blot=0.06, rough=0.9, cells=6):
    t = Tex(base, rough=rough, noise=n, w=TS, h=TS)
    t.c *= (1 + blot * fbm(TS, TS, cells))[..., None]
    return flatten(t, 0.12)


# Roof textures are near-white so the roof colour (tag or default) comes from the material tint.
# v runs up the slope on pitched roofs; pixel row 0 is the bottom (eave side).
def courses(rows, cols, jitter, rough=0.7):
    """Slates or plain tiles: staggered courses, each shadowed where the course above overlaps it."""
    t = Tex("#e4e4e4", rough=rough, noise=0.03, w=TS, h=TS)
    y = np.arange(TS)[:, None]
    x = np.arange(TS)[None, :]
    course = y * rows // TS
    fy = (y * rows / TS) % 1
    xi = x * cols / TS + 0.5 * (course % 2) + trng.uniform(-0.12, 0.12, (rows + 1, 1))[course[:, 0]]
    t.c *= trng.normal(1, jitter, rows * cols + cols)[(course * cols + np.floor(xi) % cols).astype(int)][..., None]
    t.c *= (1 - 0.5 * np.clip((fy - 0.8) / 0.2, 0, 1))[..., None]
    t.c[(xi % 1) < 0.025] *= 0.55
    t.c *= (1 + 0.08 * fbm(TS, TS, 6))[..., None]
    return flatten(t)


def membrane():
    """Bitumen felt or single-ply membrane: 1 m sheets (8 per tile) with lapped seams, patches and water staining."""
    t = Tex("#e2e2e2", rough=0.82, noise=0.025, w=TS, h=TS)
    y = np.arange(TS)[:, None]
    fy = (y * 8 / TS) % 1
    t.c *= trng.normal(1, 0.035, 9)[y * 8 // TS][..., None]
    t.c[np.broadcast_to(fy < 0.015, (TS, TS))] *= 1.12
    t.c[np.broadcast_to((fy >= 0.015) & (fy < 0.035), (TS, TS))] *= 0.78
    for _ in range(5):  # repair patches
        u, v, w, h = trng.uniform(0, 0.85), trng.uniform(0, 0.85), trng.uniform(0.05, 0.15), trng.uniform(0.04, 0.12)
        t.mul(u, v, u + w, v + h, trng.uniform(0.85, 0.93))
    t.c *= (1 + 0.1 * fbm(TS, TS, 4))[..., None]
    t.c[fbm(TS, TS, 6) > 1.0] *= 0.88  # dried puddle stains
    return flatten(t, 0.12)


def gravel():
    t = Tex("#e2ded6", rough=0.95, noise=0.1, w=TS, h=TS)
    t.c *= trng.choice([0.7, 0.9, 1.0, 1.1], (TS, TS, 1), p=[0.1, 0.3, 0.4, 0.2])
    t.c *= (1 + 0.1 * fbm(TS, TS, 6))[..., None]
    return flatten(t)


def sedum():
    t = Tex("#5f7a38", rough=0.95, noise=0.1, w=TS, h=TS)
    a, b = fbm(TS, TS, 12, 3), fbm(TS, TS, 24, 3)
    t.c[a > 0.6] = t.c[a > 0.6] * 0.55 + hx("#8a4a3a") * 0.45  # red sedum patches
    t.c[b > 0.9] = t.c[b > 0.9] * 0.5 + hx("#a5a24e") * 0.5  # yellow-green patches
    t.c[(a < -1.1) & (b < 0)] = hx("#8a857a")  # bare gravel
    return flatten(t)


def metal():
    """Standing seam sheet: seams run up the slope every 0.5 m (tile is 6 m)."""
    t = Tex("#e0e2e4", rough=0.45, noise=0.01, w=TS, h=TS)
    x = np.arange(TS)[None, :]
    fx = (x * 12 / TS) % 1
    t.c[np.broadcast_to(fx < 0.025, (TS, TS))] *= 1.25
    t.c[np.broadcast_to((fx >= 0.025) & (fx < 0.06), (TS, TS))] *= 0.72
    t.c *= (1 + 0.05 * fbm(TS, TS, 6))[..., None]
    return flatten(t)


def glass_roof():
    """Glazed roof: 1.5 m x 1 m panes in a light frame grid (tile is 3 m)."""
    t = Tex("#9aa6a8", rough=0.06, noise=0.01, w=512, h=512)
    y = np.arange(512)[:, None]
    x = np.arange(512)[None, :]
    frame = ((x * 2 / 512) % 1 < 0.025) | ((y * 3 / 512) % 1 < 0.035)
    t.c[frame] = hx("#eceeee")
    t.r[frame] = 0.5
    return t


def condenser():
    """Rooftop condenser units from above: 1 m casings, each with a round fan guard, dark gaps between units."""
    t = Tex("#c4c7c9", rough=0.5, noise=0.02, w=128, h=128)
    y, x = np.mgrid[0:128, 0:128]
    r = np.hypot(x - 63.5, y - 63.5) / 64
    t.c[r < 0.78] = hx("#3b3f43")
    t.c[(r < 0.78) & (np.round(r * 14) % 2 == 0)] *= 1.6  # guard rings
    t.c[r < 0.16] = hx("#8d9194")
    t.c[(x < 4) | (x > 123) | (y < 4) | (y > 123)] = hx("#2a2c2e")
    return t


def solar_panel():
    """One PV panel, 1 m wide and 1.65 m up the slope: 6 x 10 dark blue cells in a light frame."""
    t = Tex("#1c2840", rough=0.15, noise=0.03, w=96, h=160)
    y, x = np.mgrid[0:160, 0:96]
    t.c[((x - 3) % 15 < 1) | ((y - 3) % 15.4 < 1)] = hx("#33415e")
    t.c[(x < 3) | (x > 92) | (y < 3) | (y > 156)] = hx("#b8bcc0")
    return t


BRICKS = {"stock": "#8f7356", "red": "#8a4834", "brown": "#6a4838"}
# Upper-floor facades are sheets of 4 bays x 2 floors; walls start at a random bay and floor of the sheet.
FACADES = {k: (sheet(lambda v=v: georgian(v)).save("facade_brick_" + k), 2.7, 3.2) for k, v in BRICKS.items()}
FACADES.update({"render": (sheet(render_wall).save("facade_render"), 3.0, 3.3),
                "stone": (sheet(stone_wall).save("facade_stone"), 3.2, 3.6),
                "modern": (sheet(modern_wall).save("facade_modern"), 3.0, 3.5),
                "glass": (sheet(glass_wall).save("facade_glass"), 1.6, 3.6),
                "concrete": (sheet(concrete_wall).save("facade_concrete"), 2.0, 3.3)})
# Windowless brickwork at true scale, for gable ends, parapets, low walls and chimneys.
PLAIN = {k: brick(v).save("wall_brick_" + k) for k, v in BRICKS.items()}
SHOPS = [shopfront(f, l).save(f"ground_shop{i}") for i, (f, l) in enumerate(
    (("#1f3a2c", "#d8c79a"), ("#1b2740", "#e8e4da"), ("#161616", "#c9a45a"), ("#5b1b24", "#efe8d8"), ("#e6e2d8", "#25272a"),
     ("#8c2a22", "#f2ead8"), ("#2f5f66", "#f0ece0"), ("#c8a53a", "#2a2622"), ("#4a4d52", "#f4f1ea")))]
GROUNDS = {"stucco": (stucco_ground().save("ground_stucco"), 2.7, 3.7), "lobby": (lobby_wall().save("ground_lobby"), 3.0, 4.5)}

# ---------------------------------------------------------------- mesh builder
class Builder:
    def __init__(self, name, uv=True):
        self.name, self.bm, self.mats = name, bmesh.new(), []
        self.uv = self.bm.loops.layers.uv.new("UVMap") if uv else None

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, pts, mat, uvs=None):
        vs = [self.bm.verts.new(p) for p in pts]
        try:
            f = self.bm.faces.new(vs)
        except ValueError:
            return
        f.material_index = self.mi(mat)
        if uvs is None and mat in UVS:
            uvs = [UVS[mat](p) for p in pts]
        if uvs and self.uv:
            for loop, u in zip(f.loops, uvs):
                loop[self.uv].uv = u

    def flat(self, rings, z, mat, down=False, uv=None):
        """Fill a polygon (outer + holes) at height z (a number or a function of the 2D point).
        uv is an optional function of the 3D point; otherwise the material's default UVs apply."""
        zf = z if callable(z) else (lambda p: z)
        pts = [p for r in rings for p in r]
        try:
            tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in r] for r in rings])
        except Exception:
            return
        for t in tris:
            a, b, c = (pts[i] for i in t)
            up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            tri = [a, b, c] if up != down else [a, c, b]
            pts3 = [(p[0], p[1], zf(p)) for p in tri]
            self.face(pts3, mat, [uv(q) for q in pts3] if uv else None)

    def box(self, c, size, mat, rot=0.0, top=None, bottom=True):
        """Axis box centred on c (x, y, z-bottom), rotated about z. top: material for the top face, with UVs in
        metres of the box's own axes. bottom=False skips the bottom face (boxes standing on a roof)."""
        sx, sy, sz = (s / 2 for s in size)
        cs, sn = math.cos(rot), math.sin(rot)
        P = lambda x, y, z: (c[0] + x * cs - y * sn, c[1] + x * sn + y * cs, c[2] + z)
        loc = [(x, y, z) for z in (0, 2 * sz) for y in (-sy, sy) for x in (-sx, sx)]
        v = [P(*q) for q in loc]
        for k, f in enumerate(((0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5))):
            if k == 0 and not bottom:
                continue
            if k == 1 and top:
                self.face([v[i] for i in f], top, [(loc[i][0] + sx, loc[i][1] + sy) for i in f])
            else:
                self.face([v[i] for i in f], mat)

    def cyl(self, c, r, h, mat, seg=8, r2=None):
        r2 = r if r2 is None else r2
        ring = lambda rr, z: [(c[0] + rr * math.cos(2 * math.pi * i / seg), c[1] + rr * math.sin(2 * math.pi * i / seg), c[2] + z) for i in range(seg)]
        lo, hi = ring(r, 0), ring(r2, h)
        for i in range(seg):
            j = (i + 1) % seg
            self.face([lo[i], lo[j], hi[j], hi[i]], mat)
        if r2 > 0:
            self.face(hi, mat)

    def limb(self, a, b, r1, r2, mat, seg=6):
        """Tapered cylinder from point a to point b."""
        ax = Vector(b) - Vector(a)
        u = ax.orthogonal().normalized()
        v = ax.normalized().cross(u)
        ring = lambda c, r: [Vector(c) + (u * math.cos(2 * math.pi * i / seg) + v * math.sin(2 * math.pi * i / seg)) * r for i in range(seg)]
        lo, hi = ring(a, r1), ring(b, r2)
        for i in range(seg):
            j = (i + 1) % seg
            self.face([lo[i], lo[j], hi[j], hi[i]], mat)

    def mesh_only(self):
        """Finish into a mesh datablock without adding an object (for instancing)."""
        ob = self.finish()
        me = ob.data
        bpy.data.objects.remove(ob)
        return me

    def finish(self, smooth=False):
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me)
        self.bm.free()
        for m in self.mats:
            me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        bpy.context.scene.collection.objects.link(ob)
        return ob


# ---------------------------------------------------------------- buildings
# Roofs that rise to one point: profile steps are (scale about the footprint's centre, height fraction).
ROOF_PROFILES = {
    "pyramidal": [(1, 0), (0.02, 1)], "dome": [(1, 0), (0.93, 0.38), (0.72, 0.72), (0.4, 0.93), (0.05, 1)],
    "onion": [(1, 0), (1.15, 0.3), (0.8, 0.65), (0.25, 0.9), (0.02, 1)],
}
RIDGED = {"hipped", "gabled", "side_hipped", "half-hipped", "gambrel", "mansard", "round"}  # built by roof_planes()
LIGHT_WALL = ["#e8e2d4", "#ddd6c6", "#d4cfc4", "#ece8de", "#cfc6b4", "#e2dccb", "#c9c4bb"]
SHOP_AMENITY = {"restaurant", "cafe", "pub", "bar", "fast_food", "bank", "pharmacy", "ice_cream", "bureau_de_change"}
COMPASS = {"N": 0, "NNE": 22.5, "NE": 45, "ENE": 67.5, "E": 90, "ESE": 112.5, "SE": 135, "SSE": 157.5, "S": 180,
           "SSW": 202.5, "SW": 225, "WSW": 247.5, "W": 270, "WNW": 292.5, "NW": 315, "NNW": 337.5}


def under(t):
    return t.get("location") in ("underground",) or num(t.get("layer"), 0) < 0


parts = [a for a in areas if a[0].get("building:part", "no") != "no" and not under(a[0])]
outlines = [a for a in areas if a[0].get("building", "no") != "no" and not under(a[0])]
part_centres = [centroid(p[1]) for p in parts]
outline_centres = [centroid(o[1]) for o in outlines]
render_list = []


def min_z(t):
    return num(t.get("min_height")) or num(t.get("building:min_level"), 0) * 3.2


def tagged_height(t):
    levels = num(t.get("building:levels"))
    return num(t.get("height")) or ((levels + num(t.get("roof:levels"), 0)) * 3.2 if levels else None)


def subtract(outer, cuts):
    """Pieces (outer, inners) of a footprint that are left after cutting other rings out of it."""
    pts, faces = [], []
    for r in [outer] + [c if signed_area(c) > 0 else c[::-1] for c in cuts]:
        faces.append(list(range(len(pts), len(pts) + len(r))))
        pts += [Vector(p) for p in r]
    v, _, tris, _, _, orig = delaunay_2d_cdt(pts, [], faces, 1, 0.01)
    edges = {(f[i], f[(i + 1) % 3]) for f, o in zip(tris, orig) if o == [0] for i in range(3)}
    nxt = {}
    for a, b in edges:  # boundary edges of the kept triangles, chained into rings
        if (b, a) not in edges:
            nxt.setdefault(a, []).append(b)
    rings = []
    while nxt:
        a, ring = next(iter(nxt)), []
        while a in nxt:
            ring.append((v[a].x, v[a].y))
            b = nxt[a].pop()
            if not nxt[a]:
                del nxt[a]
            a = b
        rings.append(ring)
    holes = [r for r in rings if signed_area(r) < 0]
    thick = lambda r: abs(signed_area(r)) > 6 and abs(signed_area(r)) / sum(math.dist(r[i - 1], r[i]) for i in range(len(r))) > 0.4
    return [(r, [h for h in holes if pip(h[0], r)]) for r in rings if signed_area(r) > 0 and thick(r)]


hidden = set()  # parts that lie inside the block drawn for their outline
for (t, outer, inners), oc in zip(outlines, outline_centres):
    inner_parts = [p for p, c in zip(parts, part_centres) if pip(c, outer)]
    covered = sum(abs(signed_area(p[1])) for p in inner_parts) / abs(signed_area(outer))
    if inner_parts and covered >= 0.6:
        # Parts that all start above ground leave the outline's ground floors unmapped: fill them as a podium.
        lowest = min(min_z(p[0]) for p in inner_parts)
        if lowest > 0.5:
            render_list.append(({k: v for k, v in t.items() if not k.startswith(("roof:", "building:levels"))} | {"height": str(lowest)}, outer, inners))
        continue
    # Parts that cover only a small piece of the outline: draw the rest of the outline too, with the parts cut out of
    # it so that nothing overlaps. Smaller outlines mapped inside this one (overlapping buildings) are cut out as well.
    # A part that starts above the ground (a bay window) is not cut out: it stays inside the outline's block.
    solid = [p for p in inner_parts if p[0].get("building:part") != "roof"]
    h, area = tagged_height(t), abs(signed_area(outer))
    hidden |= {id(p) for p in solid if min_z(p[0]) > 0.5 and not (h and (tagged_height(p[0]) or 0) > h)}
    cuts = [p[1] for p in solid if min_z(p[0]) <= 0.5]
    cuts += [o[1] for o, c in zip(outlines, outline_centres) if abs(c[0] - oc[0]) + abs(c[1] - oc[1]) < 200
             and abs(signed_area(o[1])) < area and pip(c, outer) and not any(pip(c, r) for r in inners)]
    render_list += [(t, o, i) for o, i in subtract(outer, inners + cuts)] if cuts else [(t, outer, inners)]
for part, pc in zip(parts, part_centres):
    if id(part) in hidden:
        continue
    # A smaller, lower part mapped inside this one (a set-back or a light well) is cut out, or it would be hidden.
    t, outer, inners = part
    h, area = tagged_height(t), abs(signed_area(outer))
    lower = [p[1] for p, c in zip(parts, part_centres) if h and abs(c[0] - pc[0]) + abs(c[1] - pc[1]) < 200
             and abs(signed_area(p[1])) < area and p[0].get("building:part") != "roof" and tagged_height(p[0])
             and tagged_height(p[0]) <= h + 0.05 and tagged_height(p[0]) - max(min_z(p[0]), min_z(t)) > 0.5
             and pip(c, outer) and not any(pip(c, r) for r in inners)]
    render_list += [(t, o, i) for o, i in subtract(outer, inners + lower)] if lower else [part]
shop_pts = [nodes[n] for n, t in ntags.items() if "shop" in t or t.get("amenity") in SHOP_AMENITY]

# Untagged buildings take the median height of tagged neighbours (streets here have fairly even heights).
known = [(centroid(o), tagged_height(t)) for t, o, _ in render_list if tagged_height(t)]


def neighbour_height(c, fallback):
    hs = sorted(h for p, h in known if abs(p[0] - c[0]) < 45 and abs(p[1] - c[1]) < 45 and h > 4)
    return hs[len(hs) // 2] if len(hs) >= 3 else fallback


edge_count = {}
for t, outer, inners in render_list:
    for ring in [outer] + inners:
        for i in range(len(ring)):
            k = frozenset(((round(ring[i][0], 1), round(ring[i][1], 1)), (round(ring[i - 1][0], 1), round(ring[i - 1][1], 1))))
            edge_count[k] = edge_count.get(k, 0) + 1


def party_wall(a, b):
    return edge_count.get(frozenset(((round(a[0], 1), round(a[1], 1)), (round(b[0], 1), round(b[1], 1)))), 0) > 1


def has_shop(t, outer):
    if t.get("building") in ("retail", "commercial", "kiosk", "pub", "shop") or "shop" in t or t.get("amenity") in SHOP_AMENITY:
        return True
    xs, ys = [p[0] for p in outer], [p[1] for p in outer]
    return any(min(xs) <= p[0] <= max(xs) and min(ys) <= p[1] <= max(ys) and pip(p, outer) for p in shop_pts)


def facade_style(t, h):
    """Pick an upper-floor facade texture and a tint (glTF baseColorFactor) from the tags."""
    mat = t.get("building:material", "")
    rgb = colour(t.get("building:colour")) or colour(MATERIAL_COL.get(mat))
    brownish = rgb and rgb[0] > rgb[1] > rgb[2] and sum(rgb) < 0.55
    if mat == "glass":
        return "glass", (1, 1, 1)
    if mat == "concrete":
        return "concrete", rgb or (1, 1, 1)
    if mat == "brick" or (not mat and brownish and h <= 24) or (not mat and not rgb and h < 24 and random.random() < 0.55):
        if not rgb:
            return random.choice(["stock", "stock", "red", "brown"]), (1, 1, 1)
        best = min(BRICKS, key=lambda k: sum((a - b) ** 2 for a, b in zip(colour(BRICKS[k]), rgb)))
        return best, (1, 1, 1)
    tint = rgb or colour(random.choice(LIGHT_WALL))
    tint = tuple(min(1.0, max(0.14, c * 1.12)) for c in tint)  # black cladding still shows its windows
    if mat in ("stone", "limestone", "sandstone"):
        return "stone", tint
    if h > 28 or t.get("building") == "office":
        return random.choice(["glass", "modern"]), (1, 1, 1) if not rgb else tint
    if mat in ("plaster", "render", "stucco"):
        return "render", tint
    return random.choice(["render", "stone", "modern"]), tint


def uspans(ring, bay_w, per=2, start=False):
    """Per-edge (u0, u1) in tile units (per bays to a tile): whole bays on straight walls, a continuous pattern round
    curves. With start, each straight wall begins at a random bay of the tile, so neighbouring walls differ."""
    out, prev = [], 0.0
    for i in range(len(ring)):
        pa, a, b = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
        L = math.dist(a, b)
        d1 = math.atan2(a[1] - pa[1], a[0] - pa[0])
        d2 = math.atan2(b[1] - a[1], b[0] - a[0])
        turn = abs((d2 - d1 + math.pi) % (2 * math.pi) - math.pi)
        if i > 0 and turn < math.radians(25) and L < bay_w * 3:
            u0 = prev
            u1 = u0 + L / (per * bay_w)
        else:
            nb = round(L / bay_w)
            s = random.randrange(per) / per if start else 0.0
            # A wall shorter than half a bay shows the plain pier between two bays, at true scale.
            u0, u1 = (s, s + nb / per) if nb else (-L / (2 * per * bay_w), L / (2 * per * bay_w))
        out.append((u0, u1))
        prev = u1
    return out


def offset_ring(ring, d):
    """Miter offset of a ring by d metres to the right of travel (outwards for CCW outers / CW inners)."""
    out = []
    for i in range(len(ring)):
        pa, a, b = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
        n1 = Vector((a[1] - pa[1], -(a[0] - pa[0]))).normalized()
        n2 = Vector((b[1] - a[1], -(b[0] - a[0]))).normalized()
        m = (n1 + n2)
        m = m.normalized() if m.length > 1e-6 else n1
        k = min(1 / max(m.dot(n1), 0.3), 2.5)
        out.append((a[0] + m.x * d * k, a[1] + m.y * d * k))
    return out


def ridge_frame(outer):
    """Centre, long-axis unit vectors and extents of the footprint's oriented bounding box (longest edge)."""
    cx, cy = centroid(outer)
    ea, eb = max(((outer[i - 1], outer[i]) for i in range(len(outer))), key=lambda e: math.dist(*e))
    el = math.dist(ea, eb) or 1
    u = ((eb[0] - ea[0]) / el, (eb[1] - ea[1]) / el)
    v = (-u[1], u[0])
    along = [(p[0] - cx) * u[0] + (p[1] - cy) * u[1] for p in outer]
    across = [(p[0] - cx) * v[0] + (p[1] - cy) * v[1] for p in outer]
    return cx, cy, u, v, along, across


def roof_planes(shape, hl, hd, rh, ends_free):
    """A ridged roof as planes (a, b, c): the roof's height above the eaves at (x, y) is the lowest a*x + b*y + c,
    with x along the ridge and y across it, from the middle of the footprint's bounding box (half-sizes hl, hd).
    The roof built from these always lies over the footprint, whatever its shape."""
    sides = lambda k, c=0.0: [(0, -k, k * hd + c), (0, k, k * hd + c)]  # rising at slope k from the two long sides
    ends = lambda k: [(-k, 0, k * hl), (k, 0, k * hl)]
    if shape == "gabled":
        return sides(rh / hd)
    if shape == "gambrel":  # steep up to 60% of the height over the outer 30% of the half-depth, then shallow
        k = 0.4 * rh / (0.7 * hd)
        return sides(2 * rh / hd) + sides(k, rh - k * hd)
    if shape == "mansard":  # steep sides and a flat top; in a terrace the ends are party walls
        return sides(2.5) + (ends(2.5) if ends_free else []) + [(0, 0, rh)]
    if shape == "round":  # barrel vault: chords of a half ellipse
        arc = [(hd * math.cos(math.pi * i / 8), rh * math.sin(math.pi * i / 8)) for i in range(9)]
        return [(0, (z1 - z0) / (y1 - y0), z0 - y0 * (z1 - z0) / (y1 - y0)) for (y0, z0), (y1, z1) in zip(arc, arc[1:])]
    return sides(rh / hd) + ends(rh / hd)  # hipped


def clip_half(poly, f):
    """The part of a polygon where the linear function f is >= 0."""
    out = []
    for i in range(len(poly)):
        p, q = poly[i - 1], poly[i]
        fp, fq = f(p), f(q)
        if (fp >= 0) != (fq >= 0):
            k = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k))
        if fq >= 0:
            out.append(q)
    return out


B = Builder("Buildings")
# Roof kind -> (texture, tile size in metres, default colours). Sedum keeps its own colours.
ROOF_TEXES = {
    "slate": (courses(24, 20, 0.07).save("roof_slate"), 6.0, ["#4a4d52", "#43474c", "#52555a"]),
    "tiles": (courses(30, 36, 0.1, 0.8).save("roof_tiles"), 6.0, ["#9a5a3e", "#8c4f38"]),
    "membrane": (membrane().save("roof_membrane"), 8.0, ["#8f8a83", "#9d978e", "#aaa49a", "#7f7a73", "#b8b3aa"]),
    "gravel": (gravel().save("roof_gravel"), 6.0, ["#ada596", "#b8b0a2", "#9f988b"]),
    "slabs": (paving("#dcd9d2", 16, 16, 0.03).save("roof_slabs"), 9.6, ["#b4ada2", "#c0b9ad"]),
    "sedum": (sedum().save("roof_sedum"), 8.0, ["#ffffff"]),
    "metal": (metal().save("roof_metal"), 6.0, ["#8d9296"]),
    "glass": (glass_roof().save("roof_glass"), 3.0, ["#c9dcdc"]),
}
ROOF_KIND = {"slate": "slate", "eternit": "slate", "roof_tiles": "tiles", "tiles": "tiles", "glass": "glass",
             "metal": "metal", "copper": "metal", "zinc": "metal", "steel": "metal", "lead": "metal",
             "grass": "sedum", "plants": "sedum", "gravel": "gravel", "tar_paper": "membrane", "asphalt": "membrane",
             "concrete": "slabs", "stone": "slabs"}
ROOF_MATERIAL = {"glass": "#8fbcb6", "copper": "#8fb9a2", "stone": "#c9c2b0", "concrete": "#9e9b94", "lead": "#7d8186"}


def roof_mat(t, pitched, big):
    """Roof material and tile size: roof:material picks the texture, roof:colour (or a default) tints it."""
    m = t.get("roof:material")
    # A glazed top-storey part (building:material=glass, a min_level, no roof:shape) tagged roof:material=glass
    # describes its glass walls, not its roof. At Central Saint Giles these roofs are planted, as the photo shows.
    if m == "glass" and t.get("building:material") == "glass" and t.get("building:min_level") and "roof:shape" not in t:
        m = "plants"
    kind = ROOF_KIND.get(m) or ("slate" if pitched else
                                random.choices(["membrane", "gravel", "slabs", "sedum"], [0.52, 0.29, 0.14, 0.05 if big else 0])[0])
    tex, size, defaults = ROOF_TEXES[kind]
    rgb = colour(t.get("roof:colour")) or colour(ROOF_MATERIAL.get(m)) or colour(random.choice(defaults))
    rgb = tuple(c * random.choice((0.93, 1.0)) for c in rgb)  # a little per-building variation
    return tex_mat("roof_" + kind, tex, rgb), size, kind


def slope_uvs(pts, size, off):
    """UVs in tiles for a sloped roof face: u along its (horizontal) eave edge, v up the slope."""
    a, b, c = Vector(pts[0]), Vector(pts[1]), Vector(pts[-1])
    e = Vector((b.x - a.x, b.y - a.y, 0))
    n = (b - a).cross(c - a)
    if e.length < 1e-6 or n.length < 1e-9:
        return None
    e.normalize()
    w = n.cross(e).normalized()
    if w.z < 0:
        w = -w
    return [(Vector(p).dot(e) / size + off[0], Vector(p).dot(w) / size + off[1]) for p in pts]


CORNICE = plain_mat("cornice", colour("#ddd6c6"), 0.75)
COPING = plain_mat("coping", colour("#55595e"), 0.5)
PARAPET_IN = plain_mat("parapet_inner", colour("#6b6660"), 0.9)
GUTTER = plain_mat("roof_gutter", colour("#4a4743"), 0.9)
SKYLIGHT = plain_mat("rooflight", colour("#cfd6d8"), 0.15)
CHIMNEY = tex_mat("chimney", PLAIN["red"], uv=lambda p: ((p[0] + p[1]) / 5.4, p[2] / 3.2))
POT = plain_mat("chimney_pot", colour("#a0603e"), 0.8)
PLANT = [plain_mat("roof_plant", colour(c), 0.6) for c in ("#a2a4a6", "#7f8286", "#bfbdb6")]
CONDENSER = tex_mat("roof_condenser", condenser().save("roof_condenser"))
SOLAR = tex_mat("solar_panel", solar_panel().save("solar_panel"))


def solar_rows(outer, inners, z, taken, e):
    """Rows of PV panels along e (the footprint axis nearer east-west), tilted 20 degrees to the south and kept
    clear of the roof edge and of other roof clutter. Adjacent panels in a row share one quad."""
    s = (e[1], -e[0]) if e[0] > 0 else (-e[1], e[0])  # perpendicular to the rows, pointing south
    cx, cy = centroid(outer)
    pe = [(p[0] - cx) * e[0] + (p[1] - cy) * e[1] for p in outer]
    ps = [(p[0] - cx) * s[0] + (p[1] - cy) * s[1] for p in outer]
    D, RISE, W, zl = 1.55, 0.56, 1.0, z + 0.3  # plan depth, rise and width of a panel; height of its low edge
    pt = lambda a, b: (cx + e[0] * a + s[0] * b, cy + e[1] * a + s[1] * b)
    ok = lambda q: pip(q, outer) and not any(pip(q, r) for r in inners) and all(math.dist(q, c[:2]) > c[2] for c in taken)
    b = min(ps) + 1.5
    while b + D < max(ps) - 1.5:
        cells, a = [], min(pe) + 1.0
        while a + W < max(pe) - 1.0:
            cells.append((a, all(ok(pt(a + da, b + db)) for da in (-0.5, W + 0.5) for db in (-0.5, D + 0.5))))
            a += W
        k = 0
        while k < len(cells):
            j = k
            while cells[k][1] and j + 1 < len(cells) and cells[j + 1][1]:
                j += 1
            if cells[k][1]:
                a0, a1, n = cells[k][0], cells[j][0] + W, j - k + 1
                B.face([(*pt(a0, b + D), zl), (*pt(a1, b + D), zl), (*pt(a1, b), zl + RISE), (*pt(a0, b), zl + RISE)],
                       SOLAR, [(0, 0), (n, 0), (n, 1), (0, 1)])
            k = j + 1
        b += 3.0  # row pitch, so rows do not shade each other
WALL_ROOF_UV = [(0.006, 0.98)] * 4  # plain-wall corner of a facade sheet, for gable ends
PLAIN_V = (0.97, 0.995)  # plain-wall band at the top of a facade sheet, for parapets and plain walls
n_built = 0
chimneys = set()
BUILDINGS, SKIPPED = B, Builder("skipped")
for t, outer, inners in render_list:
    # A landmark's ways still go through the generator, so every other building keeps its random choices,
    # but their generated geometry goes to a builder that is thrown away.
    B = SKIPPED if t.get("osm:way") in LANDMARKS else BUILDINGS
    # Skip buildings centred outside the model, unless they reach well into it.
    if not inside(centroid(outer)) and (TILE or max(min(p[0] - XMIN, XMAX - p[0], p[1] - YMIN, YMAX - p[1]) for p in outer) < 18):
        continue
    roof_levels = num(t.get("roof:levels"), 0)
    h = tagged_height(t)
    if h is None:
        h = neighbour_height(centroid(outer), {"house": 12, "retail": 10, "roof": 4, "kiosk": 3, "shed": 3}.get(t.get("building"), 14))
    z0 = min_z(t)
    roof_only = t.get("building") == "roof" or t.get("building:part") == "roof"
    if roof_only and not t.get("min_height") and not t.get("building:min_level"):
        z0 = max(z0, h - (num(t.get("roof:height")) or (num(t.get("roof:levels"), 0) * 3.0) or 0.3) - 0.3)
    if h - z0 < 0.3:
        continue
    shape = t.get("roof:shape", "flat")
    # Inferred, not tagged: low-rise brick houses and terraces here have shallow slate roofs that OSM rarely maps.
    inferred = "roof:shape" not in t and z0 < 0.5 and h <= 22 and \
        (t.get("building") in ("house", "terrace") or t.get("building:material") == "brick")
    if inferred:
        shape = "gabled"
    area = abs(signed_area(outer))
    cx, cy, ru, rv, along, across = ridge_frame(outer)
    length, depth = max(along) - min(along), max(across) - min(across) or 1
    fill = area / (length * depth)  # 1 for rectangles; low for L, U and irregular footprints
    prof = ROOF_PROFILES.get(shape) if not inners and fill >= 0.72 else None
    # A ridged roof fits any footprint; an inferred one is kept to simple, near-rectangular footprints.
    ridged = shape in RIDGED and not inners and (fill >= 0.85 or not inferred)
    skillion = shape == "skillion" and not inners and t.get("roof:direction") is not None
    pitched = bool(prof or ridged or skillion)
    rh = (num(t.get("roof:height")) or (roof_levels * 3.0 if roof_levels else (2.2 if inferred else 3.0))) if pitched else 0
    # building:levels counts the storeys below the roof, so a roof without levels of its own goes on top of them.
    if pitched and "height" not in t and num(t.get("building:levels")) and not roof_levels:
        h += rh
    rh = min(rh, (h - z0) * (1.0 if t.get("roof:height") else 0.6))  # a tagged roof:height may be the whole part
    zw = h - rh
    body = zw - z0
    plain = t.get("building:part") == "roof" or t.get("building") in ("roof", "kiosk", "shed") or body < 2.6
    flat_top = not pitched
    if ridged:
        # Ridge on the long axis, except terraced houses (long sides are party walls) or roof:orientation=across.
        longest = max(((outer[i - 1], outer[i]) for i in range(len(outer))), key=lambda e: math.dist(*e))
        orient = t.get("roof:orientation")
        terraced = orient == "across" or (orient != "along" and party_wall(*longest))
        if (depth > length) != terraced:
            ru, rv, along, across, length, depth = rv, (-ru[0], -ru[1]), across, [-a for a in along], depth, length
        mx, my = (min(along) + max(along)) / 2, (min(across) + max(across)) / 2
        planes = roof_planes(shape, length / 2, depth / 2, rh, not terraced)
        # Footprint points in the roof's frame (x along the ridge, y across), and back again.
        local = lambda p: ((p[0] - cx) * ru[0] + (p[1] - cy) * ru[1] - mx, (p[0] - cx) * rv[0] + (p[1] - cy) * rv[1] - my)
        world = lambda q: (cx + ru[0] * (q[0] + mx) + rv[0] * (q[1] + my), cy + ru[1] * (q[0] + mx) + rv[1] * (q[1] + my))
    par = 0.0 if plain or not flat_top else (0.9 if body > 7 else 0.4)

    style, tint = facade_style(t, h)
    (utex, ubay, ufh) = FACADES[style]
    umat = tex_mat("facade_" + style, utex, tint)
    pmat = tex_mat("wall_" + style, PLAIN[style]) if style in PLAIN else umat

    def plain_face(pts, uvs):
        """A windowless wall face. Brickwork is drawn at true scale; other walls take uvs, a plain part of their sheet."""
        if style in PLAIN:
            uvs = [(math.dist(q[:2], pts[0][:2]) / (2 * ubay), q[2] / ufh) for q in pts]
        B.face(pts, pmat, uvs)

    gkind = None
    if z0 < 0.5 and not plain and body > 6:
        if has_shop(t, outer):
            gkind = "shop"
        elif style in BRICKS and h <= 24:
            gkind = "stucco"
        elif style in ("glass", "modern", "concrete") and h > 12:
            gkind = "lobby"
    if gkind == "shop":
        k, gbay, gh = random.randrange(len(SHOPS)), 3.0, 4.3
        gmat = tex_mat(f"ground_shop{k}", SHOPS[k])  # a material per shopfront: materials are shared by name
    elif gkind:
        (gtex, gbay, gh) = GROUNDS[gkind]
        gmat = tex_mat("ground_" + gkind, gtex)
    zg = z0 + gh if gkind else z0
    zt = zw - par  # top of the floor grid; parapet above
    nfl = max(1, round((zt - zg) / ufh))
    fh = (zt - zg) / nfl

    roof, rsize, rkind = roof_mat(t, pitched, area > 300 and h < 40)  # sedum: big, low roofs
    roff = (random.random(), random.random())
    roof_uv = lambda q: (((q[0] - cx) * ru[0] + (q[1] - cy) * ru[1]) / rsize + roff[0],
                         ((q[0] - cx) * rv[0] + (q[1] - cy) * rv[1]) / rsize + roff[1])
    if skillion:
        ang = math.radians(COMPASS.get(t["roof:direction"].upper(), num(t["roof:direction"], 0)))
        dvec = (math.sin(ang), math.cos(ang))  # direction the roof slopes down towards
        proj_d = [p[0] * dvec[0] + p[1] * dvec[1] for p in outer]
        lo_d, hi_d = min(proj_d), max(proj_d)
        top_z = lambda p: zw + rh * (hi_d - (p[0] * dvec[0] + p[1] * dvec[1])) / ((hi_d - lo_d) or 1)
        k_slope = math.hypot(1, rh / ((hi_d - lo_d) or 1))
        roof_uv = lambda q: ((q[0] * dvec[1] - q[1] * dvec[0]) / rsize + roff[0],
                             -(q[0] * dvec[0] + q[1] * dvec[1]) * k_slope / rsize + roff[1])
    else:
        top_z = lambda p: zw

    v0 = random.choice((0.0, 0.5))  # start on either floor of the 2-floor facade sheet
    p0, p1 = PLAIN_V
    for ring in [outer] + inners:
        uu = uspans(ring, ubay, 4, start=True)
        gu = uspans(ring, gbay) if gkind else None
        for i in range(len(ring)):
            a, b = ring[i], ring[(i + 1) % len(ring)]
            ta, tb = top_z(a), top_z(b)
            if max(ta, tb) - z0 < 0.01:  # a roof with no wall under it
                continue
            if plain:
                u0, u1 = 0.0, 0.01
                plain_face([(*a, z0), (*b, z0), (*b, tb), (*a, ta)], [(u0, p0), (u1, p0), (u1, p1), (u0, p1)])
                continue
            if gkind:
                g0, g1 = gu[i]
                B.face([(*a, z0), (*b, z0), (*b, zg), (*a, zg)], gmat, [(g0, 0), (g1, 0), (g1, 1), (g0, 1)])
            u0, u1 = uu[i]
            B.face([(*a, zg), (*b, zg), (*b, tb - par), (*a, ta - par)], umat,
                   [(u0, v0), (u1, v0), (u1, v0 + (tb - par - zg) / fh / 2), (u0, v0 + (ta - par - zg) / fh / 2)])
            if par:
                plain_face([(*a, zt), (*b, zt), (*b, zw), (*a, zw)], [(u0, p0), (u1, p0), (u1, p1), (u0, p1)])
        if par and body > 5:  # cornice / coping band round the top
            glassy = style in ("glass", "modern")
            d, ch, cm = (0.08, 0.2, COPING) if glassy else (0.28, 0.35, CORNICE)
            off = offset_ring(ring, d)
            for i in range(len(ring)):
                j = (i + 1) % len(ring)
                a, b, oa, ob = ring[i], ring[j], off[i], off[j]
                if party_wall(a, b):
                    continue
                B.face([(*a, zw - ch), (*oa, zw - ch), (*ob, zw - ch), (*b, zw - ch)], cm)
                B.face([(*oa, zw - ch), (*oa, zw + 0.05), (*ob, zw + 0.05), (*ob, zw - ch)], cm)
                B.face([(*oa, zw + 0.05), (*a, zw + 0.05), (*b, zw + 0.05), (*ob, zw + 0.05)], cm)
        if gkind in ("shop", "stucco"):  # projecting band over the ground floor
            off = offset_ring(ring, 0.14)
            for i in range(len(ring)):
                j = (i + 1) % len(ring)
                a, b, oa, ob = ring[i], ring[j], off[i], off[j]
                if party_wall(a, b) or math.dist(a, b) < 1.5:
                    continue
                B.face([(*a, zg - 0.22), (*oa, zg - 0.22), (*ob, zg - 0.22), (*b, zg - 0.22)], CORNICE)
                B.face([(*oa, zg - 0.22), (*oa, zg), (*ob, zg), (*ob, zg - 0.22)], CORNICE)
                B.face([(*oa, zg), (*a, zg), (*b, zg), (*ob, zg)], CORNICE)
        if par:  # inner face and top of the parapet, and a darker gutter strip along its foot
            inn, gut = offset_ring(ring, -0.25), offset_ring(ring, -0.8)
            for i in range(len(ring)):
                j = (i + 1) % len(ring)
                a, b, ia, ib, ga, gb = ring[i], ring[j], inn[i], inn[j], gut[i], gut[j]
                B.face([(*ia, zw), (*ib, zw), (*ib, zt), (*ia, zt)], PARAPET_IN)
                B.face([(*a, zw), (*b, zw), (*ib, zw), (*ia, zw)], COPING)
                B.face([(*ia, zt + 0.015), (*ib, zt + 0.015), (*gb, zt + 0.015), (*ga, zt + 0.015)], GUTTER)
    if z0 > 0.5:
        B.flat([outer] + inners, z0, umat, down=True)
    if ridged:
        loc = [local(p) for p in outer]
        # The footprint is cut into triangles first: clipping is only exact for convex shapes.
        tris = [[loc[k] for k in tri] for tri in tessellate_polygon([[Vector((*q, 0)) for q in loc]])]
        for i, (pa, pb, pc) in enumerate(planes):  # each plane roofs the part of the footprint where it is the lowest
            g = math.hypot(pa, pb)  # slope: UVs run along the eaves and up the slope
            ex, ey, up = (-pb / g, pa / g, math.hypot(1, g) / g) if g > 1e-6 else (1.0, 0.0, 0.0)
            for reg in tris:
                for j, (qa, qb, qc) in enumerate(planes):
                    if j != i and len(reg) >= 3:
                        reg = clip_half(reg, lambda q: (qa - pa) * q[0] + (qb - pb) * q[1] + qc - pc)
                if len(reg) < 3 or abs(signed_area(reg)) < 0.01:
                    continue
                B.flat([[world(q) for q in reg]], lambda p: zw + pa * local(p)[0] + pb * local(p)[1] + pc, roof,
                       uv=lambda q: ((local(q)[0] * ex + local(q)[1] * ey) / rsize + roff[0],
                                     ((pa * local(q)[0] + pb * local(q)[1]) * up if up else local(q)[1]) / rsize + roff[1]))
        rise = lambda p: max(0.0, min(pa * q[0] + pb * q[1] + pc for q in [local(p)] for pa, pb, pc in planes))
        for i in range(len(outer)):  # walls from the eaves up to the roof (gable ends), split where roof planes meet
            a, b = outer[i], outer[(i + 1) % len(outer)]
            la, lb = local(a), local(b)
            ts = {0.0, 1.0}
            for j, (pa, pb, pc) in enumerate(planes):
                for qa, qb, qc in planes[:j]:
                    fa, fb = ((pa - qa) * q[0] + (pb - qb) * q[1] + pc - qc for q in (la, lb))
                    if (fa > 0) != (fb > 0):
                        ts.add(fa / (fa - fb))
            pts = [(a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k) for k in sorted(ts)]
            for p, q in zip(pts, pts[1:]):
                top = [(*c, zw + rise(c)) for c in (q, p) if rise(c) > 0.02]
                if top:
                    plain_face([(*p, zw), (*q, zw)] + top, WALL_ROOF_UV[:2 + len(top)])
    elif prof:
        rings = [[(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k) for p in outer] for k, _ in prof]
        zs = [zw + rh * f for _, f in prof]
        for r in range(len(rings) - 1):
            lo, hi = rings[r], rings[r + 1]
            for i in range(len(outer)):
                j = (i + 1) % len(outer)
                quad = [(*lo[i], zs[r]), (*lo[j], zs[r]), (*hi[j], zs[r + 1]), (*hi[i], zs[r + 1])]
                B.face(quad, roof, slope_uvs(quad, rsize, roff))
        B.flat([rings[-1]], zs[-1], roof, uv=roof_uv)
    else:
        B.flat([outer] + inners, (lambda p: top_z(p) - par) if skillion else zt, roof, uv=roof_uv)
    # Rooftop clutter on large flat roofs, aligned with the footprint: plant, skylights and a lift overrun on tall ones.
    taken = []  # (x, y, radius) of each item, kept clear by later items
    rot = math.atan2(ru[1], ru[0])

    def fits(px, py, hx, hy):
        """A box of half-sizes hx, hy along the footprint's axes lies on the roof: corners, edges and centre."""
        pts = [(px + ru[0] * dx + rv[0] * dy, py + ru[1] * dx + rv[1] * dy) for dx in (-hx, 0, hx) for dy in (-hy, 0, hy)]
        return all(pip(c, outer) for c in pts) and not any(pip(c, r) for r in inners for c in pts)

    if flat_top and not plain and area > 150:
        n_box = min(5, int(area // 180) + 1)
        for k in range(n_box + (1 if h > 20 else 0)):
            lift = k == n_box
            if lift:
                sx, sy, sz, mat = 3.0, 2.6, random.uniform(2.5, 3.5), PARAPET_IN
            elif random.random() < 0.45:
                sx, sy, sz, mat = random.uniform(1.0, 2.5), random.uniform(1.0, 4.0), 0.4, SKYLIGHT
            else:
                sx, sy, sz, mat = random.uniform(1.5, 4.5), random.uniform(1.5, 3.5), random.uniform(0.8, 2.2), random.choice(PLANT)
            spread = 0.3 if lift else 0.7
            px = cx + ru[0] * random.uniform(min(along), max(along)) * spread + rv[0] * random.uniform(min(across), max(across)) * spread
            py = cy + ru[1] * random.uniform(min(along), max(along)) * spread + rv[1] * random.uniform(min(across), max(across)) * spread
            if fits(px, py, sx / 2 + 1, sy / 2 + 1):
                B.box((px, py, zt), (sx, sy, sz), mat, rot)
                taken.append((px, py, math.hypot(sx, sy) / 2 + 0.8))
    if flat_top and not plain and area > 400 and random.random() < 0.4:  # a row of rooflights along the long axis
        a0, a1 = min(along) + 5, max(along) - 5
        k = 0
        while a0 + k * 9 < a1 and k < 5:
            px, py = cx + ru[0] * (a0 + k * 9), cy + ru[1] * (a0 + k * 9)
            if fits(px, py, 2.3, 1.3):
                B.box((px, py, zt), (4.0, 2.0, 0.4), SKYLIGHT, rot)
                taken.append((px, py, 3.0))
            k += 1
    # Plant clusters: rows of 1 m condenser units, each cluster one box with a fan-grille top.
    if flat_top and not plain and area > 60 and random.random() < 0.7:
        for _ in range(min(4, 1 + int(area // 400))):
            nu, nv = random.randint(1, 4), random.randint(1, 2)
            a_, b_ = random.uniform(min(along), max(along)) * 0.75, random.uniform(min(across), max(across)) * 0.75
            px, py = cx + ru[0] * a_ + rv[0] * b_, cy + ru[1] * a_ + rv[1] * b_
            if fits(px, py, nu / 2 + 0.8, nv / 2 + 0.8) \
                    and all(math.dist((px, py), c[:2]) > c[2] + math.hypot(nu, nv) / 2 for c in taken):
                B.box((px, py, zt), (nu, nv, 1.0), random.choice(PLANT), rot, top=CONDENSER, bottom=False)
                taken.append((px, py, math.hypot(nu, nv) / 2 + 0.8))
    # PV panels on some larger flat roofs: whole buildings only (parts make up landmarks like the British Museum),
    # not planted or glazed roofs.
    if flat_top and not plain and area > 200 and "building" in t and random.random() < 0.15 \
            and rkind not in ("sedum", "glass"):
        solar_rows(outer, inners, zt, taken, ru if abs(ru[0]) > abs(rv[0]) else rv)
    # Chimney stacks on the party walls of brick houses, one per shared wall.
    if style in BRICKS and h <= 20 and not plain:
        base = zt if flat_top else zw
        for i in range(len(outer)):
            a, b = outer[i - 1], outer[i]
            L = math.dist(a, b)
            key = (round((a[0] + b[0]) / 2, 1), round((a[1] + b[1]) / 2, 1))
            if L < 4 or not party_wall(a, b) or key in chimneys or random.random() > 0.65:
                continue
            chimneys.add(key)
            rot = math.atan2(b[1] - a[1], b[0] - a[0])
            cl = min(1.6, L * 0.3)
            ch = (zw + rh - base) + random.uniform(0.7, 1.2)
            B.box((key[0], key[1], base), (cl, 0.6, ch), CHIMNEY, rot)
            for k in range(max(1, int(cl / 0.5))):
                d = -cl / 2 + 0.25 + k * 0.5
                B.cyl((key[0] + math.cos(rot) * d, key[1] + math.sin(rot) * d, base + ch), 0.1, 0.35, POT, seg=5)
    n_built += 1
B = BUILDINGS
SKIPPED.bm.free()
for fn in dict.fromkeys(LANDMARKS.values()):
    first = next(w for w, f in LANDMARKS.items() if f is fn)
    if first not in ways or not coords(ways[first]) or not inside(centroid(coords(ways[first]))):
        continue
    fn(B, {w: (wtags[w], coords(ways[w])) for w, f in LANDMARKS.items() if f is fn and w in ways}, types.SimpleNamespace(**globals()))
B.finish()
print("buildings:", n_built)

# ---------------------------------------------------------------- ground, grass, paved areas
ASPHALT = tex_mat("asphalt", noise_tex("#4a4b4d", 0.06, 0.06).save("asphalt"), uv=lambda p: (p[0] / 16, p[1] / 16))
PAVEMENT = tex_mat("pavement", paving("#a29e96", 8, 12).save("pavement"), uv=lambda p: (p[0] / 7.2, p[1] / 7.2))
PAVING = tex_mat("paving", paving("#b2aa9c", 12, 12, 0.06).save("paving"), uv=lambda p: (p[0] / 8.4, p[1] / 8.4))
YARD = tex_mat("yard", noise_tex("#7b776f", 0.05, 0.1).save("yard"), uv=lambda p: (p[0] / 20, p[1] / 20))
PATH_GRAVEL = tex_mat("path_gravel", ROOF_TEXES["gravel"][0], colour("#a38c6a"), uv=lambda p: (p[0] / 6, p[1] / 6))
GRASS = tex_mat("grass", noise_tex("#4f6e30", 0.1, 0.14, 1.0, cells=10).save("grass"), uv=lambda p: (p[0] / 20, p[1] / 20))
WHITE = plain_mat("paint_white", colour("#e8e8e2"), 0.6)
YELLOW = plain_mat("paint_yellow", colour("#e0b020"), 0.6)
KERB = plain_mat("kerb", colour("#c4c0b8"), 0.8)

# Flat ground layers, bottom to top. Layers that overlap need clear height steps, or they z-fight from a distance.
# All carriageways share one height: they use the same material and world-space UVs, so overlaps cannot show.
ZL = {"pavement": 0.02, "square": 0.04, "garden_path": 0.06, "grass": 0.08, "path": 0.10, "road_area": 0.12,
      "road": 0.14, "marking": 0.16, "crossing": 0.18}
CAR = {"motorway": 14, "trunk": 12, "primary": 11, "secondary": 10, "tertiary": 8.5, "unclassified": 7,
       "residential": 7, "living_street": 6, "service": 4.5, "busway": 7}
G = Builder("Ground")
G.face([(XMIN, YMIN, 0), (XMAX, YMIN, 0), (XMAX, YMAX, 0), (XMIN, YMAX, 0)], YARD)
OUTER = plain_mat("outer_ground", colour("#4a4946"), 1.0)
WATER = plain_mat("water", colour("#3d5560"), 0.15)
for x0, y0, x1, y1 in () if TILE else ((-4000, -4000, 4000, YMIN), (-4000, YMAX, 4000, 4000), (-4000, YMIN, XMIN, YMAX), (XMAX, YMIN, 4000, YMAX)):
    G.face([(x0, y0, -0.05), (x1, y0, -0.05), (x1, y1, -0.05), (x0, y1, -0.05)], OUTER)
def in_bbox(ring):
    """A ring clipped to the model's bbox, so parks and squares do not stick out past the ground."""
    for f in (lambda p: p[0] - XMIN, lambda p: XMAX - p[0], lambda p: p[1] - YMIN, lambda p: YMAX - p[1]):
        ring = clip_half(ring, f)
    return ring


for t, outer, inners in areas:
    if not inside(centroid(outer)) and not TILE:
        continue
    outer, inners = in_bbox(outer), [r for r in map(in_bbox, inners) if len(r) >= 3]
    if len(outer) < 3 or abs(signed_area(outer)) < 1:
        continue
    if t.get("natural") == "water" or t.get("waterway") == "riverbank":
        G.flat([outer] + inners, ZL["grass"], WATER)
    elif t.get("leisure") in ("park", "garden") or t.get("landuse") == "grass" or t.get("natural") in ("grassland", "scrub"):
        if t.get("leisure") == "garden" and t.get("access") == "private" and not inners:
            G.flat([outer], ZL["garden_path"], PATH_GRAVEL)
            G.flat([offset_ring(outer, -5)], ZL["grass"], GRASS)
        else:
            G.flat([outer] + inners, ZL["grass"], GRASS)
    elif t.get("area:highway") in CAR:
        G.flat([outer] + inners, ZL["road_area"], ASPHALT)
    elif t.get("highway") == "pedestrian" or t.get("area:highway") in ("pedestrian", "footway") or t.get("place") == "square":
        G.flat([outer] + inners, ZL["square"], PAVING)

# ---------------------------------------------------------------- roads
PATHS = {"pedestrian": 6, "footway": 2.2, "path": 2, "steps": 2.5, "cycleway": 2}
MARKED = {"primary", "secondary", "tertiary", "unclassified", "residential", "trunk"}


def clip(a, b):
    """Liang-Barsky clip of segment a-b to the bbox."""
    t0, t1 = 0.0, 1.0
    dx, dy = b[0] - a[0], b[1] - a[1]
    for p, q in ((-dx, a[0] - XMIN), (dx, XMAX - a[0]), (-dy, a[1] - YMIN), (dy, YMAX - a[1])):
        if p == 0:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                t0 = max(t0, r)
            else:
                t1 = min(t1, r)
    if t0 > t1:
        return None
    return (a[0] + t0 * dx, a[1] + t0 * dy), (a[0] + t1 * dx, a[1] + t1 * dy)


def strip(bld, a, b, hw, z, mat, off=0.0, uv=False):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy)
    if L < 1e-3:
        return
    nx, ny = -dy / L, dx / L
    lo, hi = off - hw, off + hw
    bld.face([(a[0] + nx * lo, a[1] + ny * lo, z), (b[0] + nx * lo, b[1] + ny * lo, z),
              (b[0] + nx * hi, b[1] + ny * hi, z), (a[0] + nx * hi, a[1] + ny * hi, z)], mat)


def disc(bld, c, r, z, mat, seg=12):
    bld.face([(c[0] + r * math.cos(2 * math.pi * i / seg), c[1] + r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)], mat)


def road_ok(t):
    return t.get("tunnel") in (None, "no") and num(t.get("layer"), 0) >= 0 and t.get("area") != "yes" and t.get("indoor") != "yes"


def road_width(t):
    w = num(t.get("width"))
    if w:
        return w
    lanes = num(t.get("lanes"))
    hw = t.get("highway")
    if hw in CAR and lanes:
        return max(lanes * 3.3, 4.0)
    return CAR.get(hw) or PATHS.get(hw)


car_ways = {w: t for w, t in wtags.items() if t.get("highway") in CAR and road_ok(t) and len(ways[w]) > 1}
node_roads, degree = {}, {}
for w in car_ways:
    ids = ways[w]
    for i, n in enumerate(ids):
        degree[n] = degree.get(n, 0) + (i > 0) + (i < len(ids) - 1)
    for n in set(ids):
        node_roads.setdefault(n, []).append(w)
junctions = {n for n, k in degree.items() if k > 2}  # where three or more road arms meet (not mere way splits)


# ---------------------------------------------------------------- carriageways as chains
# Ways are joined into chains through nodes where only two car ways meet, so edges and lane lines run on unbroken
# where OSM splits a road (a lane count change, a bus lane, a bridge). Each way's carriageway sits across its OSM
# line as its placement tag says, with lanes counted from the left in the way's direction; with no tag the line is
# the middle. Offsets u are to the right of the chain's direction.
def lane_edges(t):
    """(left, right, lanes) of a way's carriageway: offsets from its OSM line, in the way's own direction."""
    W = road_width(t)
    lanes = max(1, int(num(t.get("lanes")) or (1 if t.get("oneway") in ("yes", "-1") else 2)))
    lw = W / lanes
    kind, _, k = (t.get("placement:forward") or t.get("placement") or "").partition(":")
    k, left = num(k), -W / 2
    if k and 1 <= k <= lanes:
        left = {"left_of": -(k - 1) * lw, "middle_of": -(k - 0.5) * lw, "right_of": -k * lw}.get(kind, left)
    return left, left + W, lanes


def travel(w):  # +1 along the way, -1 against it, 0 both ways
    o = car_ways[w].get("oneway")
    return 1 if o == "yes" else -1 if o == "-1" else 0


way_ends = {}
for w in car_ways:
    if ways[w][0] != ways[w][-1]:
        for n in (ways[w][0], ways[w][-1]):
            way_ends.setdefault(n, []).append(w)


def extend(chain, used):
    """Grow chain [(way, reversed)] at its tail through nodes where it meets exactly one other way end-on."""
    while True:
        w, rev = chain[-1]
        tail = ways[w][0] if rev else ways[w][-1]
        others = [o for o in way_ends.get(tail, []) if o != w]
        if degree.get(tail) != 2 or len(others) != 1 or others[0] in used:
            return chain
        o = others[0]
        orev = ways[o][-1] == tail
        if travel(w) * (-1 if rev else 1) != travel(o) * (-1 if orev else 1):
            return chain  # a one-way piece meeting a two-way one, or one-way pieces facing each other
        used.add(o)
        chain.append((o, orev))


chains, used = [], set()
for w in car_ways:
    if w in used:
        continue
    used.add(w)
    back = extend([(w, True)], used)
    chain = [(o, not r) for o, r in reversed(back[1:])] + [(w, False)]
    chains.append(extend(chain, used))

# Per chain: points, per-point lateral edges (averaged where ways meet, so a change of placement tapers),
# per-segment way and lane count, and miter normals.
roads = []  # dicts: pts, nrm (scaled miter normals), left, right, seg (way, lanes) per segment, s (distance)
for chain in chains:
    pts, seg, lat = [], [], []
    for w, rev in chain:
        ids = [n for n in ways[w] if n in nodes]
        ids = ids[::-1] if rev else ids
        l, r, lanes = lane_edges(car_ways[w])
        if rev:
            l, r = -r, -l
        for n in ids:
            p = nodes[n]
            if pts and math.dist(p, pts[-1]) < 0.05:
                continue
            if pts:
                seg.append((w, lanes))
                lat.append((l, r))
            pts.append(p)
    if len(pts) < 2:
        continue
    d = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(pts, pts[1:])]
    rn = [(y, -x) for x, y in d]  # right normals
    nrm, left, right = [], [], []
    for i in range(len(pts)):
        js = [j for j in (i - 1, i) if 0 <= j < len(seg)]
        mx, my = sum(rn[j][0] for j in js), sum(rn[j][1] for j in js)
        L = math.hypot(mx, my) or 1
        mx, my = mx / L, my / L
        k = 1 / max(mx * rn[js[-1]][0] + my * rn[js[-1]][1], 0.5)  # miter, limited at sharp bends
        nrm.append((mx * k, my * k))
        left.append(sum(lat[j][0] for j in js) / len(js))
        right.append(sum(lat[j][1] for j in js) / len(js))
    s = [0.0]
    for a, b in zip(pts, pts[1:]):
        s.append(s[-1] + math.dist(a, b))
    roads.append({"pts": pts, "nrm": nrm, "left": left, "right": right, "seg": seg, "s": s})

# Spatial index of carriageway bodies and end caps, to keep one road's lines off another road's surface.
CELL = 25
body_grid, cap_grid = {}, {}
for ci, rd in enumerate(roads):
    P, l, r = rd["pts"], rd["left"], rd["right"]
    for j in range(len(P) - 1):
        a, b = P[j], P[j + 1]
        reach = max(abs(l[j]), abs(r[j]), abs(l[j + 1]), abs(r[j + 1]))
        for gx in range(int((min(a[0], b[0]) - reach) // CELL), int((max(a[0], b[0]) + reach) // CELL) + 1):
            for gy in range(int((min(a[1], b[1]) - reach) // CELL), int((max(a[1], b[1]) + reach) // CELL) + 1):
                body_grid.setdefault((gx, gy), []).append((ci, j))
    for i in (0, len(P) - 1):
        c = (P[i][0] + rd["nrm"][i][0] * (l[i] + r[i]) / 2, P[i][1] + rd["nrm"][i][1] * (l[i] + r[i]) / 2)
        rad = (r[i] - l[i]) / 2
        cap_grid.setdefault((int(c[0] // CELL), int(c[1] // CELL)), []).append((ci, c, rad))


def covered(p, ci, margin, caps):
    """Is p on another carriageway (grown by margin)?"""
    gx, gy = int(p[0] // CELL), int(p[1] // CELL)
    for cj, j in body_grid.get((gx, gy), ()):
        if cj == ci:
            continue
        rd = roads[cj]
        a, b = rd["pts"][j], rd["pts"][j + 1]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L2 = dx * dx + dy * dy
        t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / L2
        if not 0 <= t <= 1:
            continue
        u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / math.sqrt(L2)
        lo = rd["left"][j] + (rd["left"][j + 1] - rd["left"][j]) * t
        hi = rd["right"][j] + (rd["right"][j + 1] - rd["right"][j]) * t
        if lo - margin < u < hi + margin:
            return True
    if caps:
        for x in (gx - 1, gx, gx + 1):
            for y in (gy - 1, gy, gy + 1):
                for cj, c, rad in cap_grid.get((x, y), ()):
                    if cj != ci and math.dist(p, c) < rad + margin:
                        return True
    return False


def samples(rd, j, step):
    """Points along segment j as (t, along): every `step` metres plus where it crosses the tile edge."""
    a, b = rd["pts"][j], rd["pts"][j + 1]
    L = rd["s"][j + 1] - rd["s"][j]
    n = max(1, math.ceil(L / step)) if step else 1
    ts = {k / n for k in range(n + 1)}
    c = clip(a, b)
    if c:
        for q in c:
            ts.add(math.dist(a, q) / L)
    return sorted(ts)


def at(rd, j, t, u):
    """The point u to the right of the chain at t along segment j (miter normals blended along the segment)."""
    a, b = rd["pts"][j], rd["pts"][j + 1]
    na, nb = rd["nrm"][j], rd["nrm"][j + 1]
    nx, ny = na[0] + (nb[0] - na[0]) * t, na[1] + (nb[1] - na[1]) * t
    return (a[0] + (b[0] - a[0]) * t + nx * u, a[1] + (b[1] - a[1]) * t + ny * u)


def lat(rd, j, t, side):
    v = rd[side]
    return v[j] + (v[j + 1] - v[j]) * t


def ribbon(bld, rd, j, z, mat, ulo, uhi, step=None, keep=None):
    """Quads across [ulo(t), uhi(t)] along segment j; keep(t, s) chooses which pieces to draw."""
    ts = samples(rd, j, step)
    for t0, t1 in zip(ts, ts[1:]):
        tm = (t0 + t1) / 2
        if not inside(at(rd, j, tm, 0)) or (keep and not keep(tm, rd["s"][j] + (rd["s"][j + 1] - rd["s"][j]) * tm)):
            continue
        p = [at(rd, j, t0, uhi(t0)), at(rd, j, t1, uhi(t1)), at(rd, j, t1, ulo(t1)), at(rd, j, t0, ulo(t0))]
        bld.face([(x, y, z) for x, y in p], mat)


def caps(bld, rd, z, mat, grow=0.0):
    for i in (0, len(rd["pts"]) - 1):
        l, r = rd["left"][i], rd["right"][i]
        c = (rd["pts"][i][0] + rd["nrm"][i][0] * (l + r) / 2, rd["pts"][i][1] + rd["nrm"][i][1] * (l + r) / 2)
        if inside(c):
            disc(bld, c, (r - l) / 2 + grow, z, mat)


# Pavements: a band either side of every street, under the carriageway (hidden under buildings).
for rd in roads:
    for j, (w, _) in enumerate(rd["seg"]):
        if car_ways[w].get("highway") == "service":
            continue
        sw = 3.0 if car_ways[w].get("highway") in ("primary", "secondary", "trunk") else 2.2
        ribbon(G, rd, j, ZL["pavement"], PAVEMENT, lambda t, j=j: lat(rd, j, t, "left") - sw,
               lambda t, j=j: lat(rd, j, t, "right") + sw)
    if car_ways[rd["seg"][0][0]].get("highway") != "service":
        caps(G, rd, ZL["pavement"], PAVEMENT, 2.6)
G.finish()

R = Builder("Roads")
P = Builder("Paths")
M = Builder("Markings", uv=False)
for rd in roads:
    for j in range(len(rd["seg"])):
        ribbon(R, rd, j, ZL["road"], ASPHALT, lambda t, j=j: lat(rd, j, t, "left"), lambda t, j=j: lat(rd, j, t, "right"))
    caps(R, rd, ZL["road"], ASPHALT)
for w, t in wtags.items():
    hw = t.get("highway")
    if hw not in PATHS or not road_ok(t) or (hw == "footway" and t.get("footway") in ("sidewalk", "crossing")):
        continue
    mat = ASPHALT if hw == "cycleway" else PAVING
    pts = [nodes[n] for n in ways[w] if n in nodes]
    for a, b in zip(pts, pts[1:]):
        c = clip(a, b)
        if c:
            strip(P, c[0], c[1], road_width(t) / 2, ZL["path"], mat)
            disc(P, c[0], road_width(t) / 2, ZL["path"], mat)
            disc(P, c[1], road_width(t) / 2, ZL["path"], mat)

# Lane markings, drawn along the chains in 1.5 m pieces: kerb edges run until they meet another carriageway;
# double yellow lines and dashed lane lines stop 1 m short of other carriageways and junctions.
for ci, rd in enumerate(roads):
    for j, (w, lanes) in enumerate(rd["seg"]):
        if car_ways[w].get("highway") not in MARKED:
            continue
        L = lambda t, j=j: lat(rd, j, t, "left")
        Rt = lambda t, j=j: lat(rd, j, t, "right")
        clear = lambda u, margin, caps_: (lambda t, s: not covered(at(rd, j, t, u(t)), ci, margin, caps_))
        for u in (lambda t: L(t) + 0.1, lambda t: Rt(t) - 0.1):
            ribbon(M, rd, j, ZL["marking"], KERB, lambda t, u=u: u(t) - 0.12, lambda t, u=u: u(t) + 0.12, 1.5,
                   clear(u, -0.2, False))
        for u in (lambda t: L(t) + 0.35, lambda t: L(t) + 0.55, lambda t: Rt(t) - 0.35, lambda t: Rt(t) - 0.55):
            ribbon(M, rd, j, ZL["marking"], YELLOW, lambda t, u=u: u(t) - 0.05, lambda t, u=u: u(t) + 0.05, 1.5,
                   clear(u, 1.0, True))
        for k in range(1, lanes):
            u = lambda t, k=k: L(t) + (Rt(t) - L(t)) * k / lanes
            ok = clear(u, 1.0, True)
            ribbon(M, rd, j, ZL["marking"], WHITE, lambda t, u=u: u(t) - 0.06, lambda t, u=u: u(t) + 0.06, 1.5,
                   lambda t, s, ok=ok: s % 9.0 < 4.5 and ok(t, s))

# Crossings: zebra stripes or signal-controlled stud lines across the road.
for n, t in ntags.items():
    if t.get("highway") != "crossing" or n not in node_roads or not inside(nodes[n]):
        continue
    w = node_roads[n][0]
    ids = ways[w]
    i = ids.index(n)
    a, b = nodes[ids[max(i - 1, 0)]], nodes[ids[min(i + 1, len(ids) - 1)]]
    L = math.dist(a, b) or 1
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    l, r, _ = lane_edges(car_ways[w])  # centred on the carriageway, which need not be centred on the OSM line
    c = (nodes[n][0] + d[1] * (l + r) / 2, nodes[n][1] - d[0] * (l + r) / 2)
    hw = (r - l) / 2
    z = ZL["crossing"]
    zebra = t.get("crossing") in ("zebra", "uncontrolled", "marked") or t.get("crossing_ref") == "zebra"
    if zebra:
        k = -hw + 0.3
        while k < hw - 0.3:
            p = (c[0] - d[1] * k, c[1] + d[0] * k)
            strip(M, (p[0] - d[0] * 1.5, p[1] - d[1] * 1.5), (p[0] + d[0] * 1.5, p[1] + d[1] * 1.5), 0.25, z, WHITE)
            k += 1.0
    else:
        for side in (-1.3, 1.3):
            k = -hw
            while k < hw:
                p = (c[0] - d[1] * k + d[0] * side, c[1] + d[0] * k + d[1] * side)
                q = (p[0] - d[1] * 0.25, p[1] + d[0] * 0.25)
                strip(M, p, q, 0.1, z, WHITE)
                k += 0.6
for w, t in wtags.items():
    if t.get("barrier") != "kerb" or t.get("kerb") in ("flush", "no"):
        continue
    pts = [nodes[n] for n in ways[w] if n in nodes]
    for a, b in zip(pts, pts[1:]):
        c = clip(a, b)
        if c:
            p, q = c
            L = math.dist(p, q)
            if L > 0.05:
                rot = math.atan2(q[1] - p[1], q[0] - p[0])
                # 0.2 m tall, so the top stands clear of the road layers
                R.box(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0.0), (L + 0.15, 0.2, 0.2), KERB, rot)
R.finish()
P.finish()
M.finish()

# ---------------------------------------------------------------- street furniture
F = Builder("StreetFurniture", uv=False)
POLE = plain_mat("pole", colour("#2a2b2d"), 0.5, metal=0.6)
HEAD = plain_mat("signal_head", colour("#151515"), 0.6)
RED_ON = plain_mat("red_on", (1.0, 0.02, 0.01), 0.3, emit=25)
AMBER_OFF = plain_mat("amber_off", (0.12, 0.06, 0.0), 0.3)
GREEN_ON = plain_mat("green_on", (0.02, 1.0, 0.25), 0.3, emit=25)
RED_OFF = plain_mat("red_off", (0.12, 0.0, 0.0), 0.3)
GREEN_OFF = plain_mat("green_off", (0.0, 0.1, 0.03), 0.3)
LAMP = plain_mat("lamp", (1.0, 0.85, 0.6), 0.4, emit=8)
POST_RED = plain_mat("royal_mail_red", colour("#b5121b"), 0.35)


def signal(pos, face_dir, red):
    """UK-style traffic signal: pole plus a 3-aspect head facing approaching traffic."""
    F.cyl((pos[0], pos[1], 0.0), 0.07, 3.4, POLE)
    rot = math.atan2(face_dir[1], face_dir[0])
    F.box((pos[0], pos[1], 2.3), (0.3, 0.32, 1.0), HEAD, rot)
    for k, (mat_on, mat_off) in enumerate(((GREEN_ON, GREEN_OFF), (None, AMBER_OFF), (RED_ON, RED_OFF))):
        on = (k == 2) == red if mat_on else False
        lx, ly = pos[0] + face_dir[0] * 0.16, pos[1] + face_dir[1] * 0.16
        z = 2.45 + k * 0.3
        nx, ny = -face_dir[1], face_dir[0]
        r = 0.1
        F.face([(lx + nx * r * math.cos(a), ly + ny * r * math.cos(a), z + r * math.sin(a))
                for a in (2 * math.pi * i / 10 for i in range(10))][::-1], mat_on if on else mat_off)


n_signals = 0
for n, t in ntags.items():
    if t.get("highway") != "traffic_signals" or not inside(nodes[n]) or n not in node_roads:
        continue
    w = node_roads[n][0]
    ids, wt = ways[w], car_ways[w]
    i = ids.index(n)
    a, b = nodes[ids[max(i - 1, 0)]], nodes[ids[min(i + 1, len(ids) - 1)]]
    L = math.dist(a, b) or 1
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    hw = road_width(wt) / 2
    dirs = {"yes": [1], "-1": [-1]}.get(wt.get("oneway"), [1, -1])
    if t.get("traffic_signals:direction") == "forward":
        dirs = [1]
    elif t.get("traffic_signals:direction") == "backward":
        dirs = [-1]
    red = random.random() < 0.5
    for sgn in dirs:
        dd = (d[0] * sgn, d[1] * sgn)
        left = (-dd[1], dd[0])  # UK drives on the left: pole on the nearside kerb
        c = nodes[n]
        signal((c[0] + left[0] * (hw + 0.7), c[1] + left[1] * (hw + 0.7)), (-dd[0], -dd[1]), red)
        n_signals += 1

def leaf_atlas():
    """2x2 atlas of leaf clusters on a transparent background: lobed plane leaves in mixed greens round a few twigs."""
    S = 1024
    img = np.zeros((S, S, 4))
    yy, xx = np.mgrid[0:S, 0:S]
    greens = [hx(c) for c in ("#5f8436", "#6f9240", "#7da04a", "#557a33", "#8aa857", "#68903d")]
    for q in range(4):
        ox, oy = (q % 2) * S // 2, (q // 2) * S // 2
        c0 = (ox + S / 4, oy + S / 4)
        for _ in range(7):  # twigs
            a, L = trng.uniform(0, 2 * np.pi), trng.uniform(90, 200)
            for k in np.linspace(0, 1, 120):
                x, y = int(c0[0] + np.cos(a) * L * k), int(c0[1] + np.sin(a) * L * k)
                img[y - 1:y + 2, x - 1:x + 2] = (*hx("#5a4a36"), 1)
        for _ in range(150):
            r, a = (S / 4 - 40) * np.sqrt(trng.uniform(0, 1)), trng.uniform(0, 2 * np.pi)
            cx, cy, size, rot = c0[0] + r * np.cos(a), c0[1] + r * np.sin(a), trng.uniform(17, 30), trng.uniform(0, 2 * np.pi)
            x0, x1, y0, y1 = int(cx - size), int(cx + size) + 1, int(cy - size), int(cy + size) + 1
            dx, dy = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy
            rho, th = np.hypot(dx, dy), np.arctan2(dy, dx) - rot
            R = size * (0.5 + 0.5 * np.abs(np.cos(2.5 * th))) ** 0.7 * (1 - 0.25 * np.cos(th))  # five lobes
            m = rho < R
            col = greens[trng.integers(len(greens))] * trng.uniform(0.85, 1.15)
            shade = (0.82 + 0.3 * (dy * np.sin(rot) + dx * np.cos(rot)) / size / 2 - 0.25 * (rho / R > 0.85))[..., None]
            reg = img[y0:y1, x0:x1]
            reg[m] = np.concatenate([np.clip(col * shade, 0, 1), np.ones(shade.shape)], -1)[m]
    rgba = img.astype(np.float32)
    im = bpy.data.images.new("leaves", S, S, alpha=True)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw = os.path.abspath(os.path.join(TEX, "leaves.png"))
    im.file_format = "PNG"
    im.save()
    im.pack()
    return im


def bark_tex():
    """Plane-tree bark: grey-olive with flaking cream patches."""
    t = Tex("#8a8471", rough=0.85, noise=0.05, w=256, h=256)
    n = smooth_noise(8, 256) + 0.4 * smooth_noise(24, 256)
    t.c = np.where((n > 0.7)[..., None], hx("#b5ae92") * (1 + trng.normal(0, 0.04, (256, 256, 1))), t.c)
    t.c = np.where((n < -1.0)[..., None], hx("#736d5a") * (1 + trng.normal(0, 0.04, (256, 256, 1))), t.c)
    return t


LEAF_IMG = leaf_atlas()


def leaf_mat(tint):
    """Alpha-clipped leaf cards (exported to glTF as alphaMode MASK)."""
    m = bpy.data.materials.new("leaves")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    it = nt.nodes.new("ShaderNodeTexImage")
    it.image = LEAF_IMG
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    ins = [x for x in mix.inputs if x.type == "RGBA"]
    nt.links.new(it.outputs["Color"], ins[0])
    ins[1].default_value = (*tint, 1)
    nt.links.new([x for x in mix.outputs if x.type == "RGBA"][0], b.inputs["Base Color"])
    clip = nt.nodes.new("ShaderNodeMath")
    clip.operation = "ROUND"
    nt.links.new(it.outputs["Alpha"], clip.inputs[0])
    nt.links.new(clip.outputs[0], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.7
    m.diffuse_color = (0.12 * tint[0], 0.2 * tint[1], 0.07 * tint[2], 1)
    return m


BARK = tex_mat("bark", bark_tex().save("bark"), rough=0.85, uv=lambda p: (p[0] * 0.6 + p[1] * 0.6, p[2] * 0.35))
LEAVES = [leaf_mat(c) for c in ((1.0, 1.0, 1.0), (1.0, 0.97, 0.82), (0.88, 0.95, 0.92))]
TREE_H, TREE_CROWN = 16.0, 11.0  # tree models are built at this size and scaled per instance


def plane_tree(T, rnd):
    """London plane at the origin: clear trunk, forking limbs, and leaf-card clusters at the twig ends."""
    clear = TREE_H * rnd.uniform(0.22, 0.3)
    lean = Vector((rnd.uniform(-0.3, 0.3), rnd.uniform(-0.3, 0.3), clear))
    T.limb((0, 0, 0), lean, 0.32, 0.26, BARK, seg=7)
    tips = []

    def branch(start, d, length, r, depth):
        # Two segments with a slight bend, so limbs read as wood rather than straight sticks.
        side = d.orthogonal().normalized()
        side.rotate(Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, d))
        mid = start + d * length * 0.5 + side * length * rnd.uniform(0.04, 0.1)
        end = start + d * length + Vector((0, 0, length * rnd.uniform(0.0, 0.12)))
        seg = (6, 5, 4, 3)[depth]
        T.limb(start, mid, r, r * 0.8, BARK, seg=seg)
        T.limb(mid, end, r * 0.8, r * 0.6, BARK, seg=seg)
        if depth == 3:
            tips.append(end)
            return
        for _ in range(rnd.choice((2, 3)) if depth else 3):
            side = d.orthogonal().normalized()
            side.rotate(Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, d))
            nd = (d + side * rnd.uniform(0.5, 1.0) + Vector((0, 0, 0.15))).normalized()
            branch(start.lerp(end, rnd.uniform(0.45, 1.0)), nd, length * rnd.uniform(0.55, 0.7), r * 0.62, depth + 1)

    a0, n = rnd.uniform(0, 2 * math.pi), rnd.choice((3, 4))
    for k in range(n):
        a, e = a0 + 2 * math.pi * k / n + rnd.uniform(-0.3, 0.3), math.radians(rnd.uniform(35, 60))
        branch(lean, Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))), (TREE_H - clear) * 0.4, 0.2, 0)
    centre = Vector((0, 0, clear + (TREE_H - clear) * 0.45))
    for c in tips + [centre + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.6))) * (TREE_H - clear) * 0.3
                     for _ in range(len(tips) // 3)]:
        for _ in range(3):
            # Cards face roughly outwards from the crown, so they are seldom seen edge-on.
            out = (c - centre).normalized()
            nrm = (out + Vector((rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), rnd.uniform(-.2, .6)))).normalized()
            u = nrm.orthogonal().normalized()
            u.rotate(Matrix.Rotation(rnd.uniform(0, 2 * math.pi), 3, nrm))
            v = nrm.cross(u)
            s = rnd.uniform(2.6, 3.6) / 2
            q = rnd.randrange(4)
            uq, vq = (q % 2) * 0.5, (q // 2) * 0.5
            c2 = c + out * rnd.uniform(-0.4, 0.4)
            T.face([c2 - u * s - v * s, c2 + u * s - v * s, c2 + u * s + v * s, c2 - u * s + v * s], rnd.choice(LEAVES),
                   [(uq, vq), (uq + 0.5, vq), (uq + 0.5, vq + 0.5), (uq, vq + 0.5)])
    me = T.mesh_only()
    # Point leaf normals away from the crown centre so cards shade like one soft canopy instead of flat planes.
    normals = []
    for poly in me.polygons:
        leafy = me.materials[poly.material_index] in LEAVES
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            normals.append(((co - centre).normalized() * 0.7 + Vector((0, 0, 0.3))).normalized() if leafy else Vector((0, 0, 0)))
    me.normals_split_custom_set(normals)
    return me


TREE_MODELS = [plane_tree(Builder(f"plane_tree_{k}"), random.Random(100 + k)) for k in range(8)]
TCOLL = bpy.data.collections.new("Trees")
bpy.context.scene.collection.children.link(TCOLL)
parks = [o for t, o, _ in areas if t.get("leisure") in ("park", "garden")]
footprints = [(min(p[0] for p in o), max(p[0] for p in o), min(p[1] for p in o), max(p[1] for p in o), o)
              for _, o, _ in render_list]


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    k = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
    return math.dist(p, (a[0] + k * dx, a[1] + k * dy))


def room(p):
    """Distance from p to the nearest building wall (12 m if none is nearer); 0 inside a building."""
    d = reach = 12
    for x0, x1, y0, y1, o in footprints:
        if x0 - reach < p[0] < x1 + reach and y0 - reach < p[1] < y1 + reach:
            if pip(p, o):
                return 0.0
            d = min(d, min(seg_dist(p, o[i - 1], o[i]) for i in range(len(o))))
    return d


def add_tree(p, t):
    """Instance a tree model scaled to OSM height / crown diameter, or to street- or park-tree defaults."""
    park = t.get("denotation") == "park" or any(pip(p, o) for o in parks)
    h = num(t.get("height")) or (min(25, 20 * num(t.get("circumference"))) if num(t.get("circumference")) else None) \
        or (random.uniform(18, 26) if park else random.uniform(15, 22))
    # Street defaults match the mature planes in the photo, whose crowns meet along a row at 10 m spacing.
    crown = num(t.get("diameter_crown")) or h * (random.uniform(0.7, 0.85) if park else random.uniform(0.62, 0.72))
    if not park:  # street trees are pruned back from the facades: crowns overhang a wall by 2 m at most
        crown = min(crown, max(7.0, 2 * room(p) + 4))
        h = min(h, crown * 1.8)
    ob = bpy.data.objects.new("tree", random.choice(TREE_MODELS))
    ob.location, ob.rotation_euler = (p[0], p[1], 0), (0, 0, random.uniform(0, 2 * math.pi))
    ob.scale = (crown / TREE_CROWN, crown / TREE_CROWN, h / TREE_H)
    TCOLL.objects.link(ob)
    tree_pts.append(p)


tree_pts = []
for n, t in ntags.items():
    p = nodes[n]
    if not inside(p):
        continue
    kind = t.get("highway") or t.get("natural") or t.get("amenity") or t.get("barrier")
    if kind == "tree":
        add_tree(p, t)
    elif kind == "street_lamp":
        F.cyl((p[0], p[1], 0), 0.08, 6.0, POLE)
        F.box((p[0], p[1], 5.75), (0.5, 0.5, 0.35), LAMP)
    elif kind == "bollard":
        F.cyl((p[0], p[1], 0), 0.1, 1.0, POLE)
    elif kind == "post_box":
        F.cyl((p[0], p[1], 0), 0.3, 1.5, POST_RED, seg=12)
        F.cyl((p[0], p[1], 1.5), 0.33, 0.2, POST_RED, seg=12, r2=0.05)
    elif kind == "telephone" and t.get("booth") in ("K2", "K6"):
        F.box((p[0], p[1], 0), (1.0, 1.0, 2.5), POST_RED)
        F.box((p[0], p[1], 2.5), (1.1, 1.1, 0.2), POST_RED)

mapped_trees = len(tree_pts)
for t, outer, inners in areas:
    if t.get("leisure") not in ("park", "garden") or not (TILE or inside(centroid(outer))):
        continue
    xs, ys = [p[0] for p in outer], [p[1] for p in outer]
    inner_edge = offset_ring(outer, -6)
    y = max(min(ys), YMIN - 10) + 5
    while y < min(max(ys), YMAX + 10):
        x = max(min(xs), XMIN - 10) + 5 + (5 if int(y) % 2 else 0)
        while x < min(max(xs), XMAX + 10):
            p = (x + random.uniform(-3, 3), y + random.uniform(-3, 3))
            if inside(p) and pip(p, inner_edge) and not any(pip(p, r) for r in inners) and inside(p) \
                    and all(math.dist(p, q) > 9 for q in tree_pts) and random.random() < 0.85:
                add_tree(p, {"denotation": "park"})
            x += 11
        y += 10
park_trees = len(tree_pts) - mapped_trees

# Inferred, not mapped: street trees. The photo shows plane-tree rows along these street sides, but OSM maps only some
# of the trees in each row. Fill the gaps at about 10 m spacing on the pavement, only near the row's mapped trees,
# and clear of junctions, crossings, signals, other carriageways, buildings and existing trees.
STREET_TREE_ROWS = {"Bedford Avenue": "N", "Store Street": "N", "Montague Place": "N", "Tottenham Court Road": "W",
                    "Keppel Street": "S", "Malet Street": "EW", "Great Russell Street": "N", "Adeline Place": "W",
                    "Shaftesbury Avenue": "NS", "St Giles High Street": "N", "New Compton Street": "N"}
SIDE_VEC = {"N": (0, 1), "S": (0, -1), "E": (1, 0), "W": (-1, 0)}


keep_clear = [(nodes[n], 12) for n in junctions if n in nodes] + \
    [(nodes[n], 6) for n, t in ntags.items() if t.get("highway") in ("crossing", "traffic_signals")]
carriageways = [(nodes[a], nodes[b], road_width(t) / 2) for w, t in car_ways.items()
                for a, b in zip(ways[w], ways[w][1:]) if a in nodes and b in nodes]


def street_tree_ok(p):
    return inside(p, -3) and all(math.dist(p, c) > r for c, r in keep_clear) \
        and all(math.dist(p, q) > 8 for q in tree_pts) \
        and all(seg_dist(p, a, b) > hw + 0.8 for a, b, hw in carriageways) \
        and room(p) > 2


mapped_pts = tree_pts[:mapped_trees]
for w, t in car_ways.items():
    hw = road_width(t) / 2
    pts = [nodes[n] for n in ways[w] if n in nodes]
    for side in STREET_TREE_ROWS.get(t.get("name"), ""):
        sv, k = SIDE_VEC[side], 5.0
        for a, b in zip(pts, pts[1:]):
            L = math.dist(a, b)
            d = ((b[0] - a[0]) / (L or 1), (b[1] - a[1]) / (L or 1))
            nv = (-d[1], d[0]) if d[0] * sv[1] - d[1] * sv[0] > 0 else (d[1], -d[0])
            # Mapped trees in this row: on this side of the street, near this stretch, off the carriageway.
            row = [(q, (q[0] - a[0]) * nv[0] + (q[1] - a[1]) * nv[1]) for q in mapped_pts
                   if -25 < (q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1] < L + 25]
            row = [(q, o) for q, o in row if hw - 1 < o < hw + 6]
            # New trees go on the row's own line (OSM road widths are estimates, the mapped trees are not).
            off = sorted(o for _, o in row)[len(row) // 2] if row else 0
            while k < L and row:
                p = (a[0] + d[0] * k + nv[0] * off, a[1] + d[1] * k + nv[1] * off)
                if any(math.dist(p, q) < 25 for q, _ in row) and street_tree_ok(p):
                    add_tree(p, {})
                    k += random.uniform(9, 11)
                else:
                    k += 2
            k = max(k - L, 0.0)
street_trees = len(tree_pts) - mapped_trees - park_trees
F.finish()
print("signals:", n_signals, "trees:", mapped_trees, "mapped +", park_trees, "inferred in parks +", street_trees,
      "inferred on streets")
if TILE:  # one tile of the wider map: geometry only, textures shared by all tiles in ../tex
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(os.path.join(OUT, os.environ["TILE_NAME"] + ".gltf")),
                              export_format="GLTF_SEPARATE", export_texture_dir="../tex", use_selection=False,
                              export_cameras=False, export_lights=False, export_draco_mesh_compression_enable=True)
    sys.exit(0)

# ---------------------------------------------------------------- scene, lights, cameras
sc = bpy.context.scene
bpy.context.preferences.filepaths.save_version = 0
for o in list(bpy.data.objects):
    if o.type in ("CAMERA", "LIGHT") or o.name == "Cube":
        bpy.data.objects.remove(o)
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000
sc.view_settings.view_transform = "AgX"
try:
    sc.view_settings.look = "AgX - Punchy"
except TypeError:
    pass
ee = sc.eevee
ee.use_raytracing = True
ee.ray_tracing_options.resolution_scale = "1"
ee.use_fast_gi = True
ee.fast_gi_distance = 12.0
ee.taa_render_samples = 48
ee.shadow_ray_count = 2
ee.shadow_step_count = 8

world = bpy.data.worlds.new("Sky")
world.use_nodes = True
sky = world.node_tree.nodes.new("ShaderNodeTexSky")
sky.sky_type = "MULTIPLE_SCATTERING"
for k, v in (("sun_elevation", math.radians(38)), ("sun_rotation", math.radians(200)), ("sun_disc", False)):
    try:
        setattr(sky, k, v)
    except Exception:
        pass
world.node_tree.links.new(sky.outputs[0], world.node_tree.nodes["Background"].inputs[0])
world.node_tree.nodes["Background"].inputs[1].default_value = 0.1
sc.world = world

sc.view_settings.exposure = 0.25
sun_data = bpy.data.lights.new("Sun", "SUN")
sun_data.energy = 6.5
sun_data.color = (1.0, 0.9, 0.78)
sun_data.angle = math.radians(1.0)
sun = bpy.data.objects.new("Sun", sun_data)
sun.rotation_euler = (math.radians(52), 0, math.radians(200 - 90))
sc.collection.objects.link(sun)


def camera(name, loc, target, lens=35, ortho=None):
    cd = bpy.data.cameras.new(name)
    cd.lens, cd.clip_end = lens, 5000
    if ortho:
        cd.type, cd.ortho_scale = "ORTHO", ortho
    cam = bpy.data.objects.new(name, cd)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    return cam


def junction(name_a, name_b):
    na = {n for w, t in car_ways.items() if t.get("name") == name_a for n in ways[w]}
    nb = {n for w, t in car_ways.items() if t.get("name") == name_b for n in ways[w]}
    common = na & nb
    return nodes[next(iter(common))] if common else (0, 0)


cams = [
    camera("aerial", (330, -480, 300), (0, 0, 0), 30),
    camera("top", ((XMIN + XMAX) / 2, (YMIN + YMAX) / 2, 800), ((XMIN + XMAX) / 2, (YMIN + YMAX) / 2, 0), ortho=XMAX - XMIN),
]
j = junction("Bloomsbury Street", "Great Russell Street")
south = min((nodes[n] for w, t in car_ways.items() if t.get("name") == "Bloomsbury Street" for n in ways[w]
             if nodes[n][1] < j[1]), key=lambda p: abs(math.dist(p, j) - 45))
cams.append(camera("street", (south[0] + 2.5, south[1], 1.7), (j[0] + 2.5, j[1] + 20, 5.0), 24))
# Tottenham Court Road, looking south-east from the east pavement towards the tallest building (Centre Point).
tall = max(((tagged_height(t) or 0, centroid(o)) for t, o, _ in render_list), key=lambda x: x[0])[1]
j3 = junction("Tottenham Court Road", "New Oxford Street")
far = min((nodes[n] for w, t in car_ways.items() if t.get("name") == "Tottenham Court Road" for n in ways[w]), key=lambda p: abs(math.dist(p, j3) - 150))
d = ((j3[0] - far[0]) / math.dist(j3, far), (j3[1] - far[1]) / math.dist(j3, far))
eye = (j3[0] - d[0] * 105 - d[1] * 5.6, j3[1] - d[1] * 105 + d[0] * 5.6, 1.7)
cams.append(camera("tcr", eye, (tall[0], tall[1], 30), 24))
j2 = junction("Bedford Square", "Bloomsbury Street")
cams.append(camera("bedford", (j2[0] + 60, j2[1] - 80, 45), (j2[0] - 70, j2[1] + 20, 0), 28))
# Eye level in Bedford Square: from the south-east corner across the garden to the Georgian terraces.
garden = centroid(next(o for t, o, _ in areas if t.get("leisure") == "garden" and t.get("name") == "Bedford Square"))
gd = ((garden[0] - j2[0]) / math.dist(garden, j2), (garden[1] - j2[1]) / math.dist(garden, j2))
cams.append(camera("square", (j2[0] + gd[0] * 12 + gd[1] * 4, j2[1] + gd[1] * 12 - gd[0] * 4, 1.7), (garden[0], garden[1], 7), 22))

bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(OUT, "london.blend")))
bpy.ops.export_scene.gltf(filepath=os.path.abspath(os.path.join(OUT, "london.glb")), export_format="GLB",
                          use_selection=False, export_cameras=False, export_lights=False)
only = os.environ.get("CAMS")
for cam in cams:
    if only and cam.name not in only.split(","):
        continue
    sc.camera = cam
    sq = cam.name == "top"
    sc.render.resolution_x, sc.render.resolution_y = (1300, round(1300 * (YMAX - YMIN) / (XMAX - XMIN))) if sq else (1600, 1000)
    sc.render.filepath = os.path.abspath(os.path.join(OUT, f"render_{cam.name}.png"))
    bpy.ops.render.render(write_still=True)
print("done")
