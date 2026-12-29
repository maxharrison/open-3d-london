"""Moorgate Underground. Local plan coordinates are metres along Moorgate and Moorfields."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, SmoothRail, PLATFORM, Tube, escalator_cut, escalators, gates, lift_front, passage, point, side_platform, tunnel_caps, lining

ROOT = Path(__file__).parent
ORIGIN = (532721.05,181688.15)
LEVEL = 14.
H, I, N = -3.6,-19.3,-25.3
grid = Axis((0,0),(.951056516,-.309016994))
at = grid.at
paint = dict(tile=0xF3EFE2,steel=0xA5A7A8,iron=0x23252B,blue=0x10286D,
             wood=0x84654D,green=0x962E26,stone=0xC8B59F,lamp=0xFFFFF6)


def axis(x,y,u=0,v=1):
    return Axis(at(x,y),at(u,v))


def portal(e,x,w):
    return [(p@grid.u,p@grid.v) for p in e.opening(x,w)]


def strip(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


def run(e,a,b,w):
    return strip([e.at(a,0),e.at(b,0)],w)


def lights(m,e,a,b,z,w=1):
    if m.detail:
        for x in np.arange(a,b-1.5,2.5):
            for y in (-w,w):
                e.box(m,'lamp',x,x+1.98,y-.11,y+.11,z+3.05,z+3.16)


def gate(m,e,z,w):
    for y in (-w,w):
        e.box(m,'iron',-.14,.14,y-.1,y+.1,z,z+3.19)
    e.box(m,'blue',-.12,.12,-w,w,z+2.72,z+3.15)
    if m.detail:
        for y in np.arange(-w,w,.53):
            e.box(m,'steel',-.05,.05,y,y+.055,z,z+1.17)
        e.box(m,'iron',-.065,.065,-w,w,z+1.12,z+1.2)


def descent(m,e,length,top,bottom):
    escalators(m,e,length,top,bottom,int(np.ceil((top-bottom)/.175)))
    e.box(m,'iron',-.05,.05,-2.55,2.55,top-.23,top)
    e.box(m,'tile',-.07,.07,-2.55,2.55,top+3.19,top+3.22)
    if m.detail:
        for side in (-1,1):
            for j in range(10):
                y = side*(1.08+j*.14)
                e.box(m,'tile',0,length,y-.072,y+.072,top+3.19-.008*j*j,top+3.21,top-bottom)
            for x in np.arange(.6,length-1.3,2.15):
                h = top-(top-bottom)*x/length
                y = side*2.44
                e.box(m,'iron',x,x+1.2,y-.028,y+.028,h+1.23,h+2.19,1.2*(top-bottom)/length)
                e.box(m,'stone',x+.05,x+1.15,y-.04,y+.04,h+1.28,h+2.14,1.1*(top-bottom)/length)


def steps(m,e,length,w,top,bottom):
    e.stairs(m,0,length,w,top,bottom,int(np.ceil((top-bottom)/.17)))
    e.box(m,'iron',-.05,.05,-w,w,top-.24,top)
    e.box(m,'tile',0,length,-w,w,top+3.2,top+3.35,top-bottom)
    for y in (-w,w):
        e.box(m,'tile',0,length,y-.1,y+.1,top-.25,top+3.23,top-bottom)
    if m.detail:
        e.box(m,'lamp',0,length,-.15,.15,top+3.11,top+3.16,top-bottom)


# Both Northern tracks bend west towards Old Street. Sections stay parallel.
class Rail(Axis):
    def __init__(self,sign,xs):
        super().__init__(at(0,0),sign*grid.v)
        self.sign,self.xs = sign,xs
        self.joints = tuple(sorted(self.t(y) for y in (13,60,98,133,154)))

    def t(self,y):
        return 63.5+self.sign*(y-83.5)

    def at(self,x,y):
        along = 83.5+self.sign*(x-63.5)
        return at(np.interp(along,(-13,13,60,98,133,154,180),self.xs)-self.sign*y,along)

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


rails = [Rail(-1,[20,17.4,16.6,15.8,12.4,10.4,8.9]),
         Rail(1,[39.5,41.3,43,43.6,40.7,37.8,35])]
rails[1] = SmoothRail(rails[1],[3,12,21,32,77,83.5,92,99,106,114,122,131,155,164])
levels = [N,N+.1]
platforms = ['northern-7','northern-8']
bays = (17,74,140,103)
doors = [[(r.t(y)-2,r.t(y)+2) for y in bays] for r in rails]
entries = [axis(0,0,1,0),axis(19.4,.48,-1,0),axis(40.76,-.46,1,0)]
main = axis(-1.35,10)
flights = [axis(32,36,0,-1),axis(32,55)]
hall = s.union_all([s.box(-5,-10,52,-3),s.box(-5,-4,4,10).difference(s.box(0,-1.65,5,1.65)),s.box(3,3,14,7),
                    s.box(7,-4,12.4,5),s.box(47.76,-5,52,2)]).simplify(.001)
landing = s.union_all([s.box(-3.9,40,34,46),s.box(30,36,34,55)]).simplify(.001)
rooms = [(hall,H),(landing,I)]
cuts = {'entrances':[[*e.opening(0,1.65),*e.opening(7,1.65)[::-1]] for e in entries]}
street = [(e,1.65) for e in entries]


def entrances(m):
    for e,w in street[:3]:
        steps(m,e,7,w,0,H)
        for sign in (-1,1):
            y = sign*w
            e.box(m,'stone',-.18,.3,y-.38,y+.38,0,3.85)
            e.box(m,'wood',-.21,.33,y-.4,y+.4,0,.8)
            e.box(m,'iron',-.23,.23,y-.12,y+.12,0,3.08)
            if m.detail:
                for z in np.arange(.85,3.8,.42):
                    e.box(m,'steel',-.19,-.18,y-.38,y+.38,z,z+.016)
                e.box(m,'iron',-.25,-.22,y-.31,y+.31,1.13,2.36)
                e.box(m,'tile',-.26,-.25,y-.27,y+.27,1.18,2.31)
                e.box(m,'blue',-.27,-.26,y-.27,y+.27,2.08,2.28)
                e.box(m,'stone',-.3,.32,y-.43,y+.43,2.8,2.89)
                e.box(m,'iron',0,7,y-.16,y+.16,.86,.94,-H)
        e.box(m,'stone',-.16,.34,-w-.38,w+.38,3.16,4.04)
        e.box(m,'iron',-.84,.35,-w-.49,w+.49,2.92,3.33)
        e.box(m,'blue',-.86,-.84,-w-.4,w+.4,2.98,3.28)
        if m.detail:
            e.box(m,'lamp',-.71,-.32,-w,w,2.87,2.92)


def ticket(m):
    holes = [portal(e,7,1.65) for e in entries]+[portal(main,0,2.55)]
    holes.extend([portal(shafts[0],0,1.75),portal(eastbound,0,1.6)])
    holes.append(portal(gn,0,2.55))
    passage(m,grid,hall,holes,H)
    gates(m,main,H,.12)
    lights(m,axis(-4,-6.5,1,0),0,55,H,1.65)
    if m.detail:
        for x in range(-3,51,3):
            grid.box(m,'iron',x,x+.018,-9.94,-3.06,H,H+.005)
            grid.box(m,'stone',x,x+.24,-9.98,-9.62,H,H+3.2)
        for x in (15,16.5,18,19.5):
            grid.box(m,'blue',x,x+1.3,-10,-9.28,H,H+2.14)
            grid.box(m,'iron',x+.13,x+1.16,-9.32,-9.24,H+.91,H+1.73)
            grid.box(m,'lamp',x+.2,x+1.09,-9.24,-9.21,H+1.15,H+1.57)


def lower(m):
    descent(m,main,30,H,I)
    if m.detail:
        for x in np.arange(.3,29.9,.88):
            z = H+3.18-x*(H-I)/30
            main.box(m,'iron',x,x+.033,-1,1,z-.03,z+.015,.033*(H-I)/30)
    passage(m,grid,landing,[portal(main,30,2.55)]+[portal(e,0,1.6) for e in flights],I)
    lights(m,axis(-3,43,1,0),0,36,I)
    for e in flights:
        steps(m,e,17,1.6,I,N)
        e.box(m,'steel',16.92,17.08,-1.6,1.6,N-.12,N)


def links(m):
    for j,y in enumerate(bays):
        holes = [[(p@grid.u,p@grid.v) for p in (r.at(a,5.3),r.at(b,5.3))]
                 for r,(a,b) in zip(rails[:2],[row[j] for row in doors[:2]])]
        shape = s.Polygon(np.vstack(holes))
        if j<2:
            holes.append(portal(flights[j],17,1.6))
        if j==3:
            holes.append(portal(transfer,27,1.6))
        passage(m,grid,shape,holes,N)
        lights(m,axis(shape.bounds[0],y,1,0),0,shape.bounds[2]-shape.bounds[0],N,.8)
        a,b = doors[1][j]
        rails[1].box(m,'tile',a,b,5.26,5.48,N-.04,N+.1)
        rails[1].box(m,'tile',a,b,5.26,5.48,N+3.18,N+3.35)


builders = dict(entrances=entrances,ticket=ticket,escalator=lower,links=links)
# The eastern ends are square to the stairs. The western approaches turn north.
M, U = -5.5,-11.9
sea = dict(PLATFORM,blue=0x24605C,tile=0xE3E1D4)
moor = [axis(-11.4,-39.3,-1,0),axis(-11.7,-58.3,-1,0)]
street.extend((e,2.4) for e in moor)
west = axis(-30,-55.5,1,0)
cuts['moorfields'] = [escalator_cut(west,11,1.8)]
gate_axis = axis(-34,-62,1,0)
upper = s.box(-34,-66,-11.4,-36).difference(
    s.union_all([s.box(-30,-58.05,-19,-52.95),s.box(-11.7,-61,-11,-55)]))
sub = s.box(-1.75,-32.5,1.75,-22.5)
south = s.box(-19,-59,5,-33.32).difference(s.box(-1.75,-44,1.75,-32))
shafts = [axis(0,-10,0,-1),axis(0,-44)]
eastbound = axis(-32,-17.54,0,-1)
hall = s.union_all([hall,s.box(-36,-17.54,-3,-9),s.box(-36,-10,-4,-4)]).simplify(.001)
rooms[0] = hall,H
rooms.extend([(upper,0),(sub,U),(south,M)])


class Shallow(Axis):
    def __init__(self,sign,y):
        super().__init__(at(-89.5,y),sign*grid.u)
        self.sign = sign
        self.joints = (63.5+sign*41.5,)

    def at(self,x,y):
        p = super().at(x-63.5,y)
        return p+grid.v*max(0,-48-p@grid.u)*.085

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        k = self.joints[0]
        if a+.0001<k<b-.0001:
            super().box(m,mat,a,k,c,d,lo,hi)
            a = k
        super().box(m,mat,a,b,c,d,lo,hi,drop)


rails.extend([Shallow(1,-26.84),Shallow(-1,-31.16),Shallow(1,-41.76),Shallow(-1,-46.08)])
levels.extend([M]*4)
platforms.extend(['through-1','through-2','bay-3','bay-4'])


def shallow(m,i):
    r = rails[i]
    bay = i>=4
    lo,hi = (-32,159) if not bay else ((-32,134) if r.sign>0 else (-7,159))
    def box(mat,a,b,c,d,z,h):
        r.box(m,mat,a,b,c,d,M+z,M+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    for x,a,b in [(-7,-32,-7),(134,134,159)]:
        if bay and (x==134)==(r.sign>0):
            box('iron',x-.07,x+.07,-2.16,1.55,-1.4,3.48)
            for y in (-.75,.75):
                box('steel',x-1.6,x+1.6,y-.17,y+.17,-1.1,.12)
            box('wood',x-.9,x+.9,-1.29,1.29,-.32,.08)
            continue
        lining(m,r,M,a,b,bore,'iron')
        tunnel_caps(m,r,M,bore,(a if x<0 else b,))
        face = s.box(-2.16,-1.35,5.3,3.48).difference(s.Polygon(bore))
        if i==3 and x==-7:
            face = face.difference(s.box(2.16,0,5.3,3.2))
        for tri in s.get_parts(s.constrained_delaunay_triangles(face)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('iron',[point(r.at(x,y),M+h) for y,h in (ring if x<0 else ring[::-1])])
    box('iron',lo,hi,-2.18,2.05,-1.58,-1.35)
    box('iron',-7,134,-2.16,1.55,3.32,3.48)
    box('tile',-7,134,1.55,5.3,3.2,3.48)
    box('steel',-7,134,1.55,5.3,-1.35,0)
    if i==2:
        for a,b in ((-7,119.4),(122.6,134)):
            box('tile',a,b,5.3,5.41,0,3.28)
        for x in np.arange(-5,115,7):
            box('iron',x,x+2.3,5.23,5.31,.52,2.59)
            box('steel',x+.07,x+2.23,5.21,5.23,.59,2.52)
    if i==5:
        box('tile',-7,134,5.3,5.42,0,3.28)
    for y in (-.75,.75):
        box('steel',lo,hi,y-.04,y+.04,-1.16,-.98)
    if not m.detail:
        return
    box('tile',-7,134,1.55,1.69,0,.012)
    box('yellow',-7,134,1.91,2.02,0,.014)
    for x in np.arange(-7,134,2.8):
        box('lamp',x,x+2.73,1.59,1.83,3.07,3.2)
        box('lamp',x,x+2.15,4.15,4.3,3.1,3.2)
        box('steel',x,x+.14,-2.16,1.55,3.09,3.32)
    for x in np.arange(lo,hi-.2,.76):
        box('wood',x,x+.2,-1.3,1.3,-1.35,-1.17)
    for y in (0,1.18):
        box('steel',lo,hi,y-.055,y+.055,-1.04,-.91)
    for y in np.arange(2.09,2.58,.09):
        box('iron',-7,134,y,y+.027,0,.012)
    for x in np.arange(-7,134,1.1):
        box('iron',x,x+.012,2.6,5.29,0,.005)
    if i in (3,5):
        for x in range(1,132,8):
            box('blue',x,x+.72,4.49,5.2,0,3.2)
            box('iron',x-.03,x+.75,4.46,5.23,0,.18)
            box('iron',x+1,x+4,4.45,5.15,.35,.46)
            box('iron',x+1,x+4,5.04,5.15,.46,.89)


def moorfields(m):
    passage(m,grid,upper,[portal(e,0,2.4) for e in moor]+[portal(west,0,2.55)],0,5.2)
    gate(m,gate_axis,0,2.8)
    for e in moor:
        e.box(m,"steel",-.25,.15,-2.41,2.41,-.14,0)
        for y in (-2.57,2.57):
            e.box(m,'iron',-.21,.24,y-.17,y+.17,0,4.71)
        e.box(m,'iron',-.26,.24,-2.74,2.74,3.18,4.75)
        e.box(m,'blue',-.29,-.26,-2.38,2.38,3.41,3.92)
        if m.detail:
            e.box(m,'lamp',-.3,-.21,-2.38,2.38,3.19,3.25)
    descent(m,west,11,0,M)
    for x in (-32,-26,-19,-14):
        lights(m,axis(x,-51),0,14,2)
    if m.detail:
        for y in np.arange(-65,-36,.38):
            grid.box(m,'steel',-34,-11.75,y,y+.04,5.08,5.2)
        for z in np.arange(.3,5,.42):
            grid.box(m,'stone',-33.95,-11.5,-36.18,-36,z,z+.33)


def subway(m):
    passage(m,grid,south,[portal(west,11,2.55),portal(shafts[1],0,1.75),
                          [(-19,-40.21),(-19,-33.32)],[(-19,-51.38),(-19,-47.63)]],M)
    passage(m,grid,sub,[portal(shafts[0],12.5,1.75),portal(shafts[1],11.5,1.75)],U)
    steps(m,shafts[0],12.5,1.75,H,U)
    steps(m,shafts[1],11.5,1.75,M,U)
    steps(m,eastbound,4,1.6,H,M)
    for x in (-16,-10,-4):
        lights(m,axis(x,-58),0,24,M)
    lights(m,axis(-35,-12,1,0),0,27,H)
    lights(m,axis(0,-32),0,9,U)


builders.update(moorfields=moorfields,subway=subway)

# Great Northern terminates above the Bank branch. Keep a short covered
# overrun behind each buffer and a full running tunnel towards Old Street.
G = -12.3
gn = axis(35.8,4)
transfer = axis(35.8,74)
gn_bays = (28,60,92,122)
gn_tiles = dict(PLATFORM,blue=0x182D62,wood=0xAF3437,tile=0xEBE6D9,steel=0x737573)
hall = s.union_all([hall,s.box(31,-5,40,4)]).simplify(.001)
rooms[0] = hall,H
gn_lobby = s.box(33.25,20,38.35,74)
rooms.append((gn_lobby,G))


class Terminus(Rail):
    def at(self,x,y):
        along = 83.5+self.sign*(x-63.5)
        if along<13:
            return super().at(self.t(13+(along-13)*.08),y)
        return super().at(x,y)


rails.extend([Terminus(-1,[27.95,27.95,27.95,27.95,26.2,24.8,21.5]),
              Terminus(1,[43.65,43.65,43.65,43.65,41.5,38.5,35.7])])
levels.extend([G,G])
platforms.extend(['great-northern-9','great-northern-10'])
gn_doors = [[(r.t(y)-2,r.t(y)+2) for y in gn_bays] for r in rails[-2:]]


def great_northern(m):
    gates(m,gn,H,.12)
    descent(m,gn,16,H,G)
    holes = [portal(gn,16,2.55),portal(transfer,0,1.6)]
    for i,r in enumerate(rails[-2:]):
        for y in gn_bays[:2]:
            x = 33.25 if i==0 else 38.35
            holes.append([(x,y-2),(x,y+2)])
    passage(m,grid,gn_lobby,holes,G)
    lights(m,axis(35.8,20),0,54,G,.88)
    for y in gn_bays[2:]:
        ports = [[(p@grid.u,p@grid.v) for p in (r.at(r.t(y)-2,5.3),r.at(r.t(y)+2,5.3))]
                 for r in rails[-2:]]
        passage(m,grid,s.Polygon(np.vstack(ports)),ports,G)
    steps(m,transfer,27,1.6,G,N)
    transfer.box(m,'steel',26.92,27.08,-1.6,1.6,N-.12,N)


def terminal(m,i):
    r = rails[i]
    side_platform(m,r,G,gn_doors[i-6])
    # Use dark sleepers and seats, reserving the red material for the wall tiles.
    m.tris['iron'].extend(m.tris['wood'])
    m.tris['wood'].clear()
    x = r.t(13)
    r.box(m,'iron',x-.15,x+.15,-1.95,1.95,G-1.34,G+2.3)
    r.box(m,'wood',x-.45,x+.45,-1.4,1.4,G-.49,G-.08)
    if not m.detail:
        return
    for a,b in zip([-7]+[v for _,v in sorted(gn_doors[i-6])],[u for u,_ in sorted(gn_doors[i-6])]+[134]):
        r.box(m,'blue',a,b,5.13,5.2,G+2.5,G+2.68)
        for k in np.arange(a+.3,b-1,3.8):
            r.box(m,'tile',k,k+1,5.09,5.14,G+.55,G+2.35)
            r.box(m,'blue',k+.11,k+.31,5.08,5.1,G+.73,G+2.21)
            r.box(m,'wood',k+.34,k+.61,5.08,5.1,G+1.24,G+1.59)
    for t in np.arange(-6,133,4.8):
        r.box(m,'lamp',t,t+.19,1.44,4.72,G+2.97,G+3.04)


builders['great-northern'] = great_northern

names = list(builders)+platforms


def tracks():
    rows = []
    for i,r in enumerate(rails):
        def xyz(t):
            return [*np.round(r.at(t,0)+ORIGIN,3),round(LEVEL+levels[i]-.98,2)]
        if i>=6:
            xs = [r.t(y) for y in (13,60,83.5,98,133,154,179)]
            rows.append(dict(station='Moorgate',line='Great Northern',platform=i+3,
                             direction='northbound',doors='right' if i==6 else 'left',
                             stop=xyz(63.5),points=[xyz(t) for t in xs]))
            continue
        if 2<=i<6:
            xs = sorted(set((-32,-7,*r.joints,63.5,134,159)))
            if i>=4:
                xs = xs[-2::-1] if i==4 else xs[1:]
            for service in (['Circle','Hammersmith & City','Metropolitan'] if i<4 else ['Metropolitan']):
                rows.append(dict(station='Moorgate',line=service,platform=i-1,
                                 direction=('eastbound' if i==2 else 'westbound'),
                                 doors='left' if i!=4 else 'right',
                                 stop=xyz(63.5),points=[xyz(t) for t in xs]))
            continue
        rows.append(dict(station='Moorgate',line='Northern',branch='Bank',platform=7+i,
                         direction='northbound' if i==0 else 'southbound',doors='right',
                         stop=xyz(63.5),points=[xyz(x) for x in sorted(set((-32,-7,*r.joints,63.5,134,159)),reverse=True)]))
    rows[1]['points'] = rails[1].points(ORIGIN,rows[1]['stop'][2])
    return rows


if __name__=='__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    for detail in (True,False):
        for name in names:
            colours = sea if name in platforms[2:6] else gn_tiles if name in platforms[6:] else PLATFORM
            m = Tube(colours if name in platforms else paint,detail,N)
            if name in platforms[2:6]:
                shallow(m,platforms.index(name))
            elif name in platforms[6:]:
                terminal(m,platforms.index(name))
            elif name in platforms:
                i = platforms.index(name)
                side_platform(m,rails[i],levels[i],doors[i])
                if detail:
                    rib = [(1.65-3.61*np.cos(t),1.05+3.48*np.sin(t))
                           for t in np.linspace(.78,2.48,18)]
                    for x in np.arange(-5.88,133,1.55):
                        lining(m,rails[i],levels[i],x,x+.043,rib,'steel')
            else:
                builders[name](m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
