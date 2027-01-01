"""Station connections in plan coordinates. Heights in metres OD until export."""
import json
import numpy as np
import shapely as s
from scipy.interpolate import CubicSpline
from tube import Axis, Tube, PLATFORM, side_platform, passage, point

GRID = Axis((0, 0), (1, 0))
# How far a tunnel that ends sooner runs on past its mouth, in metres.
LAP = .5


def strip(path, half):
    return s.LineString(path).buffer(half, cap_style='flat', join_style='mitre')


class Track(Axis):
    """Across-track offsets sampled at the same sections as the tunnel lining."""
    def __init__(self, centre, direction, offsets, height, door, number, line, bound, side):
        super().__init__(centre, direction)
        self.o = self.o-63.5*self.u
        self.z, self.door, self.number = height, door, number
        self.line, self.bound, self.side = line, bound, side
        self.name = line.lower()+'-'+str(number)
        self.curve = CubicSpline(*zip(*offsets), bc_type='natural')
        self.joints = tuple(np.arange(-16, 159, 16))
        self.x = [-32, *self.joints, 159]
        self.y = self.curve(np.subtract(self.x, 63.5))

    def at(self, x, y):
        return super().at(x, y+np.interp(x, self.x, self.y))

    def box(self, m, mat, a, b, c, d, lo, hi, drop=0):
        for x in self.joints:
            if a+.00001 < x < b-.00001:
                super().box(m, mat, a, x, c, d, lo, hi)
                a = x
        super().box(m, mat, a, b, c, d, lo, hi, drop)

    def mouth(self, half=1.6):
        return [self.at(self.door+i, 5.3) for i in (-half, half)]


def flight(m, e, length, w, z, h, bank):
    drop = z-h
    if drop:
        e.stairs(m, 0, length, w, z, h, int(np.ceil(abs(drop)/.17)))
    else:
        e.box(m, 'steel', 0, length, -w, w, h-.24, h)
    e.box(m, 'tile', 0, length, -w, w, z+3.2, z+3.38, drop)
    for y in (-w, w):
        e.box(m, 'tile', 0, length, y-.08, y+.08, z-.3, z+3.25, drop)
        if m.detail:
            e.box(m, 'blue', 0, length, y-.09, y+.09, z+1.1, z+1.22, drop)
    for x, level in [(0, z), (length, h)]:
        e.box(m, 'iron', x-.046, x+.046, -w, w, level-.21, level)
    if bank:
        for y in (-2.34, -.78, .78, 2.34):
            e.box(m, 'steel', 0, length, y-.105, y+.105, z-.21, z+.92, drop)
            e.box(m, 'iron', 0, length, y-.09, y+.09, z+.92, z+1, drop)
            if m.detail:
                e.box(m, 'lamp', 0, length, y-.111, y+.111, z+.2, z+.24, drop)
    if m.detail:
        for y in ([-1.22, 1.22] if bank else [0]):
            for x in np.arange(.12, length-1.5, 1.8):
                a = z-drop*x/length
                e.box(m, 'lamp', x, x+1.5, y-.12, y+.12, a+3.09, a+3.17, drop*1.5/length)


class Station:
    def __init__(self, root, name, origin, direction, level, rails):
        self.root, self.name, self.level, self.rails = root, name, level, rails
        self.grid = Axis(origin, direction)
        self.rooms, self.runs, self.exits, self.cuts = [], [], [], []
        self.extra = []

    def room(self, name, z, shape, holes):
        self.rooms.append((name, z, shape, holes))

    def run(self, name, z, h, a, b, width=1.6, bank=False):
        e = Axis(a, np.subtract(b, a))
        length = np.linalg.norm(np.subtract(b, a))
        self.runs.append((name, e, length, width, z, h, bank))
        return e.opening(0, width), e.opening(length, width)

    def link(self, name, z, path, start, end, width=1.6):
        # The last segment meets a curved platform at a slight angle.
        outline = s.Polygon([*start, *end[::-1]])
        if not outline.is_valid:
            outline = s.Polygon([*start, *end])
        if len(path)>2:
            outline = strip(path, width)
        self.room(name, z, outline, [start, end])

    def xyz(self, p, z):
        return [*self.grid.at(*p), z-self.level]

    def tracks(self):
        for r in self.rails:
            def pos(x):
                p = r.o+x*r.u+r.curve(x-63.5)*r.v
                return [*np.round(self.grid.at(*p), 3), round(r.z-.98, 3)]
            xs = np.linspace(-32, 159, 97)
            for line in (['District', 'Circle'] if r.line=='District' else [r.line]):
                row = dict(station=self.name, line=line, platform=r.number, direction=r.bound,
                           points=[pos(x) for x in (xs if r.side=='left' else xs[::-1])],
                           stop=pos(63.5), doors=r.side)
                if r.ends!=Axis.ends:
                    # The tunnel is cut square to the platform and not to the track, so it laps into that of the page.
                    ends = [x if x==full else x-np.sign(full)*LAP for x,full in zip(r.ends,Axis.ends)]
                    row['tunnel'] = [pos(x) for x in (ends if r.side=='left' else ends[::-1])]
                if line=='Northern':
                    row['branch'] = 'Charing Cross'
                yield row

    @property
    def names(self):
        return [*self.extra, *dict.fromkeys(row[0] for row in self.rooms+self.runs), *(r.name for r in self.rails)]

    def build(self, colours, features):
        (self.root/'tracks.json').write_text(json.dumps(list(self.tracks()), indent=2)+'\n')
        for name in self.names:
            rail = next((r for r in self.rails if r.name==name), None)
            for detail in (True, False):
                m = Tube(PLATFORM | colours(name), detail, 100)
                if rail and rail.line!='District':
                    side_platform(m, rail, rail.z, [(rail.door-1.6, rail.door+1.6)])
                for part, z, shape, holes in self.rooms:
                    if name==part:
                        passage(m, GRID, shape, holes, z)
                for part, *args in self.runs:
                    if name==part:
                        flight(m, *args)
                features(m, name, rail)
                for parts in m.tris.values():
                    for t in parts:
                        east, north = t[:,:,0].copy(), -t[:,:,2].copy()
                        t[:,:,0] = east*self.grid.u[0]+north*self.grid.v[0]
                        t[:,:,2] = -east*self.grid.u[1]-north*self.grid.v[1]
                        t[:,:,1] -= self.level
                m.save(self.root/(name+('' if detail else '-far')+'.glb'), asset_extras={'underground':True})
