"""Bank. Plan coordinates are metres east and north of the shared grid point."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, PLATFORM, Tube, escalator_cut, escalators, gates, passage, point, side_platform, lining, tunnel_caps

ROOT = Path(__file__).parent
ORIGIN = (532700,181100)
LEVEL = 13.55
H, N, K = -4.1,-15.6-LEVEL,14.50-LEVEL
grid = Axis((0,0),(1,0))
north = Axis((96.12,-127.12),(-.469,.883))
at = north.at
rails = [Axis(at(-67,0),north.u),Axis((52.27,-183.84)+67*north.u,-north.u)]
levels = [N,N]
paint = dict(tile=0xF2EEE4,steel=0xABA9A4,iron=0x292931,stone=0xCFC6B7,
             blue=0x152867,green=0xE7BE45,wood=0x725339,lamp=0xFFFFFC)
# Top of each mapped stair, descent vector and landing centre in the subway.
stairs = [
    ((-12.5,19.24),(1,0),(-2,19.24)),((-6.88,28.35),(.57,-1),(-2,18)),
    ((12.93,34.58),(0,-1),(12.93,17)),((6.72,36.76),(0,-1),(6.72,17)),
    ((58.8,38.19),(-1,-.47),(44,31.23)),((62.3,21.96),(-1,0),(44,21.96)),
    ((25.38,-3.93),(-1,0),(11,-3.93)),((26,6.95),(-1,0),(11,6.95)),
    ((52.87,-27.69),(-1,.65),(39,-18.67)),((59.64,-51.62),(-.5,1),(39,-18.67)),
    ((-6.26,-12.82),(.32,1),(-1,4)),((-54.86,-12.18),(.54,1),(-50,4)),
    ((-82.03,9.75),(1,0),(-68,9.75)),((-86.89,18.81),(1,-.25),(-68,9.75))]
W, run = 1.24,7.1
entries = [Axis(p,d) for p,d,q in stairs]
down = Axis(at(133,14),-north.u)
front = Axis((86.8,-220.81),(.31,.95))
cannon = Axis(front.at(16,0),north.u)
sep = (rails[1].o-north.o)@north.v
shift = (rails[1].o-north.o)@north.u
sx,sy = [(cannon.at(49,0)-north.o)@v for v in (north.u,north.v)]
links = (-45,-9,23)
doors = [[(x+65,x+69) for x in (*links,51)],[(shift-x-2,shift-x+2) for x in links]]


def strip(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


def landing(axis,x,w,d):
    return strip([axis.at(x,0),axis.at(x+d,0)],w)


C = -6.5-LEVEL


class Bend(Axis):
    """Interpolate the centre and mitred section vectors at each change of bearing."""
    def __init__(self,points,stop):
        p = np.asarray(points)
        lengths = np.linalg.norm(np.diff(p,axis=0),axis=1)
        u = np.diff(p,axis=0)/lengths[:,None]
        v = u[:,::-1]*[-1,1]
        mid = v[:-1]+v[1:]
        self.normal = np.vstack([v[0],2*mid/(mid*mid).sum(1)[:,None],v[-1]])
        self.path = p
        self.dist = np.r_[0,lengths.cumsum()]
        self.dist += 67-self.dist[stop]
        self.joints = tuple(self.dist[1:-1])
        super().__init__(p[0],u[0])

    def at(self,x,y):
        j = min(len(self.path)-2,max(0,np.searchsorted(self.dist,x)-1))
        f = (x-self.dist[j])/(self.dist[j+1]-self.dist[j])
        return ((1-f)*(self.path[j]+y*self.normal[j])+
                f*(self.path[j+1]+y*self.normal[j+1]))

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


# Each platform lies to the right in travel. The kit draws the left side.
west = Bend([(-112,21),(-65,5),(-49,.1),(-32,-3.4),(-17,-3.8),(-4,-2.9),(1,-1.4),
             (6.27,.73),(17,5),(23,8.6),(29,13),(39,21),(52,33),(59,37.3),(69,42),(109,56)],7)
east = Bend([(110,70),(70,56),(44,42),(23,31),(-.17,18.66),(-6,15.9),(-11,14.8),
             (-17,14),(-34,12.8),(-49,13.7),(-65,18.4),(-113,34)],4)
rails.extend([west,east])
levels.extend([C,C])
central = Axis((22,17.5),(-27,-12))
length = np.linalg.norm([27,12])
change = Axis((-15,5.5),(-1,0))
travel = Axis(at(67,33),(-37,-1)-at(67,33))
walk_length = np.linalg.norm(travel.o-(-37,-1))
side = Axis(at(67,19),north.v)
bridge = -12.4-LEVEL
foot, crest = 10, 62


def deck(x):
    return N+(bridge-N)*min(1,max(0,(x-foot)/(crest-foot)))

lower = s.union_all([landing(side,0,3.9,14),landing(travel,0,3.9,walk_length),
                     s.Point(travel.o).buffer(4.15,quad_segs=4),
                     s.box(-42,-5,-33,10)]).simplify(.01)


def opening(r,x):
    a,b = sorted(np.interp([x-1.75,x+1.75],r.path[:,0],r.dist) if r is west else
                 np.interp([x-1.75,x+1.75],r.path[::-1,0],r.dist[::-1]))
    return a,b


for r in (west,east):
    doors.append([opening(r,x) for x in (-39,-10,19)])


def central_finish(m,r,openings):
    # Use the eighth colour for the Central line frieze. Sleepers stay dark.
    m.tris['iron'].extend(m.tris['wood'])
    m.tris['wood'] = []
    m.materials['wood'] = (0xB52A2B,0,.72)
    a = -7
    for b,end in sorted(openings)+[(134,134)]:
        r.box(m,'wood',a,b,5.21,5.24,C+2.46,C+2.56)
        a = end
    for x in np.arange(-6.5,133.5,.86):
        for y in (3.25,4.11,4.86):
            ring = [point(r.at(x+dx,y+dy),C+.008) for dx,dy in
                    [(-.41,0),(0,-.41),(.41,0),(0,.41)]]
            m.add('tile',[[ring[0],ring[1],ring[2]],[ring[0],ring[2],ring[3]]])


def passages(m):
    for j in range(3):
        holes = [[r.at(x,5.3) for x in doors[i][j]] for i,r in enumerate(rails[2:4],2)]
        if j==1:
            holes += [central.opening(length,2.55),change.opening(0,2.55)]
        shape = s.Polygon([*holes[0],*holes[2][::-1],*holes[1],*holes[3]]) if j==1 else s.Polygon(np.vstack(holes))
        passage(m,grid,shape,holes,C)
    gates(m,central,H,.12)
    escalators(m,central,length,H,C,90)
    escalators(m,change,18,C,bridge,34)
    for e,z in ((central,H),(change,C)):
        e.box(m,'iron',-.05,.05,-2.55,2.55,z-.26,z)


def walkway(m):
    # Keep the west landing above the diverted southbound running tunnel.
    approach = landing(travel,foot,4,crest-foot)
    east_end,west_end = sorted(lower.difference(approach).geoms,key=lambda p:p.centroid.x,reverse=True)
    passage(m,grid,east_end,[side.opening(0,3.9),travel.opening(foot,3.9)],N)
    passage(m,grid,west_end,[travel.opening(crest,3.9),change.opening(18,2.55)],bridge)
    for mat,y1,y2,z1,z2 in [('steel',-3.9,3.9,-.12,0),('tile',-3.9,3.9,3.2,3.28),
                            ('tile',-4,-3.9,-.12,3.28),('tile',3.9,4,-.12,3.28)]:
        travel.box(m,mat,foot,crest,y1,y2,N+z1,N+z2,N-bridge)

    def slope(mat,a,b,c,d,z,h):
        for lo,hi in ((0,foot),(foot,crest),(crest,walk_length)):
            x,y = max(a,lo),min(b,hi)
            if x<y:
                travel.box(m,mat,x,y,c,d,deck(x)+z,deck(x)+h,deck(x)-deck(y))

    if m.detail:
        for x in np.arange(3,walk_length-6,2.5):
            for y in (-1.2,1.2):
                slope('lamp',x,x+1.98,y-.11,y+.11,3.05,3.16)
    for sign in (-1,1):
        def band(mat,a,b,h,k):
            slope(mat,4,walk_length-6,*sorted((sign*a,sign*b)),h,k)
        band('iron',1.42,3.42,0,.06)
        for y in (1.42,3.42):
            band('steel',y-.12,y+.12,0,.91)
            band('iron',y-.13,y+.13,.91,.98)
        if m.detail:
            for x in np.arange(4,walk_length-6,.65):
                slope('steel',x,x+.013,*sorted((sign*1.55,sign*3.29)),.06,.069)
            for j in range(10):
                band('tile',2+j*.18,2.19+j*.18,3.16-.009*j*j,3.2)
            for y in (1.42,3.42):
                slope('lamp',3.95,4.01,sign*y-.06,sign*y+.06,.68,.77)


class ShortPlatform(Axis):
    """Fit the platform kit to a shorter train, retaining the 25 m running ends."""
    joints = (-7,134)

    def __init__(self,centre,direction,length):
        super().__init__(centre,direction)
        self.length = length

    def at(self,x,y):
        d = np.clip(x,-7,134)
        return super().at((d-63.5)*self.length/141+x-d,y)


CITY = -6-LEVEL
city = Axis((-149.54,-45),(.903,.43))
city_span = 13.65
city_rails = [ShortPlatform(city.at(-36,-6.825),city.u,72),
              ShortPlatform(city.at(-36,6.825),-city.u,72)]
rails.extend(city_rails)
levels.extend([CITY,CITY])
windows = [(-64,-60),(-37,-33),(-9,-4)]
for sign in (1,-1):
    doors.append([tuple(sorted(63.5+sign*(x+36)*141/72 for x in pair)) for pair in windows])
incline = Axis((-56,-1.4),city.at(15,0)-(-56,-1.4))
slope = np.linalg.norm(city.at(15,0)-incline.o)
city_head = s.Polygon([city.at(0,-5),*incline.opening(slope,3.3)[::-1],city.at(0,5)]).convex_hull
city_floor = s.union_all([city_head,strip([city.at(-70,0),city.at(2,0)],city_span/2-5.3)])


def city_link(m):
    holes = [incline.opening(slope,3.3)]
    for a,b in windows:
        for y in (-1.525,1.525):
            holes.append([city.at(a,y),city.at(b,y)])
    passage(m,grid,city_floor,holes,CITY)
    lights(m,city,-69,13,CITY,.76)
    drop = H-CITY
    def band(mat,a,b,lo,hi):
        incline.box(m,mat,0,slope,a,b,H+lo,H+hi,drop)
    band('steel',-3.3,3.3,-.24,0)
    band('tile',-3.4,3.4,3.2,3.36)
    for side in (-1,1):
        y = 3.3*side
        band('tile',y-.09,y+.09,-.15,3.25)
        for d in (1.06,2.94):
            y = d*side
            band('steel',y-.105,y+.105,0,.93)
            band('iron',y-.12,y+.12,.93,1)
        if m.detail:
            band('iron',2*side-.83,2*side+.83,.004,.042)
            band('lamp',side-.09,side+.09,3.05,3.14)
            for x in np.arange(.2,slope-.3,.62):
                h = H-x*drop/slope
                incline.box(m,'steel',x,x+.018,2*side-.82,2*side+.82,h+.042,h+.05)
            # A quarter ellipse over each belt, with the middle clear for lights.
            curve = [(side*(1.18+2.06*np.sin(t)),1.65+1.51*np.cos(t))
                     for t in np.linspace(0,np.pi/2,21)]
            for (a,z),(b,h) in zip(sorted(curve),sorted(curve)[1:]):
                m.hexa('tile',[point(incline.at(x,y),H-x*drop/slope+height)
                               for top in (False,True)
                               for x,y,v in [(0,a,z),(slope,a,z),(slope,b,h),(0,b,h)]
                               for height in [3.19 if top else v]])


# OSM places the DLR on level -6. Both platform faces are inside the pair.
D = N-9.2
offset9,offset10 = [(p-north.o)@north.v for p in ((104.47,-169.46),(59.16,-134.51))]
dock = Axis(at(21,26),-north.u)
rails.extend([ShortPlatform(at(-18,offset9),north.u,88),
              ShortPlatform(at(-18,offset10),-north.u,88)])
levels.extend([D,D])
dock_links = (-54,-30,-5)
for sign in (1,-1):
    doors.append([tuple(sorted(63.5+sign*(x+18)*141/88 for x in (t-2,t+2))) for t in dock_links])
dock_floor = s.union_all([s.box(-60,23,3,29),
                          *[s.box(x-2,offset9+5.3,x+2,offset10-5.3) for x in dock_links]])


def dock_link(m):
    holes = [[(3,23.45),(3,28.55)]]
    for x in dock_links:
        for y in (offset9+5.3,offset10-5.3):
            holes.append([(x-2,y),(x+2,y)])
    passage(m,north,dock_floor,holes,D)
    lights(m,Axis(at(-59,26),north.u),0,61,D)
    escalators(m,dock,18,N,D,52)
    dock.box(m,'iron',-.05,.05,-2.55,2.55,N-.27,N)
    # The sloping soffit meets a long ceiling edge rounded separately by the GLB.
    dock.box(m,'tile',-.08,.08,-2.55,2.55,N+3.19,N+3.24)
    if m.detail:
        for x in np.arange(-59,2,2):
            north.box(m,'steel',x,x+.025,23,29,D,D+.01)
            for y in (23,29):
                if min(abs(x-t) for t in dock_links)>2.2:
                    north.box(m,'blue',x,x+.09,y-.11,y+.11,D,D+3.1)


def dock_wall(m,r):
    for x in np.arange(-7,133,3):
        r.box(m,'blue',x,x+.12,-1.92,-1.87,D-.15,D+1.55)
    for z in (.2,.85,1.5):
        r.box(m,'steel',-7,134,-1.93,-1.89,D+z,D+z+.025)
    for x in range(2,129,24):
        r.box(m,'blue',x,x+4,-1.87,-1.82,D+.86,D+1.31)


# A shared cut-and-cover chamber, with the two decks outside the running lines.
M, U, L = 6.2-LEVEL,-3.65,6.2-LEVEL-5.6
spine = Bend([(106,-234.4),(155,-254),(195,-270),(202,-272.95),(208,-275.25),
              (215,-277.7),(222,-279.35),(234,-281.6),(244,-283.1),
              (254,-284.1),(265,-284.65),(275,-284.7),(335,-283.6)],5)
subway = Axis(spine.at(20,0),np.array([1,-.4]))
subway.o = subway.at(-20,0)
ma = subway.at


class District(Bend):
    def __init__(self,sign):
        self.sign = sign
        self.joints = tuple(sorted(x if sign==1 else 127-x for x in spine.joints))
        Axis.__init__(self,spine.at(67,2.16*sign),sign*subway.u)

    def at(self,x,y):
        return spine.at(x if self.sign==1 else 127-x,self.sign*(y+2.16))



rails.extend([District(1),District(-1)])
levels.extend([M,M])
mon_entries = [((179.3,-280.12),-subway.u),((189.7,-271.34),-subway.u),
               ((150.35,-255.81),subway.u),((186.19,-251.57),-subway.v),
               ((172.17,-248),-subway.v)]
heads = [Axis(p,d) for p,d in mon_entries]
flight = 6.45
upper_runs = [Axis(ma(10,i*14.5),-i*subway.v) for i in (1,-1)]
lower_runs = [Axis(ma(38,i*7.46),i*subway.v) for i in (1,-1)]
rise = Axis(at(-91,14),north.u)
upper = s.union_all([s.Polygon([ma(x,y) for x,y in [(7,-6),(32,-6),(32,4),(7,4)]]),
                     strip([ma(21,-18),ma(21,18)],2),
                     *[strip([ma(21,y),ma(10,y),ma(10,y*.9)],1.5) for y in (17,-17)],
                     *[landing(e,0,1.5,-3) for e in upper_runs],
                     *[landing(e,flight,1.24,d) for e,d in zip(heads,(8,6,6,6,6))]]).simplify(.001)
under = s.union_all([strip([rise.at(0,0),rise.at(-6,0),ma(2,21),ma(30,21),ma(30,-22.6)],2.55),
                     *[strip([ma(30,i*21),ma(38,i*21),ma(38,i*18.46)],1.5) for i in (1,-1)]])


def mon_hall(m):
    holes = [e.opening(flight,1.24) for e in heads]+[e.opening(0,1.5) for e in upper_runs]
    passage(m,grid,upper,holes,U)
    lights(m,subway,8,30,U)
    for e in heads:
        e.stairs(m,0,flight,1.24,0,U,21)
        for y in (-1.24,1.24):
            e.box(m,'stone',0,flight,y-.1,y+.1,U-.1,.82)
            e.box(m,'iron',0,flight,y-.12,y+.12,.82,.91)
        e.box(m,'stone',flight,flight+.14,-1.32,1.32,U+3.2,.88)
    for e in upper_runs:
        fixed_steps(m,e,7.04,U,M)


def fixed_steps(m,e,length,top,bottom):
    e.stairs(m,0,length,1.5,top,bottom,int(np.ceil((top-bottom)/.175)))
    e.box(m,'iron',-.05,.05,-1.5,1.5,top-.24,top)
    for y in (-1.5,1.5):
        e.box(m,'tile',0,length,y-.09,y+.09,top-.25,top+3.2,top-bottom)
    e.box(m,'tile',0,length,-1.5,1.5,top+3.2,top+3.35,top-bottom)
    if m.detail:
        e.box(m,'lamp',0,length,-.12,.12,top+3.08,top+3.17,top-bottom)


def monument_link(m):
    passage(m,grid,under,[rise.opening(0,2.55)]+[e.opening(11,1.5) for e in lower_runs],L)
    for e in lower_runs:
        fixed_steps(m,e,11,M,L)
    escalators(m,rise,33,L,N,92)
    rise.box(m,'iron',-.05,.05,-2.55,2.55,L-.24,L)
    lights(m,Axis(ma(30,-21),subway.v),0,42,L)


def district(m,r):
    box = lambda mat,a,b,c,d,z,h: r.box(m,mat,a,b,c,d,M+z,M+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    tunnel_caps(m,r,M,bore)
    for a,b in ((-32,-7),(134,159)):
        lining(m,r,M,a,b,bore,'iron')
    box('iron',-32,159,-2.16,5.3,-1.58,-1.35)
    box('iron',-7,134,-2.16,1.55,3.32,3.48)
    box('tile',-7,134,1.55,5.3,3.2,3.48)
    box('steel',-7,134,1.55,5.3,-1.35,0)
    for y in (-.75,.75):
        box('steel',-32,159,y-.04,y+.04,-1.16,-.98)
    end = s.box(-2.16,-1.35,5.3,3.48).difference(s.Polygon(bore))
    for x in (-7,134):
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('iron',[point(r.at(x,y),M+h) for y,h in (ring if x<0 else ring[::-1])])
    doors = [10,38] if r.sign==1 else [89,117]
    for a,b in ((-7,doors[0]-1.5),(doors[0]+1.5,doors[1]-1.5),(doors[1]+1.5,134)):
        box('tile',a,b,5.3,5.42,0,3.24)
        if m.detail:
            box('iron',a,b,5.23,5.32,0,.18)
            box('yellow',a,b,5.22,5.31,2.57,2.64)
            for x in np.arange(a+.1,b,.66):
                box('steel',x,x+.012,5.275,5.31,.18,3.19)
            for z in np.arange(.32,3,.32):
                box('steel',a,b,5.28,5.31,z,z+.012)
            for x in np.arange(a+2,b-4,13):
                for seat in np.arange(x,x+2.99,.75):
                    box('iron',seat,seat+.71,4.64,5.25,.38,.48)
                    box('iron',seat,seat+.71,5.04,5.21,.48,.95)
                for foot in (x+.36,x+2.62):
                    box('iron',foot,foot+.09,4.83,5.14,0,.39)
                box('steel',x+3.2,x+3.77,4.45,5.26,0,3.2)
    if not m.detail:
        return
    box('tile',-7,134,1.55,1.69,0,.012)
    box('yellow',-7,134,1.91,2.02,0,.014)
    for x in np.arange(-7,134,2.8):
        box('lamp',x,x+2.73,1.59,1.83,3.07,3.2)
        box('lamp',x,x+.43,1.51,1.56,-.53,-.32)
        box('lamp',x,x+2.15,4.15,4.3,3.1,3.2)
    for x in np.arange(-32,159,.76):
        box('wood',x,x+.2,-1.3,1.3,-1.35,-1.17)
    for y in (0,1.18):
        box('steel',-32,159,y-.055,y+.055,-1.04,-.91)
    for y in np.arange(2.09,2.58,.09):
        box('iron',-7,134,y,y+.027,0,.012)
    for y in np.arange(2.62,5.25,.5):
        box('iron',-7,134,y,y+.012,0,.005)
    for x in np.arange(-7,134,.5):
        box('iron',x,x+.012,2.6,5.29,0,.005)
    for x in range(-5,132,8):
        for y in (2.87,3.37,3.87,4.37):
            ring = [point(r.at(x+u,y+v),M+.009) for u,v in
                    [(-.24,0),(0,-.24),(.24,0),(0,.24)]]
            m.add('iron',[[ring[0],ring[1],ring[2]],[ring[0],ring[2],ring[3]]])


def hall_plan():
    parts = [landing(incline,0,3.3,-11),s.box(-4,-5,16,21),strip([(-1,4),(-50,4),(-68,9.75),(-72,9.75)],2),
             strip([(44,33),(44,18),(13,14)],2.5),strip([(42,-21),(39,-18.67),(22,-11),(11,-5)],2.2),
             landing(down,0,2.55,-15),strip([down.at(-12,0),(10,0)],2.55)]
    for e,(_,_,q) in zip(entries,stairs):
        parts.append(strip([e.at(run,0),e.at(run+1,0),q],W))
    parts.extend([s.box(14,12,30,24.5),landing(central,0,3.6,-10)])
    return s.union_all(parts).simplify(.001).difference(landing(central,0,2.55,9))


hall = hall_plan()
lobby = s.Polygon([*front.opening(0,10),front.at(11,10),*cannon.opening(0,2.55)[::-1],front.at(11,-10)])
exchange = s.union_all([s.box(-58,9,84,19),s.box(80,11.45,84,16.55),
                        s.box(sx,sy-2.55,-7,sy+2.55),
                        *[s.box(x-2,5.3,x+2,sep-5.3) for x in links],s.box(49,5.3,53,11)])
cuts = {'stairs':[[*e.opening(0,W),*e.opening(run,W)[::-1]] for e in entries],
        'cannon':[list(lobby.union(s.Polygon(escalator_cut(cannon,7,1.8,start=-.1)))
                       .buffer(-.03,join_style='mitre').exterior.coords)[:-1]]}


# The two Poultry stairs start inside the host building. Slope the outer
# approaches to meet the two surveyed pavement levels.
nine,g = entries[-2:]
clock = Axis((-72.79,11.665),(-5.81,-.28))
forecourt = s.Polygon([(-86,8.44),(-82.03,8.44),(-82.03,11.24),
                       (-75.2,11.24),*clock.opening(-.34,1.41)[::-1],(-76.1,13.97),(-86,13.97)])
approaches = [forecourt,landing(g,-3.8,1.33,3.8)]
for i,floor in enumerate(approaches,12):
    # A short overlap prevents a rounding seam where the stair meets the slab.
    area = floor.union(landing(entries[i],-.1,W,run+.1))
    cuts['stairs'][i] = list(area.buffer(-.045,join_style='mitre').exterior.coords)[:-1]


def lights(m,axis,a,b,h,width=1):
    if m.detail:
        for x in np.arange(a,b-1,3):
            for y in (-width,width):
                axis.box(m,'lamp',x,x+1.85,y-.1,y+.1,h+3.04,h+3.14)


def entrances(m):
    # The north opening spans the head of stair G, so lower its landing
    # and take the difference out of the stair. The clock approach slopes.
    g.box(m,'stone',-3.8,0,-1.33,1.33,-.85,-.65)
    for triangle in s.get_parts(s.constrained_delaunay_triangles(forecourt)):
        xy = list(s.geometry.polygon.orient(triangle).exterior.coords)[:3]
        def corner(p,d):
            return point(p,d-.85*np.clip((p[0]+82.03)/9.24,0,1))
        a,b,c = [corner(p,0) for p in xy]
        m.add('stone',[a,b,c])
        for u,v in zip(xy,xy[1:]+xy[:1]):
            if forecourt.boundary.covers(s.LineString([u,v])):
                m.add('stone',[[corner(u,0),corner(u,-.2),corner(v,0)],
                               [corner(v,0),corner(u,-.2),corner(v,-.2)]])
    for i,e in enumerate(entries):
        e.stairs(m,0,run,W,-.65 if e is g else 0,H,20 if e is g else 23)
        for y in (-W,W):
            e.box(m,'stone',0,run,y-.1,y+.1,H-.2,.86)
            e.box(m,'iron',0,run,y-.12,y+.12,.86,.94)
            if m.detail:
                e.box(m,'lamp',4,5,y-.11,y+.11,-.45,-.31)
                for x in np.arange(.4,run,.8):
                    e.box(m,'iron',x,x+.04,y-.13,y+.13,.94,1.16)
                e.box(m,'iron',0,run,y-.14,y+.14,1.16,1.22)
        e.box(m,'stone',run,run+.17,-W-.1,W+.1,H+3.2,.95)
        if i==4:
            e.box(m,'stone',0,run,-W,W,3.1,3.24,3.98)
            for y in (-W,W):
                e.box(m,'stone',0,run,y-.09,y+.09,0,3.12,3.98)
            for y in (-1.49,1.49):
                e.box(m,'stone',-.14,.34,y-.3,y+.3,0,4)
            e.box(m,'stone',-.14,.34,-1.35,1.35,3.1,4)


def junction(m):
    passage(m,grid,hall,[e.opening(run,W) for e in entries]+[down.opening(0,2.55),central.opening(0,2.55),incline.opening(0,3.3)],H)
    gates(m,down,H,.12)
    for x in (0,6,12):
        lights(m,Axis((x,0),(0,1)),-5,20,H)
    lights(m,Axis((-49,4),(1,0)),0,44,H)


def descent(m,e,h,steps):
    escalators(m,e,49,h,N,steps)
    e.box(m,'iron',-.035,.02,-2.55,2.55,h-.27,h)
    e.box(m,'iron',48.98,49.04,-2.55,2.55,N-.24,N)


def street(m):
    passage(m,grid,lobby,[front.opening(0,8),cannon.opening(0,2.55)],K,4.5)
    front.box(m,'steel',-.08,.1,-8,8,K-.16,K)
    m.prism('stone',list(lobby.exterior.coords)[:-1],K+4.5,K+6.4)
    gates(m,Axis(front.at(12,0),front.u),K,.12)
    descent(m,cannon,K,174)
    for y in (-9,9):
        front.box(m,'stone',-.24,.3,y-1,y+1,K,K+5.6)
        front.box(m,'steel',-.27,.31,y-1,y+1,K,K+1.1)
    front.box(m,'iron',-1.52,.2,-8,8,K+4.25,K+4.4)
    front.box(m,'blue',-.21,.14,-8,8,K+3.2,K+3.67)
    if m.detail:
        for y in np.arange(-7,8,1.4):
            front.box(m,'iron',-.16,.04,y-.035,y+.035,K+3.67,K+4.26)
            front.box(m,'lamp',-1,-.8,y-.06,y+.06,K+4.21,K+4.25)
        for y in (-7,-4,0,4,7):
            front.box(m,'lamp',.3,10,y-.09,y+.09,K+4.34,K+4.45)


def concourse(m):
    holes = [[(-58,11.45),(-58,16.55)],[(21,23.45),(21,28.55)],[(63.1,19),(70.9,19)],[(84,11.45),(84,16.55)],[(sx,sy-2.55),(sx,sy+2.55)]]
    for i,y in enumerate((5.3,sep-5.3)):
        holes.extend([[(x-2,y),(x+2,y)] for x in ((*links,51) if i==0 else links)])
    passage(m,north,exchange,holes,N)
    lights(m,Axis(at(-57,14),north.u),0,140,N)
    for x in links:
        lights(m,Axis(at(x,19),north.v),0,sep-25,N)
    if m.detail:
        for side in (-1,1):
            for j in range(12):
                y = 14+side*(2.1+j*.24)
                h = N+3.16-.82*(j/12)**2
                north.box(m,'tile',-58,84,y-.125,y+.125,h,N+3.2)
        for x in np.arange(-57,83,2):
            north.box(m,'steel',x,x+.022,9,19,N,N+.008)
            north.box(m,'iron',x,x+.024,11,17,N+3.17,N+3.2)
        for y in (9,19):
            for x in (*links,51):
                if y==19 and x==51:
                    continue
                for d in (-2.15,2.15):
                    north.box(m,'blue',x+d-.15,x+d+.15,y-.14,y+.14,N,N+3.2)
                north.box(m,'blue',x-2,x+2,y-.14,y+.14,N+2.74,N+3.2)


builders = {'stairs':entrances,'junction':junction,'lombard':lambda m: descent(m,down,H,140),
            'cannon':street,'concourse':concourse}
builders.update(central=passages,walkway=walkway)
platforms = ['northbound','southbound','westbound','eastbound']
builders['incline'] = city_link
platforms.extend(['city-7','city-8'])
builders['dock-link'] = dock_link
platforms.extend(['dlr-9','dlr-10'])
builders.update(monument=mon_hall,underpass=monument_link)
platforms.extend(['monument-1','monument-2'])
cuts['monument'] = [[*e.opening(0,1.24),*e.opening(flight,1.24)[::-1]] for e in heads]
names = list(builders)+platforms


def tracks():
    rows = []
    for i,r in enumerate(rails):
        def xyz(t):
            return [*np.round(r.at(t,0)+ORIGIN,3),round(LEVEL+levels[i]-.98,2)]
        if i in (8,9):
            for service in ('District','Circle'):
                rows.append(dict(station='Monument',line=service,platform=i-7,
                                 direction='eastbound' if i==8 else 'westbound',doors='left',
                                 stop=xyz(67 if i==8 else 60),points=[xyz(t) for t in
                                 sorted(set((-32,-7,*r.joints,134,159)))]))
            continue
        if i in (6,7):
            rows.append(dict(station='Bank',line='DLR',platform=i+3,
                             direction='outbound' if i==6 else 'inbound',doors='right',
                             stop=xyz(63.5),points=[xyz(t) for t in (159,134,63.5,-7,-32)]))
            continue
        if i in (4,5):
            rows.append(dict(station='Bank',line='Waterloo & City',platform=i+3,
                             direction='westbound',doors='right' if i==4 else 'left',
                             stop=xyz(63.5),points=[xyz(t) for t in
                             sorted((-32,-7,63.5,134,159),reverse=i==4)]))
            continue
        if i>=2:
            rows.append(dict(station='Bank',line='Central',platform=i+3,direction=platforms[i],
                             doors='right',stop=xyz(67),points=[xyz(t) for t in
                             sorted(set((-32,-7,*r.joints,67,134,159)),reverse=True)]))
            continue
        rows.append(dict(station='Bank',line='Northern',branch='Bank',platform=4-i,
                         direction=platforms[i],doors='left',stop=xyz(67),
                         points=[xyz(t) for t in (-32,-7,67,134,159)]))
    return rows


if __name__=='__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    for detail in (True,False):
        for name in names:
            m = Tube(PLATFORM if name in platforms else paint,detail,N)
            if name in ('dlr-9','dlr-10'):
                m.materials['blue'] = (0x007D82,0,.72)
                m.materials['tile'] = (0xDADFE0,0,.72)
            if name in platforms:
                i = platforms.index(name)
                if i>=8:
                    district(m,rails[i])
                else:
                    side_platform(m,rails[i],levels[i],doors[i],posters=i not in (6,7))
                if 4<=i<8:
                    # Cover the millimetre rounding seam between the end cap and bed.
                    for x in (-32,159):
                        rails[i].box(m,'iron',x-.05,x+.05,-1.92,1.92,levels[i]-1.38,levels[i]-1.346)
                if i in (6,7) and detail:
                    dock_wall(m,rails[i])
                if i in (4,5):
                    x = 133 if i==4 else -6
                    rails[i].box(m,'iron',x-.6,x+.6,-1.35,1.35,CITY-1.3,CITY+.22)
                    rails[i].box(m,'yellow',x-.7,x+.7,-1.36,1.36,CITY+.2,CITY+.32)
                if i in (2,3) and detail:
                    central_finish(m,rails[i],doors[i])
            else:
                builders[name](m)
            if name=='cannon':
                for parts in m.tris.values():
                    for t in parts:
                        t[:,:,1] -= K
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
