"""King's Cross St Pancras. Local coordinates are east and north of the forecourt."""
import json
from functools import partial
from pathlib import Path

import numpy as np
import shapely as s

from tube import tunnel_caps, Axis, Tube, point, lining, panel, side_platform, PLATFORM
from tube_large import at_level, hall, flight, returns

ROOT = Path(__file__).parent
ORIGIN = (530250,182950)
LEVEL = 17
H = -4.6
grid = Axis((0,0),(1,0))
at = grid.at
court = Axis((-4.9,-4),(-.82,-.572))
square = Axis((-11.7,47.1),(-1,0))
hotel = Axis((-50.1,-39.1),(-.88,-.475))
arches = Axis(hotel.at(49.45,21.72),-hotel.v)
rail = Axis((-34.4,154.7),(0,-1))
west = Axis((-67,135.3),(1,0))
bridge = Axis((-80.2,164),(.8,-.6))
entries = [(court,10.5,3.6),(square,21.1,3.3),(hotel,14,2.6),(arches,11,2.55)]
gates = [(rail,10.7),(west,6),(bridge,17)]
paint = dict(tile=0xDBDDD4,stone=0xB6B5AE,iron=0x242731,green=0x454968,
             steel=0x959B9D,blue=0x252C62,wood=0x594944,lamp=0xFFFFFA)
front = dict(tile=0xD6D6CE,wood=0xB09F87,iron=0x24282C,glass=0x879FA8,
             steel=0x7F878B,blue=0x18265C,brick=0xA95742,lamp=0xFFFFF8)


def rect(axis,a,b,c,d):
    return s.Polygon([axis.at(x,y) for x,y in [(a,c),(b,c),(b,d),(a,d)]])


def passage(points,w):
    return s.LineString(points).buffer(w,cap_style='flat',join_style='mitre')


heights = {court:0,square:0,hotel:.26,arches:.62}


def entry(m,axis,length,w,H):
    def box(mat,*args):
        axis.box(m,mat,*args)
    box('steel',-.25,.3,-w,w,-.32,0)
    axis.stairs(m,.3,length,w,0,H,round(-H/.17))
    box('iron',.3,length,-w,w,-.5,-.28,-H)
    for d in [-1,1]:
        y = d*w
        box('tile',0,length,y-.09,y+.09,-.5,3.2,-H)
        box('steel',-.16,.2,y-.14,y+.14,0,3.2)
        if m.detail:
            box('blue',0,length,d*(w-.21),d*(w-.14),.9,.98,-H)
    box('tile',0,length,-w,w,3.2,3.36,-H)
    box('blue',-.21,.11,-w,w,2.83,3.23)
    if w>3:
        box('steel',.3,length,-.09,.09,-.23,.87,-H)
        box('iron',.3,length,-.1,.1,.87,.95,-H)
    if m.detail:
        for y in [-w*.54,w*.54]:
            box('lamp',.12,length,y-.1,y+.1,3.08,3.17,-H*(length-.12)/length)
        for x in np.arange(.6,length-.3,.9):
            z = H*x/length
            box('steel',x,x+.025,-w,w,z+3.16,z+3.21)
    # Behind the street wall the stair ceiling drops through pavement level.
    if axis is court or axis is square:
        depth = 13.7 if axis is court else 16
        if axis is square:
            box('steel',-.28,.14,-5.6,5.6,3.25,5.1)
            for d in [-1,1]:
                box('steel',-.28,.14,d*3.3,d*5.6,0,3.3)
                for y in [1.95,3.5,5.05]:
                    box('steel',-2.12,-1.9,d*y-.11,d*y+.11,0,.84)
            if m.detail:
                for y in np.arange(-5.5,5.6,1.1):
                    box('iron',-.31,-.28,y,y+.02,3.3,5.1)
                for d in [-1,1]:
                    box('glass',.15,depth,d*3.58,d*3.64,3.5,5.08)
                box('steel',0,depth,-3.64,3.64,5,5.1)
        elif m.detail:
            for x in [-1.4,-.2,1.1,2.4]:
                box('iron',x,x+.13,-3.82,3.82,3.24,3.41)
                box('lamp',x+.12,x+.18,-2.86,2.86,3.26,3.31)
        box('iron',0,depth,-w-.3,w+.3,3.4,3.65)
        for d in [-1,1]:
            box('glass',0,depth,d*(w+.1),d*(w+.22),-.15,3.4)
        box('glass',depth-.14,depth,-w-.1,w+.1,-.2,3.4)
        if m.detail:
            for x in np.arange(0,depth,1.6):
                for d in [-1,1]:
                    box('iron',x,x+.09,d*(w+.08),d*(w+.24),0,3.4)
            for y in np.arange(-w,w,.95):
                box('steel',-1.55,.3,y,y+.07,3.36,3.54)
            box('glass',-1.55,0,-w-.18,w+.18,3.54,3.62)
            for y in [-w+.42,-w+.65,w-.65,w-.42]:
                box('steel',-.18,.12,y-.035,y+.035,0,2.83)
    elif m.detail:
        # Only the thin stone surround belongs here. The hotel supplies the wall.
        for i in range(24):
            a,b = np.pi*np.array([i,i+1])/24
            ring = [(r*np.cos(t),2.82+.43*r*np.sin(t))
                    for r,t in [(w,a),(w+.45,a),(w+.45,b),(w,b)]]
            m.hexa('wood' if i%2==0 else 'brick',
                   [point(axis.at(x,y),z) for x in [-.13,.02] for y,z in ring])
            a,b = [point(axis.at(-.1,y),z) for y,z in (ring[0],ring[-1])]
            m.add('blue',[[point(axis.at(-.1,0),2.82),b,a]])
        for d in [-1,1]:
            box('brick',-.13,.02,d*w,d*(w+.45),-.4,2.83)
            box('wood',-.17,.04,d*(w-.05),d*(w+.52),2.6,2.82)

def ramp(m):
    # Euston Road retaining wall 108334212, falling towards the west.
    for d,end in [(-1,-44.9),(1,57.1)]:
        a = arches.at(0,d*2.66)
        b = arches.at(-.089*end,end)
        length = np.linalg.norm(b-a)
        q = Axis(a,b-a)
        drop = .037*end
        m.hexa('brick',[point(q.at(x,y) if x else a+arches.u*abs(y),
                             4.52-drop*x/length if top else -.55)
                        for top in (False,True) for x,y in
                        [(0,0),(length,0),(length,-d*7),(0,-d*7)]])
        q.box(m,'wood',0,length,.12*d,-d*7,4.52,4.68,drop)
        if m.detail:
            q.box(m,'brick',0,length,0,-d*.48,4.68,5.21,drop)
            q.box(m,'wood',0,length,.1*d,-d*.57,5.21,5.36,drop)
            q.box(m,'wood',0,length,.08*d,-d*.46,4.16,4.26,drop)
            for x in np.arange(.18,length-.6,5.4):
                h = 5.36-drop*x/length
                q.box(m,'brick',x,x+.5,.14*d,-d*.52,-.3,h)
                q.box(m,'wood',x-.07,x+.57,.21*d,-d*.6,h-.09,h+.07)
    arches.box(m,'brick',0,7,-2.67,2.67,3.36,5.21)
    for d in (-1,1):
        arches.box(m,'brick',-.27,.06,d*2.55,d*3.24,-.48,2.81)
        arches.box(m,'wood',-.36,.08,d*2.53,d*3.33,2.52,2.83)
        arches.box(m,'wood',-.36,.08,d*2.53,d*3.33,.34,.68)
    for z in (4.16,4.52,5.21):
        arches.box(m,'wood',-.1,.56,-2.56,2.56,z,z+.12)


def street(m):
    at_level(m,heights[arches],ramp)
    for axis,length,w in entries:
        z = heights[axis]
        at_level(m,z,entry,axis,length,w,H-z)


# The western arm leads into St Pancras and the long curved pedestrian tunnel.
pancras = Axis((-151.4,180.4),(17.2,-8.7))
international = Axis((-172.3,205),(6.7,-11.8))
north = Axis((-96.274,299.093),(-.6,-14.3))
links = [(pancras,16),(international,10.5)]
curve = [(-118.2,167.6),(-111.8,183.9),(-106.5,199.2),(-102.3,213.8),
         (-99.5,228.1),(-97.5,242.9),(-96.5,256),north.at(18,0),north.at(14.31,0)]
light = dict(tile=0xD9DAD9,steel=0x878A8E,iron=0x292C36,blue=0xB5CAE9,
             wood=0x454854,lamp=0xFFFFFD) | {'lamp:rose':0xF7D6E6,'lamp:cyan':0xCBEEF2}


def tunnel(m):
    arm = [(-74,148),(-78,148),(-96.6,159.3),curve[0],(-129,170)]
    branch = [(-129,170),(-139,181),(-156,187),(-162,190)]
    parts = [s.box(-133,167,-126,174),s.box(-165,186,-159,193),passage(arm,2.15),passage(branch,2),passage(curve,2.35)]
    for a,length in links:
        parts.append(passage([a.at(length,0),a.at(length+8,0)],1.55))
    exits = [[(-74,145.85),(-74,150.15)],north.opening(14.31,2.35)]
    exits.extend(a.opening(length,1.55) for a,length in links)
    hall(m,grid,s.union_all(parts),H,exits,[])
    # The upper landing sits in the Gridiron building, above the railway forecourt.
    flight(m,north,14.31,2.87,H,2.35)
    north.box(m,'steel',-.32,.27,-2.35,2.35,2.65,2.87)
    north.box(m,'tile',-.1,.05,-2.35,2.35,5.47,6.07)
    north.box(m,'blue',.05,.12,-2.35,2.35,5.47,5.92)
    if not m.detail:
        return
    for path in [arm,branch,curve]:
        for a,b in zip(path,path[1:]):
            d = np.subtract(b,a)
            axis = Axis(a,d)
            length = np.linalg.norm(d)
            if path is not curve:
                axis.box(m,'lamp',.2,length-.2,-.12,.12,H+2.97,H+3.07)
                continue
            arch = [(-2.13,.12),*[(-1.45-.68*np.cos(t),2.16+.68*np.sin(t))
                    for t in np.linspace(0,np.pi/2,9)],(2.18,3.09)]
            lining(m,axis,H,.04,length-.04,arch,'tile')
            for x in np.arange(.23,length-.46,1.65):
                for dx in [0,.09,.18,.27,.36]:
                    lining(m,axis,H,x+dx,x+dx+.075,[(y*.995,h-.012) for y,h in arch],'iron')
                for y in [-1,1]:
                    z = H+2.84+(y+1.45)*.069
                    axis.box(m,'lamp',x+.03,x+.12,y-.06,y+.06,z-.04,z-.01)
                axis.box(m,'iron',x,x+.02,-2.1,2.2,H,H+.003)
            axis.box(m,'lamp',0,length,2.18,2.24,H+.09,H+3.1)
            for x in np.arange(.02,length-.06,.065):
                phase = (a[1]+x)*np.pi/1.45
                width = .057*abs(np.sin(phase))**2
                if width>.002:
                    panel(m,axis,'lamp:rose' if np.sin(phase)>0 else 'lamp:cyan',
                          x+width,x,2.17,H+.09,H+3.1)
            axis.box(m,'iron',.1,length-.1,-2.19,-1.98,H+.18,H+.28)


def railway(m):
    for axis,length in gates+links:
        top = .44 if axis in (pancras,international) else 0
        flight(m,axis,length,top,H,1.55)
        axis.box(m,'steel',-.14,0,-1.55,1.55,top,top+3.2)
        axis.box(m,'blue',0,.11,-1.55,1.55,top+2.6,top+2.98)
        for d in [-1,1]:
            axis.box(m,'iron',0,.15,d*1.4,d*1.54,top,top+2.6)


def line(m,axis,x,y,a,b):
    axis.box(m,'lamp',x,a,y,b,H+3.06,H+3.15)


def halls(m):
    # Join the passages before cutting the stairwells out of the floor.
    parts = [s.box(-36,-18,20,11),s.box(-38,8,-32.8,123),
             s.box(-61,121,-30,144),rect(hotel,14,74,-3.2,10.72),
             passage([hotel.at(14,7),hotel.at(6,7),(-26,-33),(-26,-14)],2.3)]
    parts.append(s.Polygon([*bridge.opening(17,1.55),(-54,142),(-60,142)]).convex_hull)
    parts.append(passage([(-57,141),(-63,148),(-74,148)],2.15))
    plan = s.union_all(parts).difference(rect(court,-22,10.5,-3.6,3.6))
    holes = [axis.opening(length,w) for axis,length,w in entries]
    holes.extend(axis.opening(length,1.55) for axis,length in gates)
    holes.append(mouth)
    holes.append(main.opening(0,2.55))
    holes.extend([[(-74,145.85),(-74,150.15)],first.opening(0,2.55)])
    hall(m,grid,plan,H,holes,[])
    for x,y in [(-30,-10),(-30,4),(-7,6),(10,-2),(-55,126),(-55,140),(-45,126),(-45,140)]:
        grid.box(m,'tile',x-.5,x+.5,y-.65,y+.65,H,H+3.2)
        if m.detail:
            grid.box(m,'steel',x-.55,x+.55,y-.7,y+.7,H,H+.22)
            grid.box(m,'iron',x-.38,x+.38,y-.69,y-.65,H+.8,H+2.25)
            grid.box(m,'stone',x-.34,x+.34,y-.7,y-.69,H+.85,H+2.2)
    for x in (22,36,57,68):
        for y in (-1.6,8.7):
            hotel.box(m,'tile',x-.58,x+.58,y-.48,y+.48,H,H+3.2)
            if m.detail:
                hotel.box(m,'steel',x-.61,x+.61,y-.51,y+.51,H,H+.24)
    for y in [-1.1,.5,2.1,3.7,6.3,7.9,9.5]:
        hotel.box(m,'steel',40,41.55,y-.14,y+.14,H,H+1)
        if m.detail:
            hotel.box(m,'iron',39.98,41.57,y-.14,y+.14,H+.96,H+1.05)
    for x,y in [(-18,3),(-46,132)]:
        for i in range(-4,5):
            v = x+i*1.5
            grid.box(m,'steel',v-.13,v+.13,y-.85,y+.85,H,H+.96)
            if m.detail:
                grid.box(m,'iron',v-.14,v+.14,y-.87,y+.87,H+.96,H+1.04)
                grid.box(m,'blue',v-.08,v+.08,y-.81,y-.58,H+1.04,H+1.08)
    if not m.detail:
        return
    for x in range(-60,-30,2):
        grid.box(m,'steel',x,x+.018,121.1,143.9,H+3.18,H+3.2)
        grid.box(m,'stone',x,x+.015,121.1,143.9,H,H+.002)
    for y in range(122,144,2):
        grid.box(m,'steel',-60.9,-30.1,y,y+.018,H+3.18,H+3.2)
        grid.box(m,'stone',-60.9,-30.1,y,y+.015,H,H+.002)
    for x in range(18,72,6):
        hotel.box(m,'iron',x,x+3.5,-2.96,-2.8,H+.66,H+2.45)
        hotel.box(m,'stone',x+.06,x+3.44,-2.81,-2.77,H+.72,H+2.39)
        hotel.box(m,'blue',x,x+3.5,-2.77,-2.73,H+2.22,H+2.34)
    for x in range(-24,19,6):
        grid.box(m,'steel',x,x+3.3,-17.9,-17.1,H,H+2.58)
        grid.box(m,'iron',x+.17,x+3.15,-17.12,-17.05,H+.93,H+2.28)
    for y in range(11,121,3):
        line(m,grid,-36.6,y,-34.2,y+.19)
        grid.box(m,'steel',-37.9,-32.9,y+.25,y+.29,H+3.13,H+3.2)
    for x in np.arange(15,73,3):
        line(m,hotel,x,1,x+.2,9)
    for x in range(-59,-31,4):
        for y in range(123,144,3):
            line(m,grid,x,y,x+2.3,y+.18)
    for x in range(-34,19,4):
        for y in range(-16,11,3):
            if plan.contains(s.box(x,y,x+2.3,y+.18)):
                line(m,grid,x,y,x+2.3,y+.18)
    line(m,grid,-26.1,-32,-25.9,-18)
    for y in (125,137):
        grid.box(m,'iron',-41,-37,y,y+.12,H+2.44,H+2.91)
        grid.box(m,'tile',-40.94,-37.06,y-.01,y+.13,H+2.5,H+2.85)
        for x in [-40.6,-37.4]:
            grid.box(m,'iron',x,x+.04,y,y+.04,H+2.91,H+3.2)


names = ['street','railway','halls','tunnel','interchange','northern','victoria','piccadilly','transfer','old-link','subway','shallow']


# The Northern line runs east below the other deep lines here.
N, D, B = -28.1,-11.2,-22.1
base = Axis((-43,20),(.996,.083))
deep = Axis(base.at(-67,-8.5),base.u)
other = Axis(base.at(67,8.5),-base.u)
cross = [-39,-27,-2,34,46]
first = Axis((-50,121),(0,-1))
shaft = Axis((-53,83),base.at(-18,21)-at(-53,83))
run = np.linalg.norm(base.at(-18,21)-shaft.o)
finish = PLATFORM | dict(tile=0xDDDFD2,steel=0x8F9D94,blue=0x383970,wood=0x4A4E51)


def interchange(m):
    returns(m,first,H)
    returns(m,shaft,D)
    flight(m,first,28,H,D,2.55,True)
    upper = s.Polygon([*shaft.opening(0,2.55),(-58,86),(-45,86),(-45,93),(-58,93)]).convex_hull
    hall(m,grid,upper,D,[first.opening(28,2.55),shaft.opening(0,2.55),[(-45,87),(-45,91)]],
         [(-56,86,-47,86.24),(-56,90,-47,90.24)])
    flight(m,shaft,run,D,B,2.55,True)
    def local(p):
        return (p-base.o)@base.u,(p-base.o)@base.v
    edge = [local(p) for p in shaft.opening(run,2.55)]
    deck = s.union_all([s.Polygon([*edge,(-20,16),(-16,16)]).convex_hull,s.box(-20,-2,-16,16)])
    hall(m,base,deck,B,[edge,[(-16,-1.4),(-16,1.4)]],[(-18.1,-1,-17.9,19)])
    flight(m,Axis(base.at(-16,0),base.u),12,B,N,1.4)
    exits = [[(-4,-1.4),(-4,1.4)],[(48,-1.4),(48,1.4)]]
    for x in cross:
        for y in [-3.2,3.2]:
            exits.append([(x-1.4,y),(x+1.4,y)])
    hall(m,base,s.union_all([s.box(x-2,-3.2,x+2,3.2) for x in cross]),N,exits,
         [(x-.12,-3,x+.12,3) for x in cross])


def platforms(m):
    for axis,d in [(deep,1),(other,-1)]:
        centres = sorted(67+d*x for x in cross)
        side_platform(m,axis,N,[(x-1.4,x+1.4) for x in centres])
        if not m.detail:
            continue
        axis.box(m,'steel',-7,134,2.3,2.79,N+.012,N+.016)
        for z in [.08,.22,.36]:
            axis.box(m,'iron',-7,134,-1.9,-1.81,N+z,N+z+.055)
        for x in centres:
            for y in [x-1.48,x+1.48]:
                for i in range(8):
                    m.hexa('blue',[point(axis.at(y+u,v),N+.375*j)
                                   for j in [i,i+1] for depth in [5.1-.22*(j/8)**3]
                                   for u,v in [(-.075,depth),(.075,depth),(.075,5.35),(-.075,5.35)]])
            axis.box(m,'blue',x-1.55,x+1.55,5.11,5.35,N+3,N+3.2)
        for a,b in zip([-7]+[x+1.55 for x in centres],[x-1.55 for x in centres]+[134]):
            for x in np.arange(a+.3,b,.6):
                panel(m,axis,'steel',x+.01,x,5.29,N+.17,N+2.99)
            for z in np.arange(.25,2.95,.25):
                panel(m,axis,'steel',b,a,5.29,N+z,N+z+.009)
        axis.box(m,'tile',-7,134,4.56,5.18,N+2.89,N+3.25)
        axis.box(m,'lamp',-7,134,4.57,4.7,N+2.86,N+2.9)
        for x in np.arange(-6,133,2):
            axis.box(m,'steel',x,x+.02,4.55,5.19,N+2.88,N+3.22)


V, P = -17.1,-22.6
vic = Axis((147,71),(.9,.435))
pic = Axis((53,112),(.10,.995))
victoria = PLATFORM | dict(tile=0xECE9DB,steel=0x998F7C,blue=0x568CAE,wood=0x463E36)
piccadilly = PLATFORM | dict(tile=0xE4E2D7,steel=0xADA697,blue=0x363771,wood=0x33363A)
lines = [(vic,V,[-48,-32,3.5,30,47]),(pic,P,[-54.5,-17,15,38,53])]
main = Axis((20,0),(1,0))
banks = [(Axis(vic.at(-15,0),vic.u),16),(Axis(pic.at(-28,0),-pic.u),24)]


def pair(plan):
    return [Axis(plan.at(-67*d,-8.5*d),d*plan.u) for d in (1,-1)]


def faces(m,plan,h,links):
    for axis,d in zip(pair(plan),(1,-1)):
        openings = sorted(67+d*x for x in links)
        side_platform(m,axis,h,[(x-1.4,x+1.4) for x in openings])
        if not m.detail:
            continue
        axis.box(m,'iron',-7,134,2.3,2.79,h+.012,h+.016)
        axis.box(m,'tile',-7,134,4.76,5.27,h+2.56,h+3.18)
        axis.box(m,'blue',-7,134,4.73,4.77,h+2.9,h+2.96)
        for x in openings:
            for v in [x-1.47,x+1.47]:
                axis.box(m,'blue',v-.07,v+.07,5.08,5.34,h,h+2.58)
        for a,b in zip([-7]+[x+1.5 for x in openings],[x-1.5 for x in openings]+[134]):
            for z in np.arange(.2,2.55,.2):
                panel(m,axis,'steel',b,a,5.28,h+z,h+z+.008)
            for x in np.arange(a+.1,b-.02,.32):
                panel(m,axis,'steel',x+.009,x,5.275,h+.2,h+2.55)
            if plan is vic:
                for x in np.arange(a+1.7,b-1,4.3):
                    # Plain blue and ivory squares in the recessed bays.
                    for j in range(3):
                        for k in range(6):
                            y = x+.19*j
                            panel(m,axis,'tile' if (j+k)%3==1 else 'blue',y+.18,y,5.16,h+.93+.19*k,h+1.11+.19*k)
        if plan is pic:
            for a,b in zip([-7]+[x+1.5 for x in openings],[x-1.5 for x in openings]+[134]):
                if b-a>7:
                    for x in [(a+b)/2-1.44,(a+b)/2+1.44]:
                        axis.box(m,'yellow',x,x+.04,4.62,5.17,h+.67,h+.72)
                        axis.box(m,'yellow',x,x+.04,4.62,4.67,h+.4,h+.72)
            for x in np.arange(-6,133,1.8):
                axis.box(m,'lamp',x,x+1.72,2.34,2.51,h+4.04,h+4.14)
        else:
            axis.box(m,'blue',-7,134,-1.84,-1.78,h-.39,h-.15)


def transfer(m):
    # Paid passage from the forecourt to the northern escalator landing.
    returns(m,main,H)
    flight(m,main,15,H,D,2.55,True)
    parts = [s.box(-45,87,134,91),s.box(35,-3,41,89)]
    exits = [[(-45,87),(-45,91)],main.opening(15,2.55),[(35,12.6),(35,15.4)]]
    for (axis,length),(plan,h,links) in zip(banks,lines):
        returns(m,axis,D)
        flight(m,axis,length,D,h,2.55,True)
        parts.append(rect(axis,-6,0,-3,3))
        parts.append(passage([axis.at(-4,0),[axis.at(-4,0)[0],89]],2))
        exits.append(axis.opening(0,2.55))
        portals = [axis.opening(length,2.55)]
        doorways = [[plan.at(x-1.4,y),plan.at(x+1.4,y)] for x in links for y in (-3.2,3.2)]
        deck = s.union_all([rect(plan,x-2.5,x+2.5,-3.2,3.2) for x in links])
        hall(m,grid,deck,h,portals+doorways,[])
        if m.detail:
            for x in links:
                plan.box(m,'lamp',x-.12,x+.12,-3,3,h+3.02,h+3.14)
    hall(m,grid,s.union_all(parts),D,exits,[(-44,88.9,133,89.1),(37.9,-2,38.1,86),(129.8,64,130,87)])


def old_link(m):
    # Descend above the Northern line vault, then between the tracks.
    # Short sections keep the height range of each wall triangle local to the crossing.
    westward = Axis((35,14),(-1,0))
    levels = np.linspace(D,B,5)
    for i,(top,bottom) in enumerate(zip(levels,levels[1:])):
        flight(m,Axis(westward.at(5.5*i,0),westward.u),5.5,top,bottom,1.4)
    low = Axis(base.at(60,0),-base.u)
    opening = low.opening(0,1.4)
    deck = s.union_all([s.box(9,12,13,20),passage([(11,18),low.at(-3,7),low.at(-3,0)],1.7),
                        rect(low,-5,0,-2,2)])
    hall(m,grid,deck,B,[westward.opening(22,1.4),opening],[(10.9,13,11.1,19)])
    flight(m,low,12,B,N,1.4)


# Platforms 1 and 2 share the shallow railway under Euston Road.
C = -7.9
sub = Axis((-56,-80),(.832,.555))
access = (-5,28)
mouth = [hotel.at(x,10.72) for x in (30.6,33.4)]
shallow = dict(paint,stone=0xD6CDB6,green=0xECD050,wood=0x53514C)
shallow['black'] = shallow.pop('blue')


def surface_axis(d):
    return Axis(sub.at(-67*d,3*d),sub.u*d)


def subway(m):
    parts = [s.Polygon([*mouth,sub.at(-6.4,21.25),sub.at(-3.6,21.25)]).convex_hull,
             rect(sub,-5,28,-21.25,-17.25)]
    holes = [mouth]
    for x in access:
        parts.append(rect(sub,x-5.5,x-2,-19,19))
        for d in (-1,1):
            a = Axis(sub.at(x,17.25*d),-d*sub.v)
            flight(m,a,8,H,C,1.5)
            holes.append(a.opening(0,1.5))
            parts.append(rect(sub,x-5.5,x+2,17.25*d,21.25*d))
            if m.detail:
                sub.box(m,'lamp',x-5,x+1,19*d-.15,19*d+.15,H+3.1,H+3.18)
        if m.detail:
            sub.box(m,'lamp',x-3.9,x-3.6,-18,18,H+3.1,H+3.18)
    hall(m,grid,s.union_all(parts,grid_size=1e-7),H,holes,[])


def shallow_pair(m):
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    roof = [(y,3.09-.04*(y-1.65)**2) for y in np.linspace(-3,6.1,15 if m.detail else 6)]
    arch = [(-3,-1.35),*roof,(6.25,3.2)]
    end = s.Polygon([*arch,(6.25,-1.35)]).difference(s.Polygon(bore))
    for d in (-1,1):
        a = surface_axis(d)
        box = partial(a.box,m)
        tunnel_caps(m,a,C,bore)
        for x,y in [(-32,-4),(138,159)]:
            lining(m,a,C,x,y,bore,'iron')
        lining(m,a,C,-4,138,arch,'tile')
        for x in (-4,138):
            for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
                ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
                m.add('steel',[point(a.at(x,y),C+h) for y,h in (ring if x<0 else ring[::-1])])
        box('iron',-32,159,-2,2,C-1.56,C-1.35)
        box('iron',-4,138,-3,6.25,C-1.56,C-1.35)
        box('stone',-4,138,1.55,6.25,C-1.35,C)
        box('steel',-4,138,6.19,6.32,C-.1,C-.002)
        box('tile',-4,138,6.19,6.32,C+3.202,C+3.26)
        for y in (-.75,.75):
            box('steel',-32,159,y-.033,y+.033,C-1.16,C-.98)
        start = -4
        for x in sorted(67+d*v for v in access)+[139.5]:
            b = x-1.5
            box('tile',start,b,6.25,6.37,C,C+3.2)
            if m.detail:
                box('iron',start,b,6.2,6.25,C,C+.16)
                box('lamp',start,b,6.08,6.23,C+2,C+2.17)
                for v in np.arange(start+2,b-3,9):
                    box('wood',v,v+2.6,5.57,6.18,C+.39,C+.48)
                    box('wood',v,v+2.6,6.07,6.18,C+.48,C+.96)
                    for t in (v+.2,v+1.3,v+2.4):
                        box('iron',t,t+.06,5.64,6.12,C,C+.68)
            start = x+1.5
        if not m.detail:
            continue
        for x in np.arange(-4,137,1.75):
            lining(m,a,C,x,x+.08,[(y,h-.055) for y,h in roof],'wood')
        for x in np.arange(-3,135,4):
            box('iron',x,x+3.75,-3,-2.94,C-.7,C+1.97)
            box('wood',x+.07,x+3.68,-2.94,-2.92,C-.63,C+1.9)
            box('lamp',x,x+3.93,1.96,2.21,C+2.86,C+2.97)
        for y,v,mat in [(1.55,1.68,'lamp'),(1.84,1.96,'green'),(2,2.51,'steel')]:
            box(mat,-4,138,y,v,C,C+.007)
        for x in np.arange(-4,138,.6):
            box('steel',x,x+.009,2.51,6.25,C,C+.003)
        for y in np.arange(2.51,6.25,.45):
            box('steel',-4,138,y,y+.009,C,C+.004)


def tracks():
    for d in (-1,1):
        a = surface_axis(d)
        def pos(x):
            return [*(a.at(x,0)+ORIGIN).round(3),round(LEVEL+C-.98,3)]
        yield dict(station="King's Cross St Pancras",line='Metropolitan',platform=1 if d<0 else 2,
                   direction='westbound' if d<0 else 'eastbound',doors='left',
                   points=[pos(x) for x in (-32,0,134,159)],stop=pos(67))

    for p,axis in [(7,deep),(8,other)]:
        def xyz(x):
            e,n = axis.at(x,0)+ORIGIN
            return [round(e,3),round(n,3),round(LEVEL+N-.98,3)]
        yield dict(station="King's Cross St Pancras",line='Northern',platform=p,
                   direction='northbound' if p==7 else 'southbound',
                   points=[xyz(x) for x in (159,134,0,-32)],stop=xyz(67),doors='right')


    for (plan,h,_),line,number in zip(lines,['Victoria','Piccadilly'],[3,5]):
        for i,axis in enumerate(pair(plan)):
            def xyz(x):
                e,n = axis.at(x,0)+ORIGIN
                return [round(e,3),round(n,3),round(LEVEL+h-.98,3)]
            direction = ['northbound','southbound'] if plan is vic else ['westbound','eastbound']
            order = [(-32,0,134,159),(159,134,0,-32)][plan is pic]
            yield dict(station="King's Cross St Pancras",line=line,platform=number+i,
                       direction=direction[i],points=[xyz(x) for x in order],stop=xyz(67),
                       doors='left' if plan is vic else 'right')


if __name__ == '__main__':
    (ROOT/'tracks.json').write_text(json.dumps(list(tracks()),indent=2)+'\n')
    for name,build,colours in zip(names,[street,railway,halls,tunnel,interchange,platforms,
                                   lambda m: faces(m,*lines[0]),lambda m: faces(m,*lines[1]),transfer,old_link,subway,shallow_pair],
                                  [front,paint,paint,light,paint,finish,victoria,piccadilly,paint,paint,paint,shallow]):
        for detail in [True,False]:
            m = Tube(colours,detail,0)
            build(m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
