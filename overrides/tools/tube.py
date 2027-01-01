"""Shared geometry for island and side platforms. Plan axes are east and north."""
from functools import partial
import json

import numpy as np
import shapely as s

from kit import Model


class Tube(Model):
    def __init__(self, colours, detail, platform_level):
        super().__init__({name:(colour, .35 if name=='steel' else 0,.72) for name,colour in colours.items()})
        if 'black' in self.materials:
            self.materials['cap'] = self.materials['black']
            self.tris['cap'] = []
        self.detail = detail
        self.platform_level = platform_level


def point(p, h):
    return p[0], h, -p[1]


class Axis:
    joints = ()
    # Where the running tunnel of a station ends. It has to end where the trains still run straight.
    ends = (-32,159)

    def __init__(self, origin, direction):
        self.o = np.array(origin)
        self.u = direction / np.linalg.norm(direction)
        self.v = np.array([-self.u[1], self.u[0]])

    def at(self, x, y):
        return self.o + self.u*x + self.v*y

    def box(self, m, mat, a, b, c, d, lo, hi, drop=0):
        m.hexa(mat, [point(self.at(x, y), z - (drop if x == b else 0))
                     for z in (lo, hi) for x, y in ((a,c),(b,c),(b,d),(a,d))])

    def opening(self, x, w):
        return [self.at(x, -w), self.at(x, w)]

    def stairs(self, m, a, b, w, top, bottom, n, mechanical=False):
        rise = (top-bottom)/n
        if top==0:
            # Close the riser below the pavement at each street door.
            self.box(m,'iron',a-.08,a+.01,-w,w,-rise-.05,0)
        if m.detail:
            for i in range(n):
                x = a+(b-a)*i/n
                h = top-rise*(i+1)
                self.box(m,'iron', x,x+(b-a)/n,-w,w,h-.25,h)
                self.box(m,'steel' if mechanical else 'tile', x+(b-a)/n-.055,x+(b-a)/n,-w,w,h,h+.009)
        else:
            self.box(m,'iron', a,b,-w,w,top-.28,top,top-bottom)
        for y in ([-w,0,w] if mechanical else [-w,w]):
            width = .17 if mechanical else .035
            if mechanical or (bottom == m.platform_level and not (m.detail and self.joints)):
                self.box(m,'steel', a,b,y-width,y+width,top-.3,top+.88,top-bottom)
            if m.detail:
                self.box(m,'iron' if mechanical else 'wood', a,b,y-width,y+width,top+.88,top+.97,top-bottom)


class SmoothRail(Axis):
    """Fit a natural spline through mapped rail points and chord it for the mesh."""
    def __init__(self,rail,sections):
        from scipy.interpolate import CubicSpline
        super().__init__(rail.o,rail.u)
        self.t = rail.t
        control = [-32,*rail.joints,159]
        self.curve = CubicSpline(control,[rail.at(x,0) for x in control],bc_type='natural')
        self.joints = tuple(sorted(self.t(x) for x in sections))
        self.xs = [-32,*self.joints,159]
        self.east,self.north = self.curve(self.xs).T

    def at(self,x,y):
        return np.array([np.interp(x,self.xs,c) for c in (self.east,self.north)])+y*self.v

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)

    def points(self,origin,rail_height):
        # About two metres between samples, including the train centre.
        xy = self.curve(np.linspace(159,-32,97))
        return [[*p,rail_height] for p in np.round(xy+origin,3)]


def panel(m, axis, mat, a, b, y, lo, hi):
    # A single face, on the visible side of a wall.
    p,q,r,t = [point(axis.at(x,y),z) for x,z in [(a,lo),(b,lo),(b,hi),(a,hi)]]
    m.add(mat, [[p,q,r],[p,r,t]] if y<0 else [[r,q,p],[t,r,p]])


def tiles(m, axis, length, lo, hi, side, bond=False):
    def face(mat, a, b, z, h, depth):
        panel(m, axis,mat,a,b,side*depth,z,h)
    pitch = .095 if bond else .155
    for i,z in enumerate(np.arange(lo+.12,hi-.12,pitch)):
        face('steel',0,length,z,z+(.006 if bond else .015),.098)
        if bond:
            for x in np.arange(.1 if i%2 else .2,length,.2):
                face('steel',x-.003,x+.003,z+.006,min(z+pitch,hi-.1),.098)
    if not bond:
        for x in np.arange(.31,length,.31):
            face('steel',x-.008,x+.008,lo+.12,hi-.12,.1)
    for z in [lo+.07,hi-.17]:
        face('green',0,length,z,z+.1,.104)
    for x in np.linspace(0,length,max(2,round(length/1.7)+1)):
        face('green',max(0,x-.105),min(length,x+.105),lo+.07,hi-.07,.105)
        face('iron',max(0,x-.044),min(length,x+.044),lo,hi,.113)


def wall(m, a, b, lo, hi, mat='tile', trim=True, inside=1, bond=False):
    axis = Axis(a,b-a)
    length = np.linalg.norm(b-a)
    axis.box(m,mat,0,length,-.09,.09,lo,hi)
    if trim and m.detail:
        tiles(m, axis,length,lo,hi,inside,bond)


def room(m, edges, floor):
    # Each pair is a doorway. Connect successive jambs around the perimeter.
    ring = np.vstack(edges)
    m.prism('steel',ring,floor-.25,floor)
    outline = s.Polygon(ring)
    for tri in s.get_parts(s.constrained_delaunay_triangles(outline)):
        p = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add('tile',[point(q,floor+3.2) for q in p[::-1]])
    for i, edge in enumerate(edges):
        a = edge[-1]
        wall(m, a,edges[(i+1)%len(edges)][0],floor,floor+3.2,inside=1 if outline.exterior.is_ccw else -1)


def gates(m, es, H, half=.16):
    for y in [-2.4,-.8,.8,2.4]:
        es.box(m,'steel',-4.5,-3,y-half,y+half,H,H+1)
        if m.detail:
            es.box(m,'blue',-4.51,-2.99,y-.17,y+.17,H+.91,H+1.06)
            es.box(m,'stone',-4.4,-4.17,y-.1,y+.1,H+1.06,H+1.09)
    if m.detail:
        for y in [-1.8,1.8]:
            es.box(m,'lamp',-10,-.5,y-.13,y+.13,H+3.08,H+3.19)
        es.box(m,'blue',-3.8,-3.64,-2.6,2.6,H+2.38,H+2.89)
        for y in [-1.6,0,1.6]:
            es.box(m,'tile',-3.82,-3.8,y-.23,y+.23,H+2.58,H+2.68)


def escalators(m, es, length, H, L, steps):
    es.stairs(m,0,length,1.65,H,L,steps,True)
    for y in (-2.55,2.55):
        es.box(m,'tile',0,length,y-.1,y+.1,H-.3,H+3.2,H-L)
        if m.detail:
            es.box(m,'green',0,length,y-.12,y+.12,H+1.14,H+1.28,H-L)
    es.box(m,'tile',0,length,-2.55,2.55,H+3.2,H+3.38,H-L)
    for side in [-1,1]:
        es.box(m,'steel',0,length,side*1.65,side*2.55,H-.2,H+.84,H-L)
        if m.detail:
            for x in np.arange(.2,length-1.6,2):
                h = H+3.12-x*(H-L)/length
                es.box(m,'lamp',x,x+1.6,side*.74,side*.93,h,h+.08,1.6*(H-L)/length)


def last_stairs(m, rail, L, P, steps, width=1.15):
    if m.detail:
        for x in (-12,-10,-8):
            rail.box(m,'lamp',x,x+.9,-.16,.16,L+3.09,L+3.18)
        for y in (-.62,.62):
            rail.box(m,'lamp',-6.9,-.1,y-.08,y+.08,L+2.38,L+2.49,2.23)
    # A lintel joins the flat passage ceiling to the raised vault.
    rail.box(m,'tile',-7.12,-7,-width-.01,width+.01,L+2.52,L+3.2)
    rail.stairs(m,-7,0,width,L,P,steps)


def lining(m,rail,P,a,b,profile,mat):
    for joint in rail.joints:
        if a<joint<b:
            lining(m,rail,P,a,joint,profile,mat)
            a = joint
    for (y,h),(v,k) in zip(profile,profile[1:]):
        p,q,r,t = [point(rail.at(x,d),P+z) for x,d,z in [(a,y,h),(a,v,k),(b,v,k),(b,y,h)]]
        m.add(mat,[[p,q,r],[p,r,t]])


def tunnel_caps(m,rail,P,bore,ends=None):
    """The viewer skips cap faces where a running tunnel continues."""
    for x in ends or rail.ends:
        centre = point(rail.at(x,(bore[0][0]+bore[-1][0])/2),P)
        for a,b in zip(bore,bore[1:]+bore[:1]):
            p,q = [point(rail.at(x,y),P+h) for y,h in (a,b)]
            m.add('cap',[[centre,q,p] if x<0 else [centre,p,q]])


def write_tracks(path, name, origin, level, rail, P):
    tracks = []
    for number,y,direction in [(1,3.25,'northbound'),(2,-3.25,'southbound')]:
        def position(x):
            e,n = rail.at(x,y)
            return [round(origin[0]+e,3),round(origin[1]+n,3),round(level+P-.98,3)]
        points = [position(x) for x in (-32,0,*rail.joints,134,159)]
        tracks.append(dict(station=name,line='Northern',platform=number,
                           direction=direction,points=points if number==1 else points[::-1],
                           stop=position(67),doors='right'))
    path.write_text(json.dumps(tracks,indent=2)+'\n')


def platform(m, rail, P, width=1.15, vents=None):
    detail = m.detail
    box = partial(rail.box,m)
    # Vertical lower walls and a broad cream vault above the tracks.
    arch = [(-5.3*np.cos(t),.3+4.3*np.sin(t)) for t in np.linspace(0,np.pi,(49 if rail.joints else 97) if detail else 15)]
    section = [(-5.3,-1.35),*arch,(5.3,-1.35)]
    lining(m,rail,P,0,134,arch,'tile')
    raised = [(y,h+max(0,3.1-max(0,abs(y)-1.25)*1.5)) for y,h in arch]
    for (y,h),(v,k),(a,z),(b,t) in zip(raised,raised[1:],arch,arch[1:]):
        p,q,r,u = [point(rail.at(x,d),P+f) for x,d,f in [(-7,y,h),(-7,v,k),(0,b,t),(0,a,z)]]
        m.add('tile',[[p,q,r],[p,r,u]])
    box('iron',-32,159,-5.4,5.4,P-1.6,P-1.35)
    box('steel',0,134,-1.7,1.7,P-1.35,P)
    holes = []
    for side in (-1,1):
        centre = side*3.25
        bore = [(centre-1.91*np.cos(t),.48+1.91*np.sin(t)) for t in np.linspace(0,np.pi,21 if detail else 11)]
        bore = [(centre-1.91,-1.35),*bore,(centre+1.91,-1.35)]
        holes.append(s.Polygon(bore))
        tunnel_caps(m,rail,P,bore)
        for a,b in [(-32,-7),(134,159)]:
            lining(m,rail,P,a,b,bore,'iron')
        box('iron',-7,134,side*5.3,side*5.5,P-1.4,P+.31)
        for y in [-.75,.75]:
            box('steel',-32,159,centre+y-.0325,centre+y+.0325,P-1.16,P-.98)
        if not detail:
            continue
        for y in (centre,centre-side*1.18):
            box('iron',-32,159,y-.06,y+.06,P-1.04,P-.91)
            box('steel',-32,159,y-.055,y+.055,P-.91,P-.9)
            for x in np.arange(-31,159,3.04):
                box('tile',x,x+.14,y-.075,y+.075,P-1.18,P-1.04)
        for x in np.arange(-32,159,.76):
            box('wood',x,x+.18,centre-1.32,centre+1.32,P-1.35,P-1.17)
        for y,v,h,mat in [(1.61,1.7,.015,'tile'),(1.29,1.36,.012,'yellow'),(.67,1.13,.01,'tile')]:
            box(mat,0,134,side*y,side*v,P,P+h)
        # Three rows of low studs, with a bright and a shaded slope.
        for y in (.74,.9,1.06):
            for x in np.arange(.11,134,.36 if rail.joints else .22):
                a,b,c,d = [point(rail.at(x+u,side*y+v),P+h) for u,v,h in
                           [(-.033,0,.011),(0,-.033,.011),(.033,0,.011),(0,.033,.011)]]
                peak = point(rail.at(x,side*y),P+.023)
                m.add('steel',[[a,b,peak],[d,a,peak]])
                m.add('tile',[[b,c,peak],[c,d,peak]])
        for x in range(1,134):
            if side==1:
                box('iron',x,x+.012,-.67,.67,P,P+.004)
            if x%4==0:
                box('yellow',x,x+.12,side*1.29,side*1.61,P,P+.014)
        box('iron',0,134,side*.24,side*.46,P+4.18,P+4.56)
        for x in range(0,134,2):
            box('lamp',x,x+1.91,side*.26,side*.44,P+4.13,P+4.18)
        for x in (*range(-32,-7,2),*range(134,159,2)):
            lining(m,rail,P,x,x+.075,[(centre+(y-centre)*.98,h*.98) for y,h in bore],'steel')
        # The panels follow the lower quarter of the vault. Cream gaps show between frames.
        for i,x in enumerate(np.arange(.2,131,3.25)):
            def strip(a,b,lo,hi,depth,mat):
                angles = np.linspace(lo,hi,7)
                profile = [(side*(5.3-depth)*np.cos(t),.3+(4.3-depth)*np.sin(t)) for t in angles]
                lining(m,rail,P,a,b,profile[::-1] if side>0 else profile,mat)
            if vents and side<0 and vents[0]<x<vents[1]:
                for start in (x,x+1.55):
                    strip(start,start+.69,.09,.75,.045,'iron')
                continue
            strip(x,x+2.82,.025,.81,.04,'iron')
            strip(x+.07,x+2.75,.046,.79,.068,('tile','steel','wood','blue','steel')[i%5])
        box('iron',0,134,side*3.56,side*3.7,P+3.35,P+3.46)
        box('iron',0,134,side*5.22,side*5.32,P+.24,P+.44)
    for x in [-7,134]:
        profile = section if x==134 else [section[0],*raised,section[-1]]
        end = s.Polygon(profile).difference(s.union_all(holes))
        if x==-7:
            end = end.difference(s.box(-width,3.96,width,6.48))
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            p = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(rail.at(x,y),P+h) for y,h in (p if x==-7 else p[::-1])])
    for x in range(8,132,16):
        box('iron',x,x+3,-.23,.23,P+.35,P+.47)
        for a in [x+.35,x+2.45]:
            if detail:
                # Flared cast feet, each solid across its curved waist.
                profile = [(0,.21),(.04,.21),(.10,.15),(.18,.12),(.26,.13),(.34,.18),(.39,.23)]
                for (h,r),(k,t) in zip(profile,profile[1:]):
                    m.hexa('iron',[point(rail.at(u,v),P+z) for z,w in [(h,r),(k,t)]
                                   for u,v in [(a,-w),(a+.2,-w),(a+.2,w),(a,w)]])
            else:
                box('iron',a,a+.2,-.15,.15,P,P+.36)
        if detail:
            box('wood',x-.02,x+3.02,-.24,.24,P+.39,P+.53)
            box('iron',x+6,x+6.15,-.12,.12,P,P+4.6)
            box('steel',x+5.94,x+6.21,-.19,.19,P,P+.27)
            box('iron',x+5.99,x+6.16,-1.51,1.51,P+3.01,P+3.11)
            box('blue',x+6,x+6.17,-1.42,1.42,P+2.52,P+2.98)
            for y in [-1,1]:
                box('yellow',x+5.99,x+6.18,y-.15,y+.15,P+2.66,P+2.83)


PLATFORM = dict(tile=0xF4E8CD, wood=0x49352A, iron=0x272526, steel=0x999899,
                       black=0x030304, blue=0x48546A, yellow=0xF7C635, lamp=0xFFFFF8)


def cross_passage(m, axis, length, floor, half=1.4):
    """Level link with two open ends, measured between platform back walls."""
    box = partial(axis.box,m)
    box('steel',0,length,-half,half,floor-.22,floor)
    box('tile',0,length,-half,half,floor+3.2,floor+3.35)
    for y in (-half,half):
        box('tile',0,length,y-.075,y+.075,floor,floor+3.2)
        if m.detail:
            box('blue',0,length,y-.09,y+.09,floor+.85,floor+1.04)
            box('iron',0,length,y-.09,y+.09,floor,floor+.14)
    if m.detail:
        box('lamp',.12,length-.12,-.12,.12,floor+3.09,floor+3.19)


def platform_shell(m, rail, P, end_stair=False, start_stair=False):
    """Vault, bed, end faces and running rails shared by open and screened platforms."""
    box = partial(rail.box,m)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    tunnel_caps(m,rail,P,bore)
    low,high = rail.ends
    for a,b in [(low,-7),(134,high)]:
        lining(m,rail,P,a,b,bore,'iron')
    arch = [(-2,-1.35),(-2,1.05),*[(1.65-3.65*np.cos(t),1.05+3.52*np.sin(t))
            for t in np.linspace(0,np.pi*.79,37 if m.detail else 13)[1:]],(5.3,3.2)]
    lining(m,rail,P,-7,134,arch,'tile')
    end = s.Polygon([*arch,(5.3,-1.35)]).difference(s.Polygon(bore))
    for x in (-7,134):
        face = end.difference(s.box(2.1,0,4.9,3.2)) if (end_stair and x==134) or (start_stair and x==-7) else end
        for tri in s.get_parts(s.constrained_delaunay_triangles(face)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(rail.at(x,y),P+h) for y,h in (ring if x<0 else ring[::-1])])
    box('iron',low,high,-2.02,5.31,P-1.58,P-1.35)
    box('steel',-7,134,1.55,5.3,P-1.35,P)
    # The short portal edges round differently from the long platform in the GLB.
    box('steel',-7,134,5.22,5.38,P-.15,P-.002)
    box('tile',-7,134,5.22,5.38,P+3.202,P+3.3)
    for y in (-.75,.75):
        box('steel',low,high,y-.033,y+.033,P-1.16,P-.98)
    return arch


def side_platform(m, rail, P, openings, end_stair=False, start_stair=False, posters=True):
    """134 m platform to the left of the local axis. Back wall offset 5.3 m."""
    box = partial(rail.box,m)
    arch = platform_shell(m,rail,P,end_stair,start_stair)
    start = -7
    for a,b in sorted(openings)+[(134,134)]:
        if a>start:
            box('tile',start,a,5.3,5.42,P,P+3.2)
            if m.detail:
                for z,h in [(0,.16),(2.5,2.62),(3.02,3.2)]:
                    box('iron',start,a,5.24,5.3,P+z,P+h)
                for x in np.arange(start+.3,a-1.5,2.15):
                    box('iron',x,x+1.3,5.2,5.3,P+.51,P+2.25)
                    box('steel',x+.055,x+1.245,5.18,5.2,P+.565,P+2.195)
                if a-start>7:
                    x = (start+a)/2
                    box('wood',x-1.45,x+1.45,4.62,5.17,P+.38,P+.48)
                    box('wood',x-1.45,x+1.45,5.06,5.17,P+.48,P+.89)
                    for d in (-1,1):
                        box('iron',x+d,x+d+.09,4.7,5.1,P,P+.39)
        start = b
    if not m.detail:
        return
    low,high = rail.ends
    for y in (0,1.18):
        box('iron',low,high,y-.06,y+.06,P-1.04,P-.91)
        box('steel',low,high,y-.055,y+.055,P-.91,P-.9)
        for x in np.arange(low+1,high,3.04):
            box('tile',x,x+.14,y-.075,y+.075,P-1.18,P-1.04)
    for x in np.arange(low,high,.76):
        box('wood',x,x+.18,-1.32,1.32,P-1.35,P-1.17)
    for a,b,mat in [(1.55,1.66,'tile'),(1.91,1.99,'yellow'),(2.3,2.79,'tile')]:
        box(mat,-7,134,a,b,P,P+.012)
    for x in range(-6,134):
        box('iron',x,x+.012,2.8,5.29,P,P+.004)
    for x in np.arange(-6.9,133.9,.32):
        for y in (2.39,2.56,2.71):
            p,q = [point(rail.at(x+i,y+j),P+.013) for i,j in [(-.04,0),(0,-.035)]]
            m.add('steel',[[p,q,point(rail.at(x,y+.035),P+.026)]])
    box('iron',-7,134,1.8,2.12,P+4.26,P+4.55)
    for x in np.arange(-7,133,2):
        box('lamp',x,x+1.94,1.84,2.08,P+4.21,P+4.26)
    box('iron',-7,134,-2,-1.92,P-1.35,P-.19)
    for x in np.arange(-6.8,133,3.6):
        lining(m,rail,P,x,x+.025,[(y,h-.025) for y,h in arch[8:-1]],'steel')
    for i,x in enumerate(np.arange(-6.9,131,3.6) if posters else ()):
        def poster(left,right,depth,mat):
            profile = [(-2+depth,-.25),(-2+depth,1.05),
                       *[(1.65-(3.65-depth)*np.cos(t),1.05+3.52*np.sin(t))
                         for t in np.linspace(.1,.55,6)]]
            lining(m,rail,P,left,right,profile,mat)
        poster(x,x+3.55,.035,'blue')
        poster(x+.23,x+3.32,.065,('steel','tile','steel','blue')[i%4])
    for x in range(4,132,16):
        box('iron',x,x+.13,2.4,4.87,P+2.63,P+3.16)
        box('tile',x-.01,x+.14,2.48,4.78,P+2.71,P+3.08)
        box('iron',x,x+.09,3.35,3.41,P+3.15,P+4.2)


def surface(m, shape, h, mat, ceiling=False):
    for tri in s.get_parts(s.constrained_delaunay_triangles(shape)):
        ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add(mat,[point(q,h) for q in (ring[::-1] if ceiling else ring)])


def escalator_well(m, floor, axis, length, h):
    well = 3.2*length/-h
    floor = floor.difference(s.Polygon([*axis.opening(0,2.55),*axis.opening(well,2.55)[::-1]]))
    escalators(m,axis,length,0,h,round(-h/.18))
    axis.box(m,'iron',length-.08,length+.08,-2.55,2.55,h-.16,h-.002)
    axis.box(m,'iron',-.1,length,-2.65,2.65,-.68,-.46,-h)
    for y in (-2.55,2.55):
        axis.box(m,'tile',0,well+.1,y-.1,y+.1,-.15,3.42)
    axis.box(m,'tile',well-.03,well+.12,-2.6,2.6,-.1,3.42)
    axis.box(m,'steel',0,well+.12,-2.65,2.65,3.38,3.48)
    if m.detail:
        # Curved lining inside the straight collision shaft.
        profile = [(-2.46*np.cos(t),1.91+1.25*np.sin(t)) for t in np.linspace(0,np.pi,25)]
        for (y,z),(v,k) in zip(profile,profile[1:]):
            a,b,c,d = [point(axis.at(x,q),r+h*x/length) for x,q,r in
                       [(0,y,z),(0,v,k),(length,v,k),(length,y,z)]]
            m.add('tile',[[a,b,c],[a,c,d]])
        for x in np.arange(.18,length-1.55,1.78):
            z = 3.03+x*h/length
            axis.box(m,'lamp',x,x+1.5,-.115,.115,z,z+.09,-1.5*h/length)
        for x in np.arange(.7,length-1.2,1.55):
            z = x*h/length
            for y in (-2.41,2.41):
                axis.box(m,'blue',x,x+1.12,y-.035,y+.035,z+1.23,z+2.18)
                axis.box(m,'steel',x+.055,x+1.065,y-.05,y+.05,z+1.29,z+2.12)
    return floor


def passage(m, grid, shape, holes, h, height=3.2):
    """Build joined passages in the track frame, leaving the listed portals open."""
    at = grid.at
    ring = s.Polygon([at(x,y) for x,y in shape.exterior.coords],
                     [[at(x,y) for x,y in r.coords] for r in shape.interiors])
    surface(m,ring,h,'steel')
    surface(m,ring,h+height,'tile',True)
    if height>3.2:
        for a,b in holes:
            wall(m,at(*a),at(*b),h+3.2,h+height,trim=False)
    edges = shape.boundary.difference(s.union_all([s.LineString(p).buffer(.00001) for p in holes]))
    for part in s.get_parts(edges):
        for a,b in zip(part.coords,list(part.coords)[1:]):
            start,end = at(*a),at(*b)
            wall(m,start,end,h,h+height,trim=False)
            if m.detail:
                axis = Axis(start,end-start)
                width = np.linalg.norm(end-start)
                for v in (-.095,.095):
                    panel(m,axis,'blue',0,width,v,h+.82,h+.96)
                    panel(m,axis,'iron',0,width,v,h,h+.12)
                    for z in np.arange(.2,3.1,.22):
                        panel(m,axis,'steel',0,width,v,z+h,z+h+.012)
    if m.detail:
        for x,y in s.get_coordinates(shape.centroid):
            if shape.contains(s.Point(x,y)):
                grid.box(m,'lamp',x-.6,x+.6,y-.16,y+.16,h+3.09,h+3.18)


def lift_front(m, face, floor):
    """Closed lift doors facing the negative side of the wall axis."""
    box = partial(face.box,m)
    box('iron',-1.13,1.13,-.15,.04,floor,floor+2.65)
    for x in (-.92,.015):
        box('steel',x,x+.905,-.2,-.15,floor+.02,floor+2.24)
    if m.detail:
        for x in (-.9,.04):
            for i in range(5):
                box('iron',x+.17*i,x+.17*i+.009,-.21,-.2,floor+.03,floor+2.21)
        box('tile',-.29,.29,-.21,-.15,floor+2.33,floor+2.53)
        box('steel',.96,1.08,-.22,-.15,floor+.93,floor+1.27)
        box('green',.99,1.05,-.24,-.22,floor+1.05,floor+1.11)


def spiral_stair(m, frame, bottom, steps=70):
    """Clockwise descent of whole turns plus a half turn. Both landings meet the positive y wall."""
    def polar(i,r):
        t = -i*np.pi/10
        return frame.at(r*np.cos(t),r*np.sin(t))

    # Each annular wedge becomes a sloping slab in the solid.
    for i in range(steps):
        lo,hi = bottom*(i+1)/steps,bottom*i/steps
        for mat,r,R,d,h in [('iron',.95,2.95,-.19,0),('steel',2.89,2.98,0,.92)]:
            def corner(j,r,z):
                level = lo if j==i+1 or (m.detail and mat=='iron') else hi
                return point(polar(j,r),level+z)
            skip = (2,4)
            if steps>70:
                skip = (2,3,4,5) if mat=='iron' else (0,2,4,5)
            m.hexa(mat,[corner(j,radius,z) for z in (d,h)
                        for j,radius in [(i,r),(i,R),(i+1,R),(i+1,r)]],
                   skip=() if m.detail else skip)
        if m.detail:
            m.hexa('tile',[point(polar(j,r),lo+z) for z in (0,.012)
                           for j,r in [(i+.93,.96),(i+.93,2.88),(i+1,2.88),(i+1,.96)]])
            m.beam('wood',point(polar(i,2.88),hi+.94),point(polar(i+1,2.88),lo+.94),
                   .08,.09,point((polar(i+.5,1)-frame.o),0))
    m.prism('tile',[polar(i,1) for i in range(20)],bottom-.25,3.25)
    for side,h in [(1,0),(-1,bottom)]:
        frame.box(m,'steel',side*.95,side*2.95,0,3.4,h-.19,h)
        for x in (.98,2.92):
            frame.box(m,'iron',side*x-.04,side*x+.04,0,3.4,h,h+.92)
    if m.detail:
        for i in range(0,steps,5):
            m.beam('lamp',point(polar(i,1.12),bottom*i/steps+2.35),
                   point(polar(i+1,1.12),bottom*(i+1)/steps+2.35),.075,.12,point(polar(i+.5,1)-frame.o,0))


def spiral_shaft(m, shaft, H, steps=70):
    # The box around the flights has one top doorway and one bottom doorway.
    spiral_stair(m,shaft,H,steps)
    box = lambda *args: shaft.box(m,*args)
    box('iron',-3.45,3.45,-3.45,3.45,H-.42,H-.2)
    for x in (-3.4,3.4):
        box('tile',x-.07,x+.07,-3.48,3.45,H-.25,3.95)
    box('tile',-3.45,3.45,-3.47,-3.33,H-.25,3.95)
    for a,b in [(-3.45,-2.95),(-.95,.95),(2.95,3.45)]:
        box('tile',a,b,3.33,3.47,H-.25,3.95)
    box('tile',-2.95,-.95,3.33,3.47,H+3.2,3.95)
    box('tile',.95,2.95,3.33,3.47,H-.25,0)
    box('iron',-2.95,-.95,3.33,3.47,H-.28,H)


def escalator_cut(axis, length, shoulder, half=1.62, outer=2.48, start=.2):
    """Widen the cut only once the raised side casings are below the pavement."""
    edge = [(start,half),(shoulder,half),(shoulder,outer),(length,outer)]
    return [axis.at(x,-w) for x,w in edge]+[axis.at(x,w) for x,w in reversed(edge)]


porcelain = dict(tile=0xEFECE4,iron=0x23242A,stone=0xADA6A1,steel=0x93979B,
                 clear=0x94A6A9,black=0x030303,lamp=0xFFFFFA,blue=0x604B73)


def elizabeth(m,a,doors,E,length=216):
    """Screened Elizabeth line platform. The frame looks down the platform with the wall on the left."""
    def box(mat,x,u,y,v,z,h):
        a.box(m,mat,x,u,y,v,E+z,E+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    curve = [(3.35+4.65*np.sin(t),.82+3.65*np.cos(t)) for t in np.linspace(0,np.pi/2,19 if m.detail else 6)]
    arch = [(-2,-1.35),(-2,4.47),*curve]
    end = s.Polygon([*arch,(8,-1.35)]).difference(s.Polygon(bore))
    for x,t in [(0,-25),(length,length+25)]:
        lining(m,a,E,*sorted((x,t)),bore,'iron')
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(a.at(x,y),E+h) for y,h in (ring if x==0 else ring[::-1])])
    tunnel_caps(m,a,E,bore,(-25,length+25))
    for x in range(-25,length+25,14):
        box('iron',x-.01,min(x+14.01,length+25.01),-2.08,2.08,-1.56,-1.35)
    box('iron',0,length,2,8,-1.56,-1.35)
    box('stone',0,length,1.55,8,-1.35,0)
    for y in (-.75,.75):
        box('steel',-25,length+25,y-.035,y+.035,-1.16,-.98)
    box('clear' if m.detail else 'steel',0,length,1.65,1.7,0,2.55)
    box('iron',0,length,1.61,1.88,2.54,4.47)
    box('iron',0,length,1.62,1.82,0,.18)
    # The arch flattens above each side opening.
    for u,v in zip([0]+[x+2 for x in doors],[x-2 for x in doors]+[length]):
        lining(m,a,E,u,v,arch,'tile')
        box('tile',u,v,7.99,8.1,0,.83)
        box('iron',u,v,7.92,8,0,.16)
        if m.detail:
            for x in np.arange(u+.4,v,1.25):
                lining(m,a,E,x,min(v,x+.019),[(y-.012,h-.012) for y,h in curve],'steel')
            for y,h in curve[2::3]:
                box('steel',u,v,y-.025,y,h-.016,h+.005)
    flat = [*arch[:3],(8,4.47),(8,3.2)]
    cheek = s.Polygon([*flat[2:],(8,.82),*curve[::-1]]).buffer(0)
    for x in doors:
        lining(m,a,E,x-2,x+2,flat,'tile')
        for u in (x-2,x+2):
            for tri in s.get_parts(s.constrained_delaunay_triangles(cheek)):
                ring = np.array(tri.exterior.coords)[:3]
                pts = [point(a.at(u,y),E+h) for y,h in ring]
                m.add('tile',[pts,pts[::-1]])
        box('steel',x-2,x+2,7.92,8.08,-.15,-.002)
        box('tile',x-2,x+2,7.92,8.08,3.202,3.31)
    if not m.detail:
        return
    box('iron',0,length,-2,-1.95,-1.35,3.1)
    box('lamp',0,length,1.9,2.84,4.22,4.36)
    box('steel',0,length,1.7,1.91,2.64,2.78)
    box('blue',0,length,1.7,1.74,1.15,1.19)
    box('lamp',0,length,1.88,1.9,3.42,4.17)
    for x in np.arange(0,length,1.5):
        box('iron',x,x+.034,1.9,1.94,3.38,4.22)
        box('steel',x,x+.035,1.91,2.93,4.19,4.22)
    for x in np.arange(6,length-1,12):
        if min(abs(x-t) for t in doors)>4:
            lining(m,a,E,x,x+1.54,[(y-.05,h-.06) for y,h in curve[10:]]+[(7.94,.28)],'stone')
    for x in np.arange(0,length,1.5):
        box('iron',x,x+.07,1.62,1.8,.15,2.56)
        box('steel',x,x+.016,1.82,7.96,0,.004)
    for x in np.arange(0,length,6):
        box('iron',x,x+.2,1.6,1.91,0,2.65)
        box('lamp',x+.2,x+2.95,1.81,1.9,2.35,2.45)
    for y in np.arange(2,8,1.5):
        box('steel',0,length,y,y+.015,0,.005)
