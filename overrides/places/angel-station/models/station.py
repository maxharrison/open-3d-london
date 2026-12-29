"""Angel. Local x follows the northbound track towards Old Street."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, SmoothRail, PLATFORM, Tube, escalator_cut, gates, lining, passage, point, side_platform, tunnel_caps

ROOT = Path(__file__).parent
ORIGIN = (531557.53,183088.41)
LEVEL = 34.53
P = -1.6-LEVEL
I = -27.5
grid = Axis((0,0),(63.34,-17.62))
at = grid.at
paint = dict(tile=0xF4EFE1,stone=0xB9A88A,iron=0x27272B,steel=0x969B9D,
             blue=0x1B336B,green=0x256658,wood=0x923829,lamp=0xFFFFF5)


def axis(x,y,u=1,v=0):
    return Axis(at(x,y),at(u,v))


def opening(e,x,w):
    return [(p@grid.u,p@grid.v) for p in e.opening(x,w)]


class Rail(Axis):
    """Local travel is reversed so both platform faces are on the left."""
    def __init__(self,stop,sign,profile):
        super().__init__(at(*stop),sign*grid.u)
        self.sign,self.stop,self.profile = sign,stop,profile
        self.joints = tuple(sorted(self.t(x) for x,y in profile[1:-1]))

    def t(self,x):
        return 63.5+self.sign*(x-self.stop[0])

    def at(self,t,y):
        x = self.stop[0]+(t-63.5)*self.sign
        return at(x,np.interp(x,*zip(*self.profile))+self.sign*y)

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


def local(p):
    return (p@grid.u,p@grid.v)


south_stop = local(np.array([63.81,-87.32])-[57.53,-111.59])
south = Rail(south_stop,-1,[(-96,30.08),(-83.2,31.15),(-65.37,31.39),south_stop,(96,15.68)])
south = SmoothRail(south,[-90,-83,-77,-71,-65,-59,-53,-45,-33,-18,south_stop[0],18,36,56,77])
north = Rail((0,0),1,[(-96,-.96),(-65.75,0),(96,0)])
rails = [south,north]
levels = [P,P]
platforms = ['southbound','northbound']
bays = (-56,-30,5,49)
doors = [[(r.t(x)-2,r.t(x)+2) for x in bays] for r in rails]
back = 9.75
end_x,end_y = local(south.at(134,6))
lower = axis(end_x-17,end_y)
upper = axis(-121,117,0,-1)
long_run = np.sqrt(60.97**2-I**2)


def wide(m):
    # A single vault covers the surviving track, former island and filled road.
    def box(mat,a,b,c,d,z,h):
        south.box(m,mat,a,b,c,d,P+z,P+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    tunnel_caps(m,south,P,bore)
    for a,b in ((-32,-7),(134,159)):
        lining(m,south,P,a,b,bore,'iron')
    arch = [(-2,-1.35),(-2,1.05),*[(4-6*np.cos(t),1.05+5.08*np.sin(t))
            for t in np.linspace(0,2.70,49 if m.detail else 17)[1:]],(back,3.2)]
    lining(m,south,P,-7,134,arch,'tile')
    end = s.Polygon([*arch,(back,-1.35)]).difference(s.Polygon(bore))
    for x in (-7,134):
        shape = end if x<0 else end.difference(s.box(3.45,0,8.55,3.2))
        for tri in s.get_parts(s.constrained_delaunay_triangles(shape)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(south.at(x,y),P+h) for y,h in (ring if x<0 else ring[::-1])])
    box('iron',-32,159,-2.02,2,-1.58,-1.35)
    for x in (-32,159):
        box('iron',x-.05,x+.05,-1.92,1.92,-1.49,-1.34)
    box('steel',-7,134,1.55,back,-1.35,0)
    # Overlap the independently rounded passage floors and soffits.
    box('steel',-7,134,back-.12,back+.12,-.1,-.002)
    box('tile',-7,134,back-.12,back+.12,3.202,3.3)
    for y in (-.75,.75):
        box('steel',-32,159,y-.034,y+.034,-1.16,-.98)
    start = -7
    for a,b in sorted(doors[0])+[(134,134)]:
        box('tile',start,a,back,back+.12,0,3.23)
        if m.detail:
            box('iron',start,a,back-.08,back,0,.18)
            box('blue',start,a,back-.08,back,2.41,2.63)
            for x in np.arange(start+1,a-2.5,4):
                box('iron',x,x+2.26,back-.12,back,.55,2.28)
                box('steel',x+.07,x+2.19,back-.14,back-.12,.62,2.21)
        start = b
    if not m.detail:
        return
    for i,x in enumerate(np.arange(-6.9,131,3.7)):
        frame = [(-1.96,.02),*[(y+.04,z) for y,z in arch[1:10]]]
        lining(m,south,P,x,x+3.46,frame,'iron')
        lining(m,south,P,x+.09,x+3.37,[(y+.03,z) for y,z in frame[1:-1]],('blue','steel','wood')[i%3])
    for x in np.arange(-6.7,133,1.2):
        for a,b in ((30,34),(35,39)):
            lining(m,south,P,x,x+.98,[(y-.04,z-.07) for y,z in arch[a:b]],'iron')
    for y in (0,1.18):
        box('iron',-32,159,y-.06,y+.06,-1.04,-.91)
        box('steel',-32,159,y-.055,y+.055,-.91,-.9)
    for x in np.arange(-32,159,.76):
        box('wood',x,x+.18,-1.32,1.32,-1.35,-1.17)
    for y,w,mat in [(1.55,.21,'tile'),(1.96,.08,'yellow'),(2.32,.49,'tile')]:
        box(mat,-7,134,y,y+w,0,.012)
    for x in np.arange(-6.9,133,.32):
        for y in (2.41,2.57,2.73):
            m.add('steel',[[point(south.at(x+i,y+j),P+z) for i,j,z in
                            [(-.04,0,.013),(0,-.035,.013),(0,.035,.026)]]])
    for x in np.arange(-7,134,10):
        box('wood',x,x+.16,2.82,back,0,.005)
    for y in (3,7.95,9.32):
        box('iron',-7,134,y,y+.15,0,.005)
    for y in (2.15,6.7):
        box('iron',-7,134,y-.18,y+.18,5.13,5.31)
        for x in np.arange(-7,133,2):
            box('lamp',x,x+1.92,y-.13,y+.13,5.07,5.13)
    for x in np.arange(-6,132,3.6):
        lining(m,south,P,x,x+.04,[(y,h-.03) for y,h in arch[4:-1]],'steel')
    for x in (7,37,73,103):
        box('wood',x,x+3.4,8.56,9.5,.36,.48)
        box('wood',x,x+3.4,9.36,9.45,.48,1)
        for t in (.32,2.94):
            box('iron',x+t,x+t+.12,8.61,9.42,0,.39)
        box('iron',x,x+.14,2.93,5.78,2.74,3.41)
        box('tile',x-.01,x+.15,3.04,5.67,2.81,3.33)
        for v in (3.32,5.38):
            box('iron',x,x+.09,v,v+.07,3.41,5.96)


def links(m):
    for j,x in enumerate(bays):
        holes = [[local(r.at(t,w)) for t in doors[i][j]]
                 for i,(r,w) in enumerate(zip(rails,(back,5.3)))]
        shape = s.Polygon(np.vstack(holes))
        passage(m,grid,shape,holes,P)
        grid.box(m,'lamp',x-.13,x+.13,5.43,shape.bounds[3]-.37,P+3.08,P+3.16)


hall = s.box(-125.85,117,-116.95,128.26)
mid = s.union_all([s.box(-124.45,end_y-3.6,-117.55,117-long_run),
                   s.box(-121,end_y-2.55,end_x-17,end_y+2.55)])
rooms = [(hall,0),(mid,I)]
cuts = {'upper':[escalator_cut(upper,8,1.85,half=2.45,outer=3.38)]}


def entrance(m):
    passage(m,grid,hall,[opening(upper,0,3.45),[(-125.59,128.26),(-117.99,128.26)]],0,3.65)
    gates(m,upper,0,.12)
    box = lambda *args: grid.box(m,*args)
    box('stone',-126,-116.84,116.9,128.5,3.65,3.85)
    box('stone',-126.06,-124.56,103.26,117,0,3.8)
    box('stone',-126,-116.84,128.23,128.55,3.19,3.79)
    box('blue',-125.9,-116.94,128.55,128.63,3.25,3.73)
    for x in (-125.74,-117.51):
        box('stone',x-.18,x+.18,128.13,128.56,0,3.2)
    if m.detail:
        for z in (.22,.65,1.08,1.51,1.94,2.37,2.8):
            box('steel',-117.99,-116.85,128.35,128.57,z,z+.018)
        for x in (-125.34,-124.37,-118.38):
            box('blue',x-.39,x+.39,123,123.68,0,2.04)
            box('steel',x-.35,x+.35,123.68,123.74,.52,1.98)
            box('iron',x-.28,x+.28,123.74,123.76,1.12,1.58)
        for y in (119,122.6,126.3):
            box('lamp',-125.41,-117.35,y-.54,y+.54,3.39,3.61)
            for x in np.arange(-125,-117,.9):
                box('steel',x,x+.025,y-.54,y+.54,3.38,3.4)
            box('wood',-125.7,-117.1,y,y+.14,0,.008)


def bank(m,e,length,top,bottom,count,w):
    drop = top-bottom
    half = .825*count
    def slope(mat,y,v,z,h):
        e.box(m,mat,0,length,y,v,top+z,top+h,drop)
    for y in np.arange(-half,half,1.65):
        Axis(e.at(0,y+.825),e.u).stairs(m,0,length,.825,top,bottom,int(np.ceil(drop/.174)))
    for y in np.linspace(-half,half,count+1):
        slope('steel',y-.13,y+.13,-.28,.99)
        slope('iron',y-.09,y+.09,.99,1.07)
    for k in [-1,1]:
        slope('steel',k*half,k*w,-.25,.89)
        slope('tile',k*w-.1,k*w+.1,-.3,3.21)
        if m.detail:
            slope('lamp',k*(w-.46),k*(w-.13),2.26,2.39)
            slope('steel',k*(w-.52),k*(w-.12),2.39,2.46)
            for j,x in enumerate(np.arange(.1,length-1,1.26)):
                h = top-x*drop/length
                e.box(m,('blue','stone','wood')[j%3],x,x+1.14,k*(w-.14),k*(w-.1),
                      h+1.14,h+2.15,1.14*drop/length)
    if m.detail:
        def vault(a,b,mat,inset):
            def vertex(x,y):
                z = top+3.19-.94*(y/w)**2-x*drop/length-inset
                return point(e.at(x,y),z)
            ys = np.linspace(-w,w,21)
            for y,v in zip(ys,ys[1:]):
                p,q,r,t = vertex(a,y),vertex(a,v),vertex(b,v),vertex(b,y)
                m.add(mat,[[p,q,r],[p,r,t]])
        vault(0,length,'tile',0)
        for x in np.arange(.4,length-.03,1.4):
            vault(x,x+.018,'steel',.008)
    e.box(m,'iron',-.08,.02,-w,w,top-.32,top)
    slope('tile',-w,w,3.2,3.39)
    e.box(m,'steel',length-.09,length+.08,-w,w,bottom-.21,bottom)


def concourse(m):
    passage(m,grid,mid,[opening(upper,long_run,3.45),opening(lower,0,2.55)],I)
    for e,length in [(axis(-121,end_y,0,1),117-long_run-end_y),(axis(-121,end_y),end_x+104)]:
        for x in np.arange(0,length-2,3):
            e.box(m,'lamp',x,x+1.96,-.22,.22,I+3.1,I+3.19)


builders = dict(entrance=entrance,upper=lambda m:bank(m,upper,long_run,0,I,3,3.45),
                concourse=concourse,lower=lambda m:bank(m,lower,17,I,P,2,2.55),
                links=links,southbound=wide,northbound=lambda m:side_platform(m,north,P,doors[1]))
names = list(builders)


if __name__=='__main__':
    for name,build in builders.items():
        for detail in (True,False):
            m = Tube(PLATFORM if name in platforms else paint,detail,P)
            build(m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
    tracks = []
    for i,r in enumerate(rails):
        def xyz(t):
            return [*np.round(r.at(t,0)+ORIGIN,3),-2.58]
        ts = sorted(set((-32,-7,*r.joints,63.5,134,159)),reverse=True)
        points = r.points(ORIGIN,-2.58) if i==0 else [xyz(t) for t in ts]
        tracks.append(dict(station='Angel',line='Northern',branch='Bank',platform=i+1,
                           direction=platforms[i],doors='right',stop=xyz(63.5),points=points))
    (ROOT/'tracks.json').write_text(json.dumps(tracks,indent=2)+'\n')
