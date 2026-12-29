"""Euston Underground. Local plan coordinates are metres east and north."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, PLATFORM, Tube, escalator_cut, escalators, gates, lift_front, passage, point, side_platform

ROOT = Path(__file__).parent
ORIGIN = (529500,182700)
LEVEL = 24.4
H, L, X = -7.6,-15.2,3.6-LEVEL
grid = Axis((0,0),(1,0))
paint = dict(tile=0xF3F0E8,steel=0xA3A5A3,iron=0x202129,blue=0x172C76,
             wood=0x876548,green=0xF1C640,stone=0xCAC6BB,lamp=0xFFFFF6)
upper = Axis((107.25,-45.63),(-12.97,-8.77))
suburban = Axis((33.2,21.51),(.56,-.83))
third = Axis((93.6,-42.2),(-1,0))
main = Axis((60,-35),(-1,0))
cc = Axis((29.83,3.585),(.52,.854))
at = cc.at
last = Axis(at(-18,0),cc.u)


def strip(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


def run(e,a,b,w):
    return strip([e.at(a,0),e.at(b,0)],w)


def lights(m,e,a,b,z,w=1):
    if m.detail:
        for x in np.arange(a,b-1.5,2.5):
            for y in (-w,w):
                e.box(m,'lamp',x,x+1.98,y-.11,y+.11,z+3.05,z+3.16)


class Jointed(Axis):
    """Split the deck and rails at the same sections as the vault."""
    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


class Curve(Jointed):
    """Keep each stop and ease the two ends towards the mapped approaches."""
    def __init__(self,stop,sign):
        super().__init__(stop,sign*cc.u)
        self.sign = sign
        self.centre = 67-sign*((self.o-cc.o)@cc.u)
        # Fit each OSM alignment in the common longitudinal frame.
        self.xs = np.array([-32,-19,-7,5,17,29,42,54,67,80,93,106,120,134,146,159])
        self.sample(self.xs)

    def sample(self,xs):
        self.xs = xs
        self.joints = tuple(xs[1:-1])
        self.ys = self.offset(xs)

    def offset(self,x):
        sign = self.sign
        t = sign*(x-self.centre)
        stop_t = sign*(67-self.centre)
        if sign<0:
            return .0022*(stop_t+16)**2-np.where(t<-16,.00145,.0022)*(t+16)**2
        else:
            return np.where(t<-7,.00265,.0039)*(t+7)**2-.00265*(stop_t+7)**2

    def at(self,x,y):
        return super().at(x-67,y+np.interp(x,self.xs,self.ys))



rails = [Curve((22.68,16.58),-1),Curve((36.98,-9.41),1)]
levels = [X,X]
links = (-1,13,40)
doors = [[(r.centre+r.sign*t-2,r.centre+r.sign*t+2) for t in links] for r in rails]
foyer = s.box(-8,-6,7,6.6).difference(s.box(0,-2.55,8,2.55))
hall = s.union_all([s.box(60,-67,90,-26),run(upper,15.65,26,2.55),
                    strip([suburban.at(10,0),suburban.at(23,0),(68,-31)],2)]).simplify(.001)
hall = hall.difference(s.box(78,-43.4,91,-41))
landing = s.union_all([strip([main.at(16.5,0),(38,-35),at(-24,0)],2.55),
                       run(last,-9,0,1.6),s.Point(at(-24,0)).buffer(3,quad_segs=3)]).simplify(.001)
crosses = [[ [r.at(x,5.3) for x in doors[i][j]] for i,r in enumerate(rails)] for j in range(3)]
island = s.union_all([strip([at(-8,0),at(13,0),at(40,7),at(44,8)],1.6),*[s.Polygon(np.vstack(p)) for p in crosses]])
cuts = {'piazza':[escalator_cut(upper,7.2,1.85)],
        'ticket':[[*third.opening(.22,1.15),*third.opening(6.99,1.15)[::-1]]],
        'suburban':[[*suburban.opening(0,2),*suburban.opening(10,2)[::-1]]]}


# Two pairs with cross-platform interchange. Each local rail faces opposite travel.
class BankRail(Jointed):
    # Start curving towards King’s Cross before the eastern end of the platform.
    def __init__(self,p):
        Axis.__init__(self,p-67*city.u,city.u)
        self.joints = (-7,*range(114,159,5))
        self.xs = np.arange(114,160,5)
        self.ys = self.offset(self.xs)

    def offset(self,x):
        return .0034*np.maximum(0,x-114)**2

    def at(self,x,y):
        return Axis.at(self,x,y+np.interp(x,self.xs,self.ys))


class VictoriaRail(Jointed):
    joints = (-7,134)


V = -7.5-LEVEL
city = Axis((150,20),(.886,.464))
ca = city.at
levels.extend([-6.12-LEVEL,V,V,-7.4-LEVEL])
stops = [(179.72,8.19),(160.13,23.27),(120.49,11.34),(140.91,49.89)]
offsets = [(p-city.o)@city.v for p in stops]
centres = [(offsets[i]+offsets[i+1])/2 for i in (0,2)]
bays = (-17,4,25)
for i,p in enumerate(stops):
    sign = 1 if i%2==0 else -1
    cls = VictoriaRail if i in (1,2) else Axis
    r = BankRail(p) if i==0 else cls(p-67*sign*city.u,sign*city.u)
    rails.append(r)
    shift = (p-city.o)@city.u
    doors.append([(65+sign*(x-shift),69+sign*(x-shift)) for x in bays])

east = Axis((82,-26),(0,1))
banks = [Axis(ca(-56,y),city.u) for y in centres]
junction = s.union_all([run(east,19,25,2.55),strip([east.at(23,0),ca(-65,8)],3),
                        strip([ca(-65,centres[0]-2),ca(-65,centres[1]+2)],3),
                        *[run(e,-10,0,2.55) for e in banks]]).simplify(.001)
decks = [run(e,31,89,2.55) for e in banks]
# Two parallel passages connect the intermediate landings above the older bores.
walkways = [[(24,-22.8),(66,-2),(82,-3)],
            [(31,-29),(72,-8.7),(76,-3),(82,-3)]]
ties = [[(x,-29+(x-31)*20.3/41),(x,-22.8+(x-24)*20.8/42)] for x in (42,62)]
transfer = s.union_all([landing,junction,*[strip(path,1.65) for path in walkways+ties]]).simplify(.001)
rooms = [(hall,H),(island,X),(transfer,L),*((deck,V) for deck in decks)]


def lower_hall(m):
    descent(m,east,19,H,L)
    lights(m,Axis(ca(-65,centres[0]),city.v),0,centres[1]-centres[0],L)
    if m.detail:
        for e in banks:
            for d in (-1.7,1.7):
                for x in (-8,-5,-2):
                    e.box(m,'lamp',x,x+.9,d-.44,d+.44,L+3.04,L+3.15)
            e.box(m,'blue',-.32,-.14,-2.3,2.3,L+2.63,L+3.12)


def interchange(m,j):
    e = banks[j]
    centre = centres[j]
    descent(m,e,31,L,V)
    holes = [e.opening(31,2.55)]
    for side in (-1,1):
        k = 2*j+int(side>0)
        length = abs(offsets[k]-centre)-5.3-2.55
        drop = V-levels[k+2]
        for x in bays:
            link = Axis(ca(x,centre+side*2.55),side*city.v)
            holes.append(link.opening(0,2))
            link.box(m,'steel',0,length,-2,2,V-.22,V,drop)
            link.box(m,'tile',0,length,-2,2,V+3.2,V+3.34,drop)
            for y in (-2,2):
                link.box(m,'tile',0,length,y-.09,y+.09,V-.2,V+3.28,drop)
                if m.detail:
                    link.box(m,'blue',0,length,y-.11,y+.11,V+1.95,V+2.26,drop)
                    link.box(m,'iron',0,length,y-.11,y+.11,V,V+.12,drop)
            if m.detail:
                link.box(m,'lamp',0,length,-.17,.17,V+3.1,V+3.17,drop)
                for d in (-1.83,1.83):
                    link.box(m,'steel',0,length,d-.04,d+.04,V+.93,V+1,drop)
    passage(m,grid,decks[j],holes,V)
    lights(m,e,32,88,V)
    if m.detail:
        for x in np.arange(32,88,1.1):
            e.box(m,'iron',x,x+.012,-2.55,2.55,V,V+.007)


def finish(m,i):
    r,z = rails[i],levels[i]
    if i in (3,4):
        for a,b in ((-7,134),):
            r.box(m,'blue',a,b,-1.92,-1.89,z-.13,z-.07)
        start = -7
        for a,b in sorted(doors[i])+[(134,134)]:
            r.box(m,'blue',start,a,5.15,5.21,z+2.23,z+2.56)
            start = b
    for x in np.arange(-6,133,1.2):
        r.box(m,'iron',x,x+.012,2.82,5.25,z,z+.006)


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


def piazza(m):
    passage(m,upper,foyer,[[(-6.3,6.6),(5.3,6.6)],[(0,-2.55),(0,2.55)]],0)
    descent(m,upper,15.65,0,H)
    upper.box(m,'steel',15.57,15.73,-2.55,2.55,H-.12,H)
    gate(m,Axis(upper.at(-3.55,-5.9),upper.v),0,2.4)
    upper.box(m,'iron',-8,7,6.25,6.98,4.08,4.23)
    upper.box(m,'steel',-6.35,5.35,6.55,7,-.16,0)
    for x in (-7.16,-.5,6.16):
        upper.box(m,'iron',x-.8,x+.8,6.44,6.94,0,4.02)
    upper.box(m,'iron',-8,7,6.48,6.92,3.19,4.12)
    if m.detail:
        for x in (-7.16,-.5,6.16):
            for z in np.arange(.3,3.25,.44):
                upper.box(m,'steel',x-.79,x+.79,6.94,6.95,z,z+.012)
        for x in (-6.2,.41):
            upper.box(m,'blue',x,x+4.83,6.91,6.98,3.32,3.93)
            upper.box(m,'lamp',x,x+4.83,6.86,6.97,3.13,3.19)
        for y in (-2.55,2.55):
            upper.box(m,'steel',0,7,y-.17,y+.17,0,1.07)


def steps(m,e,length,w,top,bottom):
    e.stairs(m,0,length,w,top,bottom,int(np.ceil((top-bottom)/.17)))
    e.box(m,'iron',-.05,.05,-w,w,top-.24,top)
    e.box(m,'tile',0,length,-w,w,top+3.2,top+3.35,top-bottom)
    for y in (-w,w):
        e.box(m,'tile',0,length,y-.1,y+.1,top-.25,top+3.23,top-bottom)
    if m.detail:
        e.box(m,'lamp',0,length,-.15,.15,top+3.11,top+3.16,top-bottom)


def railway(m):
    steps(m,suburban,10,2,-3,H)
    suburban.box(m,'tile',-.14,0,-2,2,-3,.2)
    # A housing over the stair, too high to step on, so that nobody falls into
    # the cut from the floor of the railway station.
    for y in (-2.17,2.17):
        suburban.box(m,'tile',-.14,10,y-.07,y+.07,-4.6,1.1)
    for x in (-.09,9.85):
        suburban.box(m,'tile',x-.05,x+.05,-2.1,2.1,.19 if x<0 else -4.2,1.1)
    suburban.box(m,'steel',-.2,10.06,-2.3,2.3,1.1,1.26)
    gate(m,suburban,-3,1.86)


def concourse_stair(m):
    # n3371499084. Turn west inside the gate and drop in two flights.
    gate(m,Axis((94.94,-40.24),(0,-1)),.1,1.2)
    passage(m,grid,s.box(93.6,-43.4,96.28,-40.13),[third.opening(0,1.2)],.1)
    steps(m,third,7,1.2,.1,-3.75)
    passage(m,grid,run(third,7,8.6,1.2),[third.opening(x,1.2) for x in (7,8.6)],-3.75)
    steps(m,Axis(third.at(8.6,0),third.u),7,1.2,-3.75,H)


def ticket(m):
    concourse_stair(m)
    passage(m,grid,hall,[third.opening(15.6,1.2),upper.opening(15.65,2.55),suburban.opening(10,2),main.opening(0,2.55),east.opening(0,2.55)],H,4.3)
    gates(m,main,H,.12)
    gates(m,east,H,.12)
    for y in (-61,-53,-45,-36,-30):
        lights(m,Axis((61,y),(1,0)),0,28,H+1.08,1.55)
    for x in (68,78,86):
        for y in (-60,-45):
            grid.box(m,'stone',x-.5,x+.5,y-.5,y+.5,H,H+4.3)
            grid.box(m,'iron',x-.55,x+.55,y-.55,y+.55,H,H+.36)
    lift_front(m,Axis((75.15,-66.89),(-1,0)),H)
    if m.detail:
        for x in np.arange(63,71,1.5):
            grid.box(m,'blue',x,x+1.3,-66.9,-66.28,H,H+2.13)
            grid.box(m,'iron',x+.17,x+1.13,-66.3,-66.24,H+.96,H+1.74)
            grid.box(m,'lamp',x+.28,x+1.02,-66.25,-66.22,H+1.16,H+1.59)


def intermediate(m):
    portals = [main.opening(16.5,2.55),last.opening(0,1.6),east.opening(19,2.55)]
    passage(m,grid,transfer,portals+[e.opening(0,2.55) for e in banks],L)
    for path in walkways+ties:
        for a,b in zip(path,path[1:]):
            delta = np.subtract(b,a)
            lights(m,Axis(a,delta),0,np.linalg.norm(delta),L,.63)
        if m.detail and path in walkways:
            e = Axis(path[0],np.subtract(path[1],path[0]))
            for x in (5,30):
                e.box(m,'blue',x,x+.12,-1.3,1.3,L+2.54,L+3.06)
                e.box(m,'tile',x-.01,x+.13,-1.23,1.23,L+2.61,L+2.98)
    descent(m,main,16.5,H,L)
    steps(m,last,10,1.6,L,X)
    lights(m,last,-8,0,L)
    lights(m,Axis((38,-35),at(-24,0)-(38,-35)),0,26,L)


def platform_links(m):
    passage(m,grid,island,[last.opening(10,1.6)]+[p for pair in crosses for p in pair],X)
    lights(m,last,11,31,X,.65)
    lights(m,Axis(at(13,0),at(40,7)-at(13,0)),0,31,X,.65)


builders = {'piazza':piazza,'suburban':railway,'ticket':ticket,'intermediate':intermediate,
            'charing-links':platform_links}
platforms = ['charing-north','charing-south']
builders.update(junction=lower_hall,north=lambda m: interchange(m,0),south=lambda m: interchange(m,1))
platforms.extend(['bank-north','victoria-north','victoria-south','bank-south'])
names = list(builders)+platforms


def grade(i,x):
    # Start the grade on the 25 m running stubs, clear of the boarding edge.
    rise = {2:.85,3:-.85,4:-.85}.get(i,0)
    return rise*np.maximum(0,np.maximum(-7-x,x-134))/25


def tracks():
    rows = []
    for i,r in enumerate(rails):
        def xyz(x):
            p = r.at(x,0)
            if i<3:
                p += r.v*(r.offset(x)-np.interp(x,r.xs,r.ys))
            return [*np.round(p+ORIGIN,3),round(LEVEL+levels[i]-.98+grade(i,x),3)]
        # Sample the fitted centrelines finely enough for the page to round the joins.
        xs = [159,134,67,-7,-32]
        if i<2:
            xs = np.linspace(159,-32,97)
        elif i==2:
            xs = [*np.linspace(159,114,24),67,-7,-32]
        if i>=2:
            row = dict(station='Euston',line='Victoria' if i in (3,4) else 'Northern',platform=i+1,
                       direction='northbound' if i<4 else 'southbound',doors='right',
                       stop=xyz(67),points=[xyz(x) for x in xs])
            if i in (2,5):
                row['branch'] = 'Bank'
            rows.append(row)
            continue
        rows.append(dict(station='Euston',line='Northern',branch='Charing Cross',platform=i+1,
                         direction='northbound' if i==0 else 'southbound',doors='right',
                         stop=xyz(67),points=[xyz(x) for x in xs]))
    return rows


if __name__=='__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    for detail in (True,False):
        for name in names:
            m = Tube(PLATFORM if name in platforms else paint,detail,X)
            if name in platforms:
                i = platforms.index(name)
                r = rails[i]
                if detail and i<2:
                    coarse = r.xs
                    # Keep the portal chord through each cross passage in both exports.
                    fine = [x for a,b in zip(coarse,coarse[1:]) for x in np.linspace(a,b,4)[:-1]
                            if x==a or not any(u<b and v>a for u,v in doors[i])]
                    r.sample(np.array([*fine,159]))
                side_platform(m,r,levels[i],doors[i])
                if i in (2,3,4):
                    r = rails[i]
                    for pieces in m.tris.values():
                        for tri in pieces:
                            tri[:,:,1] += grade(i,(tri[:,:,[0,2]]*[1,-1]-r.o)@r.u)
                if i>=2 and detail:
                    finish(m,i)
                if i<2 and detail:
                    for x in (7,28,94,113):
                        for j in range(5):
                            for k in range(4):
                                mat = ('blue','yellow','wood')[(j+k)%3]
                                rails[i].box(m,mat,x+j*.13,x+j*.13+.12,5.13,5.15,
                                             levels[i]+1.36+k*.21,levels[i]+1.56+k*.21)
                if detail and i<2:
                    r.sample(coarse)
            else:
                builders[name](m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
