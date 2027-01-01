"""Old Street. Plan coordinates are metres east and north of the shared grid point."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, SmoothRail, PLATFORM, Tube, escalators, gates, lift_front, passage, point, side_platform, spiral_shaft, lining

ROOT = Path(__file__).parent
ORIGIN = (532700,182500)
LEVEL = 17.3
H, T, I, N, G = -3.74,-5.1,-19.8,-25.3,-13.6
grid = Axis((0,0),(1,0))
at = grid.at
paint = dict(tile=0xF3EFE2,steel=0xA5A7A8,iron=0x23252B,blue=0x10286D,
             wood=0x84654D,green=0x962E26,stone=0xC8B59F,lamp=0xFFFFF6)


def axis(x,y,u=0,v=1):
    return Axis(at(x,y),at(u,v))


def strip(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


def run(e,a,b,w):
    return strip([e.at(a,0),e.at(b,0)],w)


def lights(m,e,a,b,z,w=1):
    if m.detail:
        for x in np.arange(a,b-1.5,2.5):
            for y in (-w,w):
                e.box(m,'lamp',x,x+1.98,y-.11,y+.11,z+3.05,z+3.16)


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


# Use common transverse sections so the side passages meet the curved walls.
class Rail(Axis):
    def __init__(self,sign,xs):
        super().__init__(at(0,0),sign*grid.v)
        self.sign,self.xs = sign,xs
        self.joints = tuple(sorted(self.t(y) for y in (-125,-90,-55,-30,-16,15)))

    def t(self,y):
        return 63.5+self.sign*(y+55)

    def at(self,x,y):
        along = -55+self.sign*(x-63.5)
        return at(np.interp(along,(-150.5,-125,-90,-55,-30,-16,15,40.5),self.xs)-self.sign*y,along)

    def box(self,m,mat,a,b,c,d,lo,hi,drop=0):
        for x in self.joints:
            if a+.0001<x<b-.0001:
                super().box(m,mat,a,x,c,d,lo,hi)
                a = x
        super().box(m,mat,a,b,c,d,lo,hi,drop)


rails = [Rail(-1,[66,63.3,60.8,58.6,57.6,56,49.1,40.5]),
         Rail(1,[81,78.3,75.8,73.6,72.6,71,64.1,55.5]),
         Rail(-1,[65,62.9,60.1,56.9,55,54.5,51.2,48]),
         Rail(1,[80.3,78.2,75.4,72.2,70.3,69.8,66.5,63.3])]
for i in (0,1):
    rails[i] = SmoothRail(rails[i],[-132.5,-120.5,-104.5,-65.5,-55,-36.5,-29.5,-22.5,-15.5,-9.5,-2.5,4.5,11.5,18.5,26.5])
levels = [N,N,G,G]
platforms = ['northern-1','northern-2','great-northern-3','great-northern-4']
bays = [(-107,-70,-40,-7),(-103,-66,-11)]
doors = [[(r.t(y)-2,r.t(y)+2) for y in bays[i//2]] for i,r in enumerate(rails)]
esc = axis(81,-15,0,-1)
stairs = [axis(67,-57,0,-1),axis(65,-53),axis(62,-13,0,-1)]
landing = s.union_all([s.box(63.4,-57,83.55,-53),s.box(78.45,-54,83.55,-43),
                       s.box(60.4,-34,63.6,-26),strip([(62,-32),(73,-37),(73,-55)],1.75)]).simplify(.0001)


def intermediate(m):
    descent(m,esc,28,T,I)
    if m.detail:
        link = axis(98,-13,0,-1)
        def profile(radius):
            return [(-radius*np.cos(t),1.53+1.6*np.sin(t))
                    for t in np.linspace(-.85,np.pi+.85,35)]
        lining(m,link,I,0,34,profile(1.29),'tile')
        for x in np.arange(.35,32,2.55):
            for side in (profile(1.26)[:15],profile(1.26)[-15:]):
                lining(m,link,I,x,x+1.52,side,'iron')
            for side in (profile(1.245)[1:14],profile(1.245)[-14:-1]):
                lining(m,link,I,x+.07,x+1.45,side,'stone')
            link.box(m,'lamp',x,x+2.24,-.09,.09,I+3,I+3.12)
    holes = [esc.opening(28,2.55),stairs[0].opening(0,1.6),stairs[1].opening(0,1.6),
             stairs[2].opening(13,1.6)]
    passage(m,grid,landing,holes+[[shaft.at(-2.95,3.4),shaft.at(-.95,3.4)]],I)
    for e in stairs[:2]:
        steps(m,e,11,1.6,I,N)
    steps(m,stairs[2],13,1.6,G,I)
    for e,a,b in ((esc,28,40),(axis(64,-55,1,0),0,19),(axis(73,-54),0,16)):
        lights(m,e,a,b,I,.82)


def passages(m):
    for j,ys in enumerate(bays):
        for y in ys:
            holes = [[r.at(r.t(y)+k,5.3) for k in (-2,2)] for r in rails[j*2:j*2+2]]
            shape = s.Polygon(np.vstack(holes))
            h = levels[j*2]
            if y in (-70,-40,-11):
                index = (-70,-40,-11).index(y)
                e = stairs[index]
                x = 11 if index<2 else 0
                holes.append(e.opening(x,1.6))
                e.box(m,'steel',x-.08,x+.08,-1.6,1.6,h-.12,h)
            passage(m,grid,shape,holes,h)
            lights(m,axis(shape.bounds[0],y,1,0),0,shape.bounds[2]-shape.bounds[0],h,.75)


main = Axis((51.59,-5.24),(7.84,2.33))
cowper = Axis((113.41,-51.29),(-9.02,-.47))
city = Axis((39.66,19.91),(-6.33,-9.53))
heads = [(main,np.hypot(7.84,2.33),3.5),(cowper,np.hypot(9.02,.47),2.22),
         (city,np.hypot(6.33,9.53),1.8)]
cuts = {'street':[[*e.opening(0,w),*e.opening(length,w)[::-1]] for e,length,w in heads]}
gate = axis(68.66,-9.47,1,0)
S = T-1.36
shaft = axis(92,-17,1,0)
head = axis(93.95,-10,0,-1)
arcade = s.union_all([*[run(e,length,length+4,w) for e,length,w in heads],run(main,heads[0][1],heads[0][1]+6,3.5),
    strip([city.at(heads[2][1]+3,0),(38,4),(47,3.8),(61,1.8),(65,-3)],2.4),
    s.box(63,-14,68.66,1),strip([(65.5,-12),(74.45,-42.67),(96,-51),(102,-51.6)],2.54)]).simplify(.0001)
ticket = s.union_all([s.box(71.25,-10,96,-2),s.box(77,-15,85,-9),
                      s.box(71.25,-12.5,76,-8)]).simplify(.0001)
landing = s.union_all([landing,run(axis(90.05,-13.6),0,4,1),
                       strip([(90.05,-11),(98,-11),(98,-49),(81,-49)],1.42)]).simplify(.0001)
rooms = [(landing,I),(arcade,H),(ticket,T)]


def spiral(m):
    spiral_shaft(m,shaft,I-S)
    shaft.box(m,'tile',-3.5,3.5,-3.5,3.5,3.2,3.4)
    if m.detail:
        for i in range(70):
            angle = -(i+1)*np.pi/10
            u = np.cos(angle)*shaft.u+np.sin(angle)*shaft.v
            Axis(shaft.o,u).box(m,'green',1,2.86,-.027,.027,(I-S)*(i+1)/70+.01,(I-S)*(i+1)/70+.018)
        # Segmented metal lining with horizontal flanges and bolt heads.
        for i in range(20):
            a,b = np.arange(i,i+2)*np.pi/10
            def rim(t):
                return shaft.at(3.12*np.cos(t),3.12*np.sin(t))
            edge = Axis(rim(a),rim(b)-rim(a))
            lo = I-S+3.22 if 5<=i<10 else I-S
            hi = -.22 if 0<=i<5 else 3.2
            edge.box(m,'steel',0,.98,-.035,0,lo,hi)
            edge.box(m,'iron',0,.026,0,.033,lo,hi)
            for z in np.arange(I-S+.35,3.8,.85):
                if lo<z<hi-.1:
                    edge.box(m,'iron',0,.98,0,.052,z,z+.045)
                    for x in (.11,.44,.77):
                        edge.box(m,'steel',x,x+.06,.05,.08,z-.015,z+.06)
    for group in m.tris.values():
        for t in group:
            t[:,:,1] += S


def hall(m):
    passage(m,grid,arcade,[e.opening(length,w) for e,length,w in heads]+[gate.opening(0,1.9)],H)
    steps(m,gate,2.59,1.9,H,T)
    passage(m,grid,ticket,[gate.opening(2.59,1.9),esc.opening(0,2.55),head.opening(0,1)],T)
    steps(m,head,3.6,1,T,S)
    gates(m,esc,T,.12)
    lift_front(m,axis(64,-13.88,1,0),H)
    lift_front(m,axis(87.5,-9.9,1,0),T)
    for e,d,h in [(axis(72,-6,1,0),23,T),(axis(36,4,1,-.07),24,H),
                  (axis(66,-13,9,-31),31,H),(axis(75,-43,21,-8),22,H)]:
        lights(m,e,0,d,h,.78)
    if m.detail:
        gate.box(m,'blue',-.18,.06,-1.95,1.95,H+2.69,H+3.17)
        for y in (-1.92,1.92):
            gate.box(m,'iron',-.18,.04,y-.07,y+.07,H,H+3.17)
        shops = axis(66,-13,9,-31)
        for side in (-1,1):
            for x in np.arange(2,27,4.4):
                y = side*2.34
                shops.box(m,'iron',x,x+4,y-.06,y+.06,H,H+2.86)
                shops.box(m,'steel',x+.1,x+3.9,y-.08,y+.08,H+.19,H+2.32)
                shops.box(m,'blue',x+.05,x+3.95,y-.1,y+.1,H+2.4,H+2.81)
                for j in (1,2,3):
                    shops.box(m,'iron',x+j,x+j+.05,y-.11,y+.11,H+.17,H+2.33)
        for x in np.arange(75,91,1.55):
            grid.box(m,'blue',x,x+1.4,-2.52,-2.04,T,T+2.24)
            grid.box(m,'iron',x+.15,x+1.25,-2.57,-2.48,T+.84,T+1.8)
            grid.box(m,'lamp',x+.24,x+1.14,-2.59,-2.56,T+1.09,T+1.63)


def canopy(m):
    # Bias the roof away from the retained station service building.
    e = Axis(main.at(0,2.4),main.u)
    # One planted slope, low over the front and high over the foot of the stairs. The front is 12.3 m wide.
    front,back,low,high = -4,9.75,3.42,7.7
    def roof(x):
        f = (x-front)/(back-front)
        return 6.15+f*(5.43-6.15),low+f*(high-low)
    def slab(mat,a,b,edge,lift,d):
        m.hexa(mat,[point(e.at(x,side*(roof(x)[0]-edge)),roof(x)[1]+lift+k) for k in (0,d)
                    for x,side in ((a,-1),(b,-1),(b,1),(a,1))])
    slab('steel',front,back,0,0,.25)
    slab('moss',front+.35,back-.35,.6,.25,.13)
    if m.detail:
        for j in range(1,45):
            x = front+.35+(back-front-.8)*j/45
            w,z = roof(x)
            e.box(m,'wood' if j%3 else 'moss',x,x+.075,.68-w,w-.68,z+.32,z+.43)
    e.box(m,'steel',-4.12,-3.7,-6.16,6.16,2.78,3.67)
    e.box(m,'blue',-4.15,-4.12,-6.06,6.06,2.89,3.6)
    e.box(m,'lamp',-4.1,-3.65,-4.3,4.3,2.73,2.78)
    for side in (-1,1):
        y = side*5.21
        e.box(m,'stone',-4.1,-2.21,y-.94,y+.94,0,2.84)
        e.box(m,'steel',-4.12,-4.1,y-.81,y+.81,.1,2.78)
        if m.detail:
            e.box(m,'iron',-4.15,-4.11,y-.35,y+.35,.75,1.7)
            e.box(m,'tile',-4.16,-4.15,y-.29,y+.29,.8,1.65)
        # The glass is left out, like in the other entrances. Its bars and its low plinth stay.
        def edge(x):
            return side*(roof(x)[0]-.1)
        for x in np.linspace(-1.1,back-.1,10 if m.detail else 5):
            e.box(m,'steel',x-.05,x+.05,edge(x)-.05,edge(x)+.05,0,roof(x)[1])
        m.beam('stone',point(e.at(-2.21,edge(-2.21)),.2),point(e.at(back,edge(back)),.2),.4,.16,(0,1,0))
        for x,y,h in [(-3.6,4.9,3.35),(9.2,4.8,7.4)]:
            m.beam('steel',point(main.at(1,0),2.33),point(e.at(x,side*y),h),.38,.54,(0,1,0))
    # The tall end stands over the wall behind the stairs.
    for y in np.linspace(-5.3,5.3,10 if m.detail else 5):
        e.box(m,'steel',back-.1,back,y-.05,y+.05,0,high)
    e.box(m,'stone',back-.16,back,-5.4,5.4,0,.45)
    main.box(m,'steel',.72,1.28,-.26,.26,-.65,2.63)
    main.box(m,'steel',.84,1.16,-.16,.16,2.55,roof(1)[1]+.05)


def entrances(m):
    canopy(m)
    for e,length,w in heads:
        e.stairs(m,0,length,w,0,H,22)
        e.box(m,'steel',length-.1,length+.1,-w,w,H-.12,H)
        for y in (-w,w):
            e.box(m,'stone',0,length,y-.14,y+.14,H-.22,1)
            e.box(m,'iron',0,length,y-.16,y+.16,.98,1.05)
            e.box(m,'steel',0,length,y-.18,y+.18,.81,.9,-H)
        if e is main:
            e.box(m,'steel',0,length,-.06,.06,.85,.94,-H)
            for x in np.arange(.23,length,.85):
                h = H*x/length
                e.box(m,'steel',x,x+.06,-.035,.035,h-.18,h+.9)
        if e is cowper:
            e.box(m,'steel',-.52,length+.2,-2.65,2.65,3.15,3.52)
            e.box(m,'blue',-.55,-.52,-2.5,2.5,2.81,3.45)
            e.box(m,'lamp',0,length,-.17,.17,3.09,3.15)
            for y in (-2.45,2.45):
                for x in np.linspace(0,length,6):
                    e.box(m,'steel',x-.08,x+.08,y-.1,y+.1,0,3.16)
        e.box(m,'stone',length,length+.17,-w-.14,w+.14,H+3.2,1.02)
        e.box(m,'iron',length,length+.17,-w-.14,w+.14,1.02,1.08)


def finish(m,r,i):
    h = levels[i]
    if i<2:
        for x in np.arange(-5,132,4):
            r.box(m,'lamp',x,x+.35,1.5,3.54,h+3.52,h+3.6)
        for t in np.linspace(1.13,2.41,34):
            y,z = 1.65-3.65*np.cos(t),1.05+3.52*np.sin(t)
            r.box(m,'steel',-7,134,y-.023,y+.023,h+z-.068,h+z-.004)
        return
    m.tris['iron'].extend(m.tris['wood'])
    m.tris['wood'].clear()
    for a,b in zip([-7]+[v for _,v in sorted(doors[i])],[u for u,_ in sorted(doors[i])]+[134]):
        r.box(m,'blue',a,b,5.11,5.19,h+2.5,h+2.68)
        for k in np.arange(a+.3,b-1,3.7):
            r.box(m,'tile',k,k+1,5.09,5.14,h+.55,h+2.35)
            r.box(m,'blue',k+.11,k+.31,5.08,5.1,h+.73,h+2.21)
            r.box(m,'wood',k+.34,k+.61,5.08,5.1,h+1.24,h+1.59)
    for t in np.arange(-6,133,4.8):
        r.box(m,'lamp',t,t+.19,1.44,4.72,h+2.97,h+3.04)


builders = dict(street=entrances,hall=hall,spiral=spiral,escalators=intermediate,links=passages)
names = list(builders)+platforms


def tracks():
    rows = []
    for i,r in enumerate(rails):
        def xyz(t):
            return [*np.round(r.at(t,0)+ORIGIN,3),round(LEVEL+levels[i]-.98,2)]
        row = dict(station='Old Street',line='Northern' if i<2 else 'Great Northern',platform=i+1,
                   direction='northbound' if i%2==0 else 'southbound',doors='right',
                   stop=xyz(63.5),points=[xyz(x) for x in sorted(set((-32,-7,*r.joints,63.5,134,159)),reverse=True)])
        if i<2:
            row['branch'] = 'Bank'
            row['points'] = r.points(ORIGIN,row['stop'][2])
        rows.append(row)
    return rows


if __name__=='__main__':
    (ROOT/'tracks.json').write_text(json.dumps(tracks(),indent=2)+'\n')
    for detail in (True,False):
        for name in names:
            colours = paint
            if name=='street':
                colours = dict(tile=0xE4E4DE,steel=0x999D9C,stone=0xB9B9B4,blue=0x141F63,
                               iron=0x26272D,lamp=0xFFFFF8,moss=0x455333,wood=0x697540)
            if name=='spiral':
                colours = dict(paint,green=0xF4BB18,wood=0xF4BB18)
            if name in platforms:
                colours = dict(PLATFORM,steel=0x777976,blue=0x232942,tile=0xE7E7DE)
                if name in platforms[2:]:
                    colours.update(wood=0xB62B1F,blue=0x1A2860)
            m = Tube(colours,detail,N)
            if name in platforms:
                i = platforms.index(name)
                side_platform(m,rails[i],levels[i],doors[i])
                if detail:
                    finish(m,rails[i],i)
            else:
                builders[name](m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
