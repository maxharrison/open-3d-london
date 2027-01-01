"""Waterloo. The local x axis runs northwest along the Northern line."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, Tube, PLATFORM, gates, lining, point, tunnel_caps
from tube_large import screen_bore, BentRail, flight, hall, platform, screens

ROOT = Path(__file__).parent
ORIGIN = (531000,180000)
LEVEL = 4
grid = Axis((-34,-13),(-.45,.893))
at = grid.at
M, N = -15.6,-21.2
paint = dict(tile=0xD6D8D7,stone=0xC7BDB0,iron=0x242329,green=0x2B3755,
             steel=0x83888B,blue=0x192C61,wood=0x634E3B,lamp=0xFFFFF6)
northern = PLATFORM | dict(tile=0xEFE6D4,steel=0x67666A,blue=0x506E7E)
# Banks leading up to the railway concourse.
banks = [(-60,-22,-29,-22,0),
         (-76,18,-45,18,0),(-76,25,-45,25,0)]
stairs = [-57,-30,6,38]
links = [x+13 for x in stairs]
names = ['halls','interchange','northern','bakerloo','baker-passages','york-road','bakerloo-south','colonnade','jubilee','gallery','transfer','city-hall','city-platforms']


def portal(x,y,w,along=True):
    return [(x,y-w),(x,y+w)] if along else [(x-w,y),(x+w,y)]


# The York Road footway enters the southeast face of Four Casson Square.
york = Axis(at(55.35,32.1),.83*grid.u+.56*grid.v)
down = Axis(york.at(11,10.5),-york.u)


def local(p):
    return (p-grid.o)@grid.u,(p-grid.o)@grid.v


def york_hall(m):
    plan = s.box(0,-5,17,15).difference(s.box(-1,7.95,11,13.05))
    hall(m,york,plan,0,[portal(0,0,3.6),portal(11,10.5,2.55)],[])
    box = lambda mat,*args: york.box(m,mat,*args)
    box('stone',0,.2,7.9,13.1,-.6,3.24)
    box('steel',-.32,.28,-3.7,3.7,-.13,0)
    for sgn in [-1,1]:
        y = sgn*3.67
        box('iron',-.2,.28,y-.11,y+.11,0,3.2)
        box('stone',-.24,-.19,y-.09,y+.09,.1,3.1)
    box('blue',-.21,.15,-3.8,3.8,2.82,3.24)
    box('steel',-2.6,.12,-4.9,4.9,3.56,3.64)
    for y in [-4.7,-3.93,3.93,4.7]:
        box('stone',-.48,.1,y-.17,y+.17,0,4.12)
    for y in np.arange(-4.5,4.6,1.5):
        box('iron',-2.61,0,y-.036,y+.036,3.48,3.68)
    for y in [-4,-2.4,-.8,.8,2.4,4]:
        box('steel',-2.35,-2.18,y-.085,y+.085,0,.94)
    if m.detail:
        for y in np.arange(-4,15,2):
            box('iron',.18,16.85,y-.12,y+.12,3.03,3.18)
            box('lamp',.35,16.65,y-.06,y+.06,3,3.04)
        for x in [5,11]:
            box('steel',x-.31,x+.31,4.1,4.72,0,3.15)
        for y in [-4.8,14.8]:
            for x in np.arange(.2,16.8,.72):
                box('stone',x,x+.055,y-.08,y+.08,.05,3)
    gates(m,down,0,.13)
    # Three lanes between stainless-steel balustrades.
    down.stairs(m,0,47,2.48,0,M,92)
    for v in [-2.46,-.82,.82,2.46]:
        down.box(m,'steel',0,47,v-.13,v+.13,-.24,.89,-M)
        down.box(m,'iron',0,47,v-.14,v+.14,.89,.97,-M)
    for v in [-2.55,2.55]:
        down.box(m,'tile',0,47,v-.09,v+.09,-.42,3.2,-M)
    down.box(m,'iron',-.02,47,-2.58,2.58,-.52,-.23,-M)
    down.box(m,'steel',0,47,-2.55,2.55,3.2,3.35,-M)
    if m.detail:
        for x in range(0,46,2):
            h = M*x/47+3.06
            for v in [-1.64,0,1.64]:
                down.box(m,'lamp',x,x+1.88,v-.065,v+.065,h,h+.08,-M*1.88/47)


def halls(m):
    for x,y,a,b,h in banks:
        axis = Axis(at(x,y),at(a,b)-at(x,y))
        flight(m,axis,np.hypot(a-x,b-y),h,M,2.55,True)
        gates(m,axis,h,.13)
        if h==0:
            # The gate at the boundary with the main-line model is open.
            exits = [portal(x,y,2.55),portal(x-7,y,2.3)]
            if y==-22:
                exits.append(portal(-65.65,-19,1.1,False))
            hall(m,grid,s.box(x-7,y-3,x,y+3),0,exits,[])
            axis.box(m,'blue',-6.89,-6.8,-2.5,2.5,2.53,2.92)
            for v in [-2.4,2.4]:
                axis.box(m,'steel',-6.9,-6.75,v-.1,v+.1,0,2.53)


def interchange(m):
    parts = [s.box(-60,-11,43,-7),s.box(-60,10.5,40,14.5),
             s.box(-29,-26,-21,-9),s.box(-45,13,-37,29)]
    holes = [portal(a,b,2.55,x!=a) for x,y,a,b,h in banks]
    edge = [local(p) for p in down.opening(47,2.55)]
    holes.extend([edge,portal(5.5,-11,2.4,False)])
    parts.append(s.Polygon([*edge,(13,12),(21,12)]).convex_hull)
    lights = [(-59,-9.1,42,-8.9),(-59,12.4,39,12.6),(16.5,14,16.7,18),(-42,16,-41.8,28),(-25,-25,-24.8,-11)]
    exits = []
    low = []
    for x in stairs:
        parts.append(s.box(x-3.5,-8,x,14))
        holes.append(portal(x,2.5,1.4))
        lights.append((x-2,-7,x-1.8,14))
        flight(m,Axis(at(x,2.5),grid.u),11,M,N,1.4)
        low.append(s.box(x+11,-.7,x+15,5.7))
        exits.extend([portal(x+11,2.5,1.4),portal(x+13,-.7,1.4,False),portal(x+13,5.7,1.4,False)])
    holes.extend(portal(x,14.5,1.4,False) for x in bridges)
    hall(m,grid,s.union_all(parts),M,holes,lights)
    hall(m,grid,s.union_all(low),N,exits,[(x-.1,0,x+.1,5) for x in links])


def platforms(m):
    for y,sign in [(11,-1),(-6,1)]:
        axis = Axis(at(-67*sign,y),sign*grid.u)
        platform(m,axis,N,sorted(67+sign*x for x in links),True)


# The two Bakerloo bores overlap in plan in OSM. Separate them to fit full-height vaults.
B3, B4, BRIDGE = -18.9,-14.45,-12.8
bridges = [-35,1]
bends = [(-49-7*i,-.035*(i+1)) for i in range(6)] + [(20+6*i,.035*(i+1)) for i in range(5)]
rails = [BentRail(grid,-20,34,1,bends),BentRail(grid,-20,52,-1,bends)]
bakerloo = PLATFORM | dict(tile=0xEDE5D5,steel=0x292A2D,blue=0x765343)


def baker_platforms(m):
    platform(m,rails[0],B3,[x+16+87 for x in bridges],False)


def baker_south(m):
    platform(m,rails[1],B4,[47-(x-10) for x in bridges[::-1]],False)


def baker_passages(m):
    for x in bridges:
        # Pass over the northbound vault before descending between the two tracks.
        flight(m,Axis(at(x,20),-grid.v),5.5,BRIDGE,M,1.4)
        deck = s.union_all([s.box(x-1.4,20,x+1.4,43),s.box(x-2,41,x+2,45)])
        hall(m,grid,deck,BRIDGE,[portal(x,20,1.4,False),portal(x-2,43,1.4),portal(x+2,43,1.4)],
             [(x-.1,20,x+.1,44)])
        flight(m,Axis(at(x+2,43),grid.u),12,BRIDGE,B3,1.4)
        flight(m,Axis(at(x-2,43),-grid.u),6,BRIDGE,B4,1.4)
        three = [portal(x+14,43,1.4),portal(x+16,39.3,1.4,False)]
        four = [portal(x-8,43,1.4),portal(x-10,46.7,1.4,False)]
        if x==bridges[0]:
            three.append(portal(x+18,43,1.4))
        else:
            four.append(portal(x-12,43,1.4))
        hall(m,grid,s.box(x+14,39.3,x+18,45),B3,three,[(x+15.9,40,x+16.1,44)])
        hall(m,grid,s.box(x-12,41,x-8,46.7),B4,four,[(x-10.1,42,x-9.9,46)])
    flight(m,Axis(at(-11,43),-grid.u),6,B4,B3,1.4)


# The street entrance at the north end of the covered Waterloo Road footway.
road = Axis((156,-38),(-.33,.944))
metal = dict(steel=0x93989C,iron=0x282A2D,blue=0x182F75,tile=0xD7D5CA,
             brick=0x895A42,red=0x793432,stone=0xB9BAB5,lamp=0xFFFEF5)


def colonnade(m):
    def box(mat,*args):
        road.box(m,mat,*args)
    box('tile',-.22,4,-10,10,-1.6,-.22,-.22)
    box('tile',4,16,-10,10,-1.6,0)
    # The first eight metres of the descent are inside the colonnade ground cut.
    box('steel',15.96,24.04,-2.52,2.52,-.83,-.62,-M*8.08/30)
    box('steel',0,16,-10,10,4.85,5.1)
    for side in [-1,1]:
        y = side*10
        box('brick',0,16,y-.15,y+.15,-.3,4.85)
        box('iron',-.12,.12,side*3.6,y,-.3,4.85)
        box('steel',-.21,.61,side*3.55,side*3.69,-.3,3.2)
        for x in (4,10):
            # The concrete legs splay towards the overhead girders.
            m.hexa('stone',[point(road.at(x+dx,side*v),z)
                            for z,c,w in [(0,4.2,.32),(4.85,4.95,.66)]
                            for dx,v in [(-.38,c-w),(.38,c-w),(.38,c+w),(-.38,c+w)]])
            box('steel',x-.41,x+.41,side*3.83,side*4.58,0,.67)
        box('steel',16,16.18,side*2.55,y,0,4.85)
    box('steel',16,16.18,-2.55,2.55,3.2,4.85)
    box('iron',0,.18,-3.6,3.6,3.2,4.85)
    box('blue',-.27,-.12,-9.9,9.9,3.18,3.65)
    for y in [-3.2,-1.6,0,1.6,3.2]:
        box('steel',9,10.6,y-.13,y+.13,0,.96)
        box('iron',8.97,10.63,y-.14,y+.14,.96,1.03)
    if not m.detail:
        return
    for side in [-1,1]:
        box('steel',-.62,-.56,side*3.65,side*8.8,.91,.97)
        for v in [3.8,6,8.6]:
            box('steel',-.61,-.54,side*v-.04,side*v+.04,-.3,.95)
    box('iron',.62,.92,-1.6,1.6,2.73,3.13)
    for y in [-1.42,1.42]:
        box('iron',.7,.76,y-.04,y+.04,3.13,4.85)
    # Brushed cladding with recessed horizontal and vertical joints.
    for i in range(-10,10):
        for j in range(6):
            if -4<=i<4 and j<4:
                continue
            box('steel',-.17,-.11,i+.009,i+.991,j*.8+.01,(j+1)*.8-.01)
    for side in [-1,1]:
        box('steel',-.17,-.11,side*3.6,side*4,0,3.2)
        for j in range(9):
            y = side*(8.85+.115*j)
            box('iron',-.24,-.17,y,y+.056,.16,3.14)
        for x in (2.6,8,13.4):
            # Recesses in the brick side walls.
            y = side*9.83
            box('iron',x-1.72,x+1.72,y-.03,y+.03,0,2.03)
            for i in range(18):
                a,b = np.pi*np.array([i+.02,i+.98])/18
                rim = [(x+r*np.cos(t),2+np.sin(t)*r) for r,t in [(1.72,a),(1.96,a),(1.96,b),(1.72,b)]]
                m.hexa('brick',[point(road.at(u,v),z) for v in [y-.12,y+.12] for u,z in rim])
                p,q = [point(road.at(u,y),z) for u,z in [rim[0],rim[3]]]
                centre = point(road.at(x,y),2)
                m.add('iron',[[centre,p,q] if side>0 else [centre,q,p]])
    for x in range(0,16,2):
        box('red',x,x+.18,-10,10,4.42,4.85)
        for y in [-7,-3,3,7]:
            box('lamp',x+.26,x+1.84,y-.11,y+.11,4.57,4.69)
    for y in [-5,5]:
        box('red',0,16,y-.16,y+.16,4.16,4.46)
    for y in [-9,-7,-5,-3,3,5,7,9]:
        box('iron',15.96,16,y,y+.035,0,4.84)
    for y in [-8,-6,6,8]:
        box('steel',14.7,16,y-.88,y+.88,0,2.4)
        box('iron',14.64,14.7,y-.57,y+.57,.92,1.93)
        box('blue',14.62,14.65,y-.46,y+.46,1.3,1.8)


# The lower banks flank the island. The connecting gallery passes above the bores.
J = -30
jrails = [Axis(road.at(16,75),-road.v),Axis(road.at(33,-59),road.v)]
crossings = [-41.5,0,41.5]
concrete = paint | dict(tile=0xB6B9BA,steel=0x878D92,blue=0x44494F,green=0x525960)
screen = dict(steel=0x81898D,stone=0xAAA9A5,iron=0x282B30,glass=0x687879,
              black=0x090B0D,tile=0xC9CDCB,lamp=0xF8FBFF,yellow=0xE0B244)
walkway = [local(road.at(34,11)),local(road.at(34,20)),(-19,-62),(5.5,-32),(5.5,-11)]


def jubilee(m):
    for axis,start,sign in zip(jrails,[75,-59],[-1,1]):
        screens(m,axis,J,sorted((y-start)*sign for y in crossings))


def gallery(m):
    # The screens already use eight materials. Keep their removable ends with the gallery.
    m.materials['cap'] = (screen['black'],0,.72)
    m.tris['cap'] = []
    for a in jrails:
        tunnel_caps(m,a,J,screen_bore(m))
    flight(m,Axis(road.at(16,0),road.u),30,0,M,2.55,True)
    parts = [s.box(46,-11,53,11)]
    holes = [portal(46,0,2.55),portal(34,11,2.4,False)]
    lights = [(49,-10,49.3,10)]
    for d in [-1,1]:
        parts.append(s.box(21,d*5,48,d*11))
        holes.append(portal(24.5,d*11,2.55,False))
        lights.append((22,d*7.9,49,d*8.1))
        flight(m,Axis(road.at(24.5,d*11),road.v*d),28,M,J,2.55,True)
    hall(m,road,s.union_all(parts),M,holes,lights)
    for y in crossings:
        exits = [portal(x,y,1.4) for x in (21.3,27.7)]
        if y:
            exits.append(portal(24.5,np.sign(y)*39,2.55,False))
        hall(m,road,s.box(21.3,y-2.5,27.7,y+2.5),J,exits,[(21.6,y-.12,27.4,y+.12)])
    if m.detail:
        for d in [-1,1]:
            for x in range(22,47,3):
                road.box(m,'steel',x,x+.15,d*5.1,d*10.9,M+2.91,M+3.2)
                for y in (6,10):
                    road.box(m,'lamp',x+.2,x+2.92,d*y-.09,d*y+.09,M+3,M+3.09)


def transfer(m):
    plan = s.LineString(walkway).buffer(2.4,cap_style='flat',join_style='mitre')
    holes = [[local(road.at(x,11)) for x in (31.6,36.4)],portal(5.5,-11,2.4,False)]
    hall(m,grid,plan,M,holes,[])
    for i,(a,b) in enumerate(zip(walkway,walkway[1:])):
        p,q = at(*a),at(*b)
        axis = Axis(p,q-p)
        length = np.linalg.norm(q-p)
        if i==1:
            for v in [-2.13,0,2.13]:
                axis.box(m,'steel',2,length-2,v-.16,v+.16,M,M+.92)
                axis.box(m,'iron',2,length-2,v-.17,v+.17,M+.92,M+1)
            for v in [-1.06,1.06]:
                axis.box(m,'iron',2,length-2,v-.91,v+.91,M,M+.03)
        if m.detail:
            for v in [-.88,.88]:
                axis.box(m,'lamp',.6,length-.6,v-.1,v+.1,M+2.65,M+2.76)
            if i==1:
                arch = [(-2.33*np.cos(t),1.5+1.65*np.sin(t)) for t in np.linspace(0,np.pi,25)]
                lining(m,axis,M,1,length-1,arch,'steel')
                for x in np.arange(1,length-1,.94):
                    lining(m,axis,M,x,x+.035,[(y*.994,h-.018) for y,h in arch],'iron')
                for y,h in arch[2:-2:2]:
                    axis.box(m,'iron',1,length-1,y-.012,y+.012,M+h-.026,M+h+.01)
            for x in np.arange(1,length-1,1.6):
                axis.box(m,'iron',x,x+.04,-2.29,2.29,M+3.02,M+3.17)
                if i==1:
                    axis.box(m,'steel',x,x+.03,-2.05,2.05,M+.03,M+.035)


# Short cut-and-cover station across the south end of the railway. Behind the platforms in the north-west the tracks bend
# north by BEND, as the line does, and end there. A train needs a radius of 52 m or more.
W,LAST,TURN,BEND = -5.8,72,62,np.radians(12.5)
city = Axis(at(-150,-54),.849*grid.u+.529*grid.v)
drain = dict(tile=0xE2DECF,stone=0xABA89E,steel=0x807F78,iron=0x28272A,
             black=0x07080A,blue=0xA23829,yellow=0xECC135,lamp=0xFFFEF5)


def bend(d):
    """Points along the bent end of a track. d is 1 for platform 25 and -1 for 26. The middle of the curve lies north."""
    a = np.linspace(0,BEND,7)
    radius = TURN+d*2.75
    return [city.at(LAST+radius*np.sin(k),radius*np.cos(k)-TURN) for k in a]


def city_hall(m):
    # The paid area joins the south bank of the main-line concourse.
    edge = [local(city.at(88,v)) for v in (-11.4,-8.6)]
    join = portal(-65.65,-19,1.1,False)
    hall(m,grid,s.Polygon([*join,(-64.55,-15.2),edge[1],edge[0],(-66.75,-17.6)]),0,[edge,join],[])
    hall(m,city,s.box(77,-12,88,12),0,[portal(88,-10,1.4),portal(88,0,2.3),portal(77,-10,1.4),portal(77,10,1.4)],
         [(79,-11,79.25,11),(85,-11,85.25,11)])
    city.box(m,'blue',87.72,87.87,-2.4,2.4,2.55,2.94)
    for y in (-2.4,2.4):
        city.box(m,'steel',87.72,87.87,y-.11,y+.11,0,2.55)
    for d in [-1,1]:
        flight(m,Axis(city.at(77,d*10),-city.u),18,0,W,1.4)
        hall(m,city,s.box(55,8.05*d,59,12*d),W,
             [portal(59,d*10,1.4),portal(57,d*8.05,1.4,False)],[(56.9,8.2*d,57.1,11.8*d)])
    if m.detail:
        for x in (79,85):
            for y in (-6,0,6):
                city.box(m,'stone',x-.24,x+.24,y-.28,y+.28,0,3.1)
        for y in [-11.5,-8.5,8.5,11.5]:
            city.box(m,'steel',80,81.6,y-.12,y+.12,0,1)


def city_platforms(m):
    def box(mat,a,b,c,d,z,h):
        city.box(m,mat,a,b,c,d,W+z,W+h)

    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    for d in [-1,1]:
        rail = Axis(city.at(-30,d*2.75),city.u)
        tunnel_caps(m,rail,W,bore,(-32,))
        for a,b in [(-32,30),(100,30+LAST)]:
            lining(m,rail,W,a,b,bore,'iron')
        course = bend(d)
        for p,q in zip(course,course[1:]):
            part = Axis(p,q-p)
            size = np.linalg.norm(q-p)
            # A little longer, so that no slit opens on the outside of the curve.
            lining(m,part,W,-.06,size+.06,bore,'iron')
            part.box(m,'iron',-.06,size+.06,-2.05,2.05,W-1.58,W-1.35)
            for y in (-.75,.75):
                part.box(m,'steel',0,size,y-.04,y+.04,W-1.15,W-.98)
        tunnel_caps(m,part,W,bore,(size+.06,))
        box('iron',-62,LAST,d*.7,d*4.8,-1.58,-1.35)
        for y in (2,3.5):
            box('steel',-62,LAST,d*y-.04,d*y+.04,-1.15,-.98)
        box('tile',0,70,d*4.3,d*8.05,-1.35,0)
        box('tile',0,70,d*4.1,d*8.15,3.2,3.45)
        box('tile',0,70,d*7.97,d*8.13,-.16,-.002)
        for a,b in [(0,55.6),(58.4,70)]:
            box('tile',a,b,d*8.05,d*8.18,0,3.2)
        end = s.box(-2.75,-1.35,5.3,3.2).difference(s.Polygon(bore))
        for x in [0,70]:
            for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
                ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
                m.add('stone',[point(city.at(x,d*(2.75+y)),W+h) for y,h in (ring if (x==0)==(d>0) else ring[::-1])])
        if not m.detail:
            continue
        for mat,y,v in [('tile',4.3,4.42),('yellow',4.54,4.63),('steel',4.85,5.22)]:
            box(mat,0,70,d*y,d*v,0,.014)
        for y in [4.3,7.84]:
            box('blue',0,70,d*y,d*(y+.14),2.95,3.2)
        for x in np.arange(.5,70,2.5):
            box('lamp',x,x+.19,d*5.3,d*7.15,3.14,3.2)
            box('steel',x,x+.016,d*4.45,d*7.84,3.18,3.2)
        for x in np.arange(.4,69,.72):
            box('stone',x,x+.15,d*1.5,d*4,-1.35,-1.17)
        for a,b in [(0,55.6),(58.4,70)]:
            box('stone',a,b,d*7.91,d*8.05,0,.41)
            for x in np.arange(a+.3,b-.9,.9):
                box('stone',x,x+.012,d*8.02,d*8.05,.42,3)
            for x in np.arange(a+1,b-3,6):
                box('steel',x,x+2.5,d*7.92,d*8.05,.91,2.39)
                box('tile',x+.09,x+2.41,d*7.9,d*7.92,1,2.3)
                box('stone',x,x+2.5,d*7.5,d*7.98,0,.43)
                box('blue',x+.08,x+2.42,d*7.48,d*7.93,.43,.48)
        for x in range(5,70,15):
            box('iron',x,x+.1,d*5.2,d*7.1,2.47,2.89)
            box('tile',x-.01,x+.11,d*5.25,d*7.05,2.52,2.84)
            for y in (5.5,6.8):
                box('iron',x,x+.04,d*y,d*(y+.03),2.89,3.2)
    box('iron',0,70,-4.2,4.2,3.2,4.05)
    box('stone',0,70,-.7,.7,-1.35,3.2)
    if m.detail:
        for d in [-1,1]:
            for h in np.arange(-.9,2.6,.14):
                box('steel',0,70,d*.7,d*.71,h,h+.009)
            for x in (8,29,53):
                box('steel',x-.65,x+.65,d*.712,d*.73,-1.35,1.05)
                for i in range(16):
                    a,b = np.pi*np.array([i,i+1])/16
                    ring = [(x+r*np.cos(t),1.05+r*np.sin(t)) for r,t in [(.61,a),(.75,a),(.75,b),(.61,b)]]
                    m.hexa('tile',[point(city.at(u,d*v),W+h) for v in [.72,.81] for u,h in ring])
                    p,q = [point(city.at(u,d*.73),W+h) for u,h in (ring[0],ring[-1])]
                    centre = point(city.at(x,d*.73),W+1.05)
                    m.add('steel',[[centre,p,q] if d<0 else [centre,q,p]])
            for h in (2.1,2.24,2.38):
                box('iron',0,70,d*.7,d*.84,h,h+.065)
            for x in np.arange(.2,69,2):
                box('steel',x,x+.06,d*.71,d*.87,2,3.2)


def tracks():
    for p,y,direction in [(1,11,1),(2,-6,-1)]:
        def xyz(x):
            e,n = at(x*direction,y)+ORIGIN
            return [round(e,3),round(n,3),round(LEVEL+N-.98,3)]
        yield dict(station='Waterloo',line='Northern',platform=p,
                   direction='northbound' if p==1 else 'southbound',
                   points=[xyz(d) for d in (-92,-67,67,99)],stop=xyz(0),doors='right')

    for p,axis,h in [(3,rails[0],B3),(4,rails[1],B4)]:
        def xyz(x):
            e,n = axis.at(x,0)+ORIGIN
            return [round(e,3),round(n,3),round(LEVEL+h-.98,3)]
        yield dict(station='Waterloo',line='Bakerloo',platform=p,
                   direction='northbound' if p==3 else 'southbound',
                   points=[xyz(d) for d in (-32,0,*axis.joints,134,159)],stop=xyz(67),doors='left')

    for p,axis in enumerate(jrails,5):
        def xyz(x):
            e,n = axis.at(x,0)+ORIGIN
            return [round(e,3),round(n,3),round(LEVEL+J-.98,3)]
        yield dict(station='Waterloo',line='Jubilee',platform=p,
                   direction='westbound' if p==5 else 'eastbound',
                   points=[xyz(d) for d in (159,134,0,-32)],stop=xyz(67),doors='right')

    for p,d in [(25,1),(26,-1)]:
        def xyz(x):
            e,n = city.at(x,d*2.75)+ORIGIN
            return [round(e,3),round(n,3),round(LEVEL+W-.98,3)]
        yield dict(station='Waterloo',line='Waterloo & City',platform=p,
                   direction='northbound' if d>0 else 'southbound',
                   points=([xyz(x) for x in [-62,0,70]]+[[*(p+ORIGIN).round(3).tolist(),round(LEVEL+W-.98,3)] for p in bend(d)])[::d],stop=xyz(35),doors='left')


if __name__ == '__main__':
    (ROOT/'tracks.json').write_text(json.dumps(list(tracks()),indent=2)+'\n')
    for name,build,colours in zip(names,[halls,interchange,platforms,baker_platforms,baker_passages,york_hall,baker_south,colonnade,jubilee,gallery,transfer,city_hall,city_platforms],
                                  [paint,paint,northern,bakerloo,paint,paint,bakerloo,metal,screen,concrete,concrete,paint,drain]):
        for detail in (True,False):
            model = Tube(colours,detail,N)
            if build is jubilee and detail:
                model.materials["clear"] = (0xA9BFBD,0,.08)
                model.tris["clear"] = []
            build(model)
            model.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
