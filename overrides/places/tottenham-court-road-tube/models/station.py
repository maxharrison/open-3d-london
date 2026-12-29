"""Tottenham Court Road, measured from the north end of the two glass pavilions."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, Tube, point, panel, lining, side_platform, PLATFORM
from tube_large import at_level, hall, flight, returns

ROOT = Path(__file__).parent
ORIGIN = (529800,181400)
LEVEL = 25.5
H = -7.6
grid = Axis((47.1,-32),(12.3,-48.4))
south = Axis(grid.at(50,0),-grid.u)
entries = [(grid,18,3.35),(south,18,3.35)]
names = ['pavilions','hall','approach','northern','central-link','central','dean','elizabeth-link','eastbound','westbound']
paint = dict(tile=0xE7E8E6,steel=0xA3A8AA,iron=0x292C30,blue=0x28396E,
             glass=0x91ACB2,green=0x405358,wood=0x676C70,lamp=0xFFFFF9)


def bands(m,a,start,end,y,z):
    # Alternate solid and inclined bars within independent pale panels.
    if not m.detail:
        return
    count = max(1,round((end-start)/2.8))
    pitch = (end-start)/count
    for i in range(count):
        x = start+i*pitch
        a.box(m,'tile',x+.008,x+pitch-.008,y-.016,y+.016,z+.12,z+3.16)
        for j in range(2):
            lean = (0,.32,-.32)[(i+j)%3]
            for k in range(5):
                u = x+.24+k*(pitch-.55)/5
                m.hexa('iron',[point(a.at(u+v+lean*(t-.5),y+d),z+.16+1.48*j+1.44*t)
                               for t in (0,1) for v,d in [(0,-.023),(.18,-.023),(.18,.023),(0,.023)]])


heights = (.4,0)


def pavilion(m,a,length,w,H):
    pane = 'clear' if m.detail else 'glass'
    # Two moving lanes and the fixed stair alongside them.
    a.box(m,'steel',-.22,3,-w,w,-.32,0)
    for y,half in [(-1.55,1.65),(1.78,1.48)]:
        lane = Axis(a.at(3,y),a.u)
        lane.stairs(m,0,15,half,0,H,round(-H/.17),y<0)
    a.box(m,'iron',3,length,-w,w,-.51,-.23,-H)
    for d in (-1,1):
        y = d*w
        a.box(m,'tile',3,length,y-.09,y+.09,-.5,3.2,-H)
        a.box(m,'tile',0,3,y-.09,y+.09,-.32,3.2)
        a.box(m,'steel',0,.25,y-.14,y+.14,0,3.24)
        if m.detail:
            for x in np.arange(3,17.9,.6):
                z = H*(x-3)/15
                a.box(m,'steel',x,x+.014,y-.1,y+.1,z,z+3.12)
            a.box(m,'iron',3,18,y-.108,y+.108,.12,.27,-H)
            a.box(m,'lamp',3,18,d*1.8-.11,d*1.8+.11,3.06,3.16,-H)
    for d in (-1,1):
        bands(m,a,0,4,d*(w-.135),0)
    # Start the descending soffit where the glazed enclosure ends.
    depth,width,height = (14,4.45,9) if a is grid else (16,5.9,15)
    drop = 6 if a is grid else 10
    eave = height-drop
    z = 3.2+H*(depth-3)/15
    a.box(m,'tile',depth,18,-w,w,z,z+.16,z-3.2-H)
    a.box(m,'tile',depth-.13,depth,-w,w,z,eave)
    a.box(m,pane,depth-.13,depth,-width,width,eave,eave+.13)
    a.box(m,pane,0,.1,-width,width,3.3,height)
    a.box(m,pane,0,depth,-width,width,height,height+.13,drop)
    a.box(m,'blue',-.18,.13,-w,w,2.94,3.31)
    for d in (-1,1):
        y = d*width
        lo,hi = sorted([d*w,y])
        a.box(m,'steel',0,.18,lo,hi,-.3,3.31)
        m.hexa(pane,[point(a.at(x,v),h) for top in (False,True)
                        for x,v in [(0,y-.09),(depth,y-.09),(depth,y+.09),(0,y+.09)]
                        for h in [height-drop*x/depth if top else -.32]])
        a.box(m,'steel',0,depth,lo,hi,-.25,0)
        a.box(m,pane,depth-.13,depth,lo,hi,0,eave)
        # Conceal the skim above the sloping inner lining.
        a.box(m,'tile',3,depth,d*w-.08,d*w+.08,z-.05,3.2)
        if m.detail:
            for x in np.linspace(0,depth,10):
                a.box(m,'green',x-.065,x+.065,y-.16,y+.16,0,height+.19-drop*x/depth)
            for h in np.linspace(.18,eave,4):
                a.box(m,'green',0,depth,y-.14,y+.14,h-.045,h+.045)
    if m.detail:
        for y in np.linspace(-width,width,8):
            a.box(m,'green',-.045,.14,y-.045,y+.045,3.3,height+.16)
            a.box(m,'green',0,depth,y-.04,y+.04,height-.1,height+.16,drop)
        for h in np.arange(3.36,height,1.85):
            a.box(m,'green',-.04,.15,-width,width,h,h+.065)
        for x in np.linspace(.12,depth-.12,6):
            h = height-drop*x/depth
            a.box(m,'steel',x-.09,x+.09,-width,width,h-.31,h+.19)
            a.box(m,'lamp',x-.08,x+.08,-w,w,h-.34,h-.31)


def pavilions(m):
    for (a,length,w),z in zip(entries,heights):
        at_level(m,z,pavilion,a,length,w,H-z)


def ticket(m):
    holes = [[(x,-3.35),(x,3.35)] for x in (18,32)]
    holes.append([(32,-24.55),(32,-19.45)])
    holes.append([(32,-17.4),(32,-12.3)])
    holes.append([(18,-35),(18,-29)])
    hall(m,grid,s.box(18,-39,32,5),H,holes,[])
    for x,runs in [(18.14,[(-39,-35),(-29,-3.36)]),(31.86,[(-39,-24.55),(-19.45,-17.4),(-12.3,-3.36)])]:
        for start,end in runs:
            bands(m,Axis(grid.at(x,0),grid.v),start,end,0,H)
    for x in (20,30):
        for y in (-34,-26,-18,-10):
            grid.box(m,'tile',x-.46,x+.46,y-.46,y+.46,H,H+3.2)
            if m.detail:
                grid.box(m,'steel',x-.5,x+.5,y-.5,y+.5,H,H+.24)
    for x in np.arange(19,32,1.5):
        grid.box(m,'steel',x-.095,x+.095,-13,-11.2,H,H+.95)
        if m.detail:
            grid.box(m,'iron',x-.10,x+.10,-13,-11.2,H+.94,H+1.04)
            grid.box(m,'blue',x-.08,x+.08,-11.7,-11.4,H+1.04,H+1.06)
    if not m.detail:
        return
    for x in np.arange(18.1,32,.9):
        grid.box(m,'wood',x,x+.018,-39,5,H+3.175,H+3.2)
    for y in np.arange(-38.8,5,.9):
        grid.box(m,'wood',18,32,y,y+.018,H+3.174,H+3.2)
    for y in np.arange(-37,5,3.6):
        for x in (19.2,23.9,28.6):
            grid.box(m,'lamp',x,x+1.78,y,y+.46,H+3.11,H+3.17)
    for i in range(6):
        x = 21+i*1.38
        grid.box(m,'steel',x,x+1.18,4.45,5,H,H+2.23)
        grid.box(m,'iron',x+.1,x+1.08,4.38,4.46,H+.82,H+1.97)
        grid.box(m,'glass',x+.21,x+.97,4.34,4.38,H+1.13,H+1.78)


# The bank runs between the two platform vaults to a common landing.
N = -31.2
bank = Axis(grid.at(32,-22),grid.u)
spine = Axis(grid.at(74,-22),grid.u)
rails = [Axis(spine.at(-67*d,-8.5*d),d*spine.u) for d in (1,-1)]
cross = (10,29,46)
finish = PLATFORM | dict(tile=0xE8E9E8,wood=0x42464A,steel=0x999C9F,blue=0xC7C8C7)
colour = paint | dict(blue=0x245999,green=0x27847F,glass=0xBE493F,wood=0xE3A233)


def approach(m):
    returns(m,bank,H)
    flight(m,bank,38,H,N,2.55,True)
    parts = [s.box(-4,-2.55,11,2.55),s.box(8,-1.5,48,1.5)]
    holes = [[(-4,-2.55),(-4,2.55)]]
    for x in cross:
        parts.append(s.box(x-2,-3.2,x+2,3.2))
        for y in (-3.2,3.2):
            holes.append([(x-1.4,y),(x+1.4,y)])
    hall(m,spine,s.union_all(parts),N,holes,[(-3,-.12,47,.12)])
    if not m.detail:
        return
    # Independent small colour fields, with no figures or lettering.
    for start,end in zip(cross,cross[1:]):
        for d in (-1,1):
            for i in range(int((end-start-4.4)/.19)):
                x = start+2.2+i*.19
                for j in range(7):
                    mat = ('blue','glass','tile','green','wood','iron')[(i//3+2*(j//2)+i*j%3)%6]
                    z = N+.86+.19*j
                    panel(m,spine,mat,x+.18,x,d*1.38,z,z+.18)


def platforms(m):
    for d,a in zip((1,-1),rails):
        centres = sorted(67+d*x for x in cross)
        side_platform(m,a,N,[(x-1.4,x+1.4) for x in centres])
        if not m.detail:
            continue
        a.box(m,'wood',-7,134,2.3,2.79,N+.012,N+.016)
        a.box(m,'tile',-7,134,4.68,5.28,N+2.54,N+3.18)
        a.box(m,'iron',-7,134,4.66,4.7,N+2.55,N+2.62)
        for x in centres:
            for y in (x-1.49,x+1.49):
                a.box(m,'iron',y-.09,y+.09,5.09,5.32,N,N+2.55)
        for u,v in zip([-7]+[x+1.6 for x in centres],[x-1.6 for x in centres]+[134]):
            for z in np.arange(.17,2.54,.17):
                panel(m,a,'steel',v,u,5.28,N+z,N+z+.01)
            for x in np.arange(u+.2,v,.38):
                panel(m,a,'steel',x+.008,x,5.275,N+.17,N+2.54)


C = -25.3
central = Axis((-80,-41.8),(1,.153))
crails = [Axis(central.at(-67*d,-8.5*d),central.u*d) for d in (1,-1)]
cbank = Axis(central.at(92,0),-central.u)
links = (-49,-23,4,27,52)
cream = PLATFORM | dict(tile=0xE9E7DC,steel=0xB8B3A5,blue=0xA8A9A6,wood=0x386445)


def central_link(m):
    # The northward corridor turns west into the bank under Oxford Street.
    edge = [grid.at(18,y) for y in (-35,-29)]
    top = cbank.opening(0,2.55)
    deck = s.Polygon([*edge,central.at(100,3),*top,central.at(94,-6)])
    hall(m,Axis((0,0),(1,0)),deck,H,[edge,top],[])
    if m.detail:
        grid.box(m,'lamp',-9,17,-32.14,-31.86,H+3.08,H+3.16)
    flight(m,cbank,36,H,C,2.55,True)
    returns(m,cbank,H)
    parts = [s.box(50,-2.55,56,2.55)]
    holes = [[(56,-2.55),(56,2.55)]]
    for x in links:
        parts.append(s.box(x-2,-3.2,x+2,3.2))
        for y in (-3.2,3.2):
            holes.append([(x-1.4,y),(x+1.4,y)])
    hall(m,central,s.union_all(parts),C,holes,[(x-.12,-3,x+.12,3) for x in links])
    if m.detail:
        for x in links:
            for d in (-1,1):
                if x==52 and d==-1:
                    continue
                a = Axis(central.at(x,0),d*central.v)
                for i in range(27):
                    for j in range(8):
                        u = -2.95+i*.22
                        z = C+.72+j*.2
                        mat = ('blue','wood','green','glass','tile','iron')[(i//4+j//3+(i+j)%3)%6]
                        panel(m,a,mat,u+.21,u,1.88,z,z+.19)


def red_line(m):
    for a,d in zip(crails,(1,-1)):
        centres = sorted(67+d*x for x in links)
        side_platform(m,a,C,[(x-1.4,x+1.4) for x in centres])
        if not m.detail:
            continue
        for u,v in zip([-7]+[x+1.4 for x in centres],[x-1.4 for x in centres]+[134]):
            for h in (.24,.49,2.29):
                a.box(m,'wood',u,v,5.12,5.31,C+h,C+h+.095)
            for h in np.arange(.15,2.55,.15):
                panel(m,a,'steel',v,u,5.27,C+h,C+h+.008)
        for x in np.arange(-7,134,.25):
            p,q,r,t = [point(a.at(u,v),C+.007) for u,v in [(x,2.8),(x+.008,2.8),(x+.008,5.25),(x,5.25)]]
            m.add('iron',[[p,q,r],[p,r,t]])
        for y in np.arange(2.8,5.25,.25):
            a.box(m,'iron',-7,134,y,y+.008,C,C+.008)


# The two deep railway platforms diverge towards the east end.
E = -20.2
dean = Axis((-229.8,-91.5),(-.94,-.342))
west = Axis(dean.at(18.5,9),dean.v)
east = Axis((44.6,-89.7),(-15.7,-30.1))
erails = [Axis((-14,-105),(-1,-.092)),Axis((-229,-185),(1,.017))]
cuts = [[8,39,78,160,198],[30,63,142,178,208]]
porcelain = dict(tile=0xEFECE4,iron=0x23242A,stone=0xADA6A1,steel=0x93979B,
                 clear=0x94A6A9,black=0x030303,lamp=0xFFFFFA,blue=0x604B73)
slate = paint | dict(tile=0x45474D,steel=0x969594,green=0x22242C,blue=0x403554)


def dean_street(m):
    def box(mat,*args):
        dean.box(m,mat,*args)
    for x,u,y,v in [(0,25,-18,9),(0,15.95,9,24),(21.05,25,9,24)]:
        box('steel',x,u,y,v,.12,.5)
    box('iron',0,25,-18,24,7.82,8.08)
    box('tile',24.75,25,-18,24,-.2,8)
    for y in (-18,24):
        box('tile',0,25,y-.12,y+.12,-.2,8)
    for u,v in [(-18,-5),(5,24)]:
        box('tile',0,.25,u,v,-.2,8)
    box('iron',0,.28,-5,5,5.1,8)
    box('blue',-.18,.04,-5,5,4.74,5.12)
    # The first fifteen metres are open to the high ceiling of the hall.
    slope = (.5-E)/45.5
    west.stairs(m,0,45.5,1.65,.5,E,122,True)
    west.box(m,'iron',0,45.5,-2.55,2.55,.01,.22,.5-E)
    west.box(m,'tile',15,45.5,-2.55,2.55,3.7-15*slope,3.86-15*slope,30.5*slope)
    west.box(m,'tile',15,15.1,-2.55,2.55,3.7-15*slope,7.87)
    for d in (-1,1):
        y = d*2.55
        west.box(m,'tile',0,45.5,y-.09,y+.09,.12,3.7,.5-E)
        west.box(m,'tile',0,15,y-.09,y+.09,.36-15*slope,7.87)
        west.box(m,'steel',0,45.5,*sorted([d*1.65,y]),.2,1.33,.5-E)
    returns(m,west,.5)
    if not m.detail:
        return
    for x in np.arange(0,15,1.8):
        west.box(m,'steel',x,x+.23,-2.6,2.6,6.62,7.8)
        west.box(m,'lamp',x+.24,x+.36,-2.5,2.5,7.02,7.12)
        for y in np.arange(-2.2,2.3,.74):
            west.box(m,'iron',x+.42,x+1.56,y-.29,y+.29,7.17,7.78)
            west.box(m,'steel',x+.48,x+1.45,y-.22,y+.22,7.1,7.2)
    for x in np.arange(15,44,1.6):
        west.box(m,'lamp',x,x+1.5,-.15,.15,3.56-x*slope,3.64-x*slope,1.5*slope)
    for u,v in [(-18,-5),(5,24)]:
        for y in np.arange(u+.1,v,.29):
            box('iron',-.13,.02,y,y+.096,0,8.07)
    for x in np.arange(1,25,2.25):
        box('steel',x,x+.28,-18,24,7.1,7.83)
        box('lamp',x+.33,x+.5,-5,5,7.66,7.78)
        for y in np.arange(-5,5,.82):
            box('iron',x+.61,x+1.6,y,y+.62,7.57,7.8)
            box('steel',x+.75,x+1.48,y+.1,y+.51,7.52,7.61)
    # Round service ducts clustered between the exposed concrete beams.
    for x in np.arange(14.95,21,2.25):
        for y in np.arange(-6,8,.8):
            for v,r in [(.73,.25),(1.34,.21),(1.83,.15)]:
                ring = [point(dean.at(x+v+r*np.cos(t),y+r*np.sin(t)),6.96)
                        for t in np.linspace(0,2*np.pi,11)]
                middle = point(dean.at(x+v,y),6.96)
                for a,b in zip(ring,ring[1:]):
                    c,d = np.array([a,b])+[0,.75,0]
                    m.add('steel',[[a,b,d],[a,d,c]])
                    m.add('wood',[middle,b,a])
    for y in np.arange(-4,5,1.6):
        box('steel',8,9.5,y-.13,y+.13,.5,1.48)
        box('iron',8,9.5,y-.14,y+.14,1.48,1.56)
    for y in (-5,5):
        box('iron',0,1.45,y-.14,y+.14,0,5.2)
        box('lamp',.1,1.4,y-.16,y+.16,5.16,5.23)


def elizabeth_link(m):
    # Join the two banks and the cross passages in one floor.
    holes = []
    parts = []
    for rail,doors in zip(erails,cuts):
        for x in doors:
            edge = [rail.at(x+v,8) for v in (-2,2)]
            holes.append(edge)
            dest = rail.at(x,8)
            parts.append(s.Polygon([*edge,dest+[2,-148-dest[1]],dest+[-2,-148-dest[1]]]).convex_hull)
    parts.append(s.box(-222,-154,5,-146))
    for a,length,h,bend in [(west,45.5,.5,(-220,-150)),(east,34,H,(4,-150))]:
        edge = a.opening(length,2.55)
        holes.append(edge)
        parts.append(s.Polygon([*edge,*a.opening(length+6,2.55)]).convex_hull)
        parts.append(s.LineString([a.at(length+3,0),bend]).buffer(2.35,cap_style='flat'))
    world = Axis((0,0),(1,0))
    hall(m,world,s.union_all(parts),E,holes,[(-220,-150.2,4,-149.8)])
    if m.detail:
        for section in s.get_parts(s.union_all(parts).boundary):
            for p,q in zip(section.coords,list(section.coords)[1:]):
                if p[1]!=q[1] or p[1] not in (-146,-154):
                    continue
                d = 1 if p[1]==-146 else -1
                profile = [(p[1]-d*(1.3-1.18*np.cos(t)),1.98+1.19*np.sin(t))
                           for t in np.linspace(0,np.pi/2,9)]
                u,v = sorted([p[0],q[0]])
                lining(m,world,E,u,v,profile[::-d],'tile')
                for x in np.arange(u+.5,v-.02,1.15):
                    lining(m,world,E,x,x+.016,[(y-.01*d,z-.012) for y,z in profile[::-d]],'steel')
    top = [grid.at(32,y) for y in (-17.4,-12.3)]
    turn = east.opening(0,2.55)
    deck = s.Polygon([*top,*east.opening(-6,2.55),*turn]).convex_hull
    hall(m,world,deck,H,[top,turn],[])
    flight(m,east,34,H,E,2.55,True)
    returns(m,east,H)
    if m.detail:
        for rail,doors in zip(erails,cuts):
            for x in doors:
                p = rail.at(x,8)
                world.box(m,'lamp',p[0]-.12,p[0]+.12,*sorted([p[1],-148]),E+3.08,E+3.16)


def elizabeth(m,a,doors):
    def box(mat,x,u,y,v,z,h):
        a.box(m,mat,x,u,y,v,E+z,E+h)
    bore = [(-1.91,-1.35),*[(-1.91*np.cos(t),.48+1.91*np.sin(t))
            for t in np.linspace(0,np.pi,21 if m.detail else 11)],(1.91,-1.35)]
    curve = [(3.35+4.65*np.sin(t),.82+3.65*np.cos(t)) for t in np.linspace(0,np.pi/2,19 if m.detail else 6)]
    arch = [(-2,-1.35),(-2,4.47),*curve]
    end = s.Polygon([*arch,(8,-1.35)]).difference(s.Polygon(bore))
    for x,t in [(0,-25),(216,241)]:
        lining(m,a,E,*sorted((x,t)),bore,'iron')
        for tri in s.get_parts(s.constrained_delaunay_triangles(end)):
            ring = np.array(s.geometry.polygon.orient(tri).exterior.coords)[:3]
            m.add('steel',[point(a.at(x,y),E+h) for y,h in (ring if x==0 else ring[::-1])])
        for u,v in zip(bore,bore[1:]+bore[:1]):
            p,q = [point(a.at(t,y),E+h) for y,h in (u,v)]
            m.add('cap',[point(a.at(t,0),E),q,p] if t<0 else [point(a.at(t,0),E),p,q])
    box('iron',-25,241,-2,2,-1.56,-1.35)
    box('iron',0,216,2,8,-1.56,-1.35)
    box('stone',0,216,1.55,8,-1.35,0)
    for y in (-.75,.75):
        box('steel',-25,241,y-.035,y+.035,-1.16,-.98)
    box('clear' if m.detail else 'steel',0,216,1.65,1.7,0,2.55)
    box('iron',0,216,1.61,1.88,2.54,4.47)
    box('iron',0,216,1.62,1.82,0,.18)
    # The arch flattens above each side opening.
    for u,v in zip([0]+[x+2 for x in doors],[x-2 for x in doors]+[216]):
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
    box('iron',0,216,-2,-1.95,-1.35,3.1)
    box('lamp',0,216,1.9,2.84,4.22,4.36)
    box('steel',0,216,1.7,1.91,2.64,2.78)
    box('blue',0,216,1.7,1.74,1.15,1.19)
    for x in np.arange(0,216,1.5):
        box('iron',x,x+.07,1.62,1.8,.15,2.56)
        box('steel',x,x+.016,1.82,7.96,0,.004)
    for x in np.arange(0,216,6):
        box('iron',x,x+.2,1.6,1.91,0,2.65)
        box('lamp',x+.2,x+2.95,1.81,1.9,2.35,2.45)
    for y in np.arange(2,8,1.5):
        box('steel',0,216,y,y+.015,0,.005)


def tracks():
    for p,a in zip(('A','B'),erails):
        def pos(x):
            return [*(a.at(x,0)+ORIGIN).round(3),round(LEVEL+E-.98,3)]
        yield dict(station='Tottenham Court Road',line='Elizabeth',platform=p,
                   direction='eastbound' if p=='A' else 'westbound',
                   points=[pos(x) for x in (241,216,0,-25)],stop=pos(108),doors='right')


    for p,a in enumerate(crails,1):
        def pos(x):
            return [*(a.at(x,0)+ORIGIN).round(3),round(LEVEL+C-.98,3)]
        yield dict(station='Tottenham Court Road',line='Central',platform=p,
                   direction='westbound' if p==1 else 'eastbound',
                   points=[pos(x) for x in (159,134,0,-32)],stop=pos(67),doors='right')


    for p,a in enumerate(rails,3):
        def xyz(x):
            return [*(a.at(x,0)+ORIGIN).round(3),round(LEVEL+N-.98,3)]
        order = (159,134,0,-32)
        yield dict(station='Tottenham Court Road',line='Northern',platform=p,
                   direction='northbound' if p==3 else 'southbound',
                   points=[xyz(x) for x in order],stop=xyz(67),doors='right')


if __name__ == '__main__':
    (ROOT/'tracks.json').write_text(json.dumps(list(tracks()),indent=2)+'\n')
    for name,build,colours in zip(names,[pavilions,ticket,approach,platforms,central_link,red_line,
                                  dean_street,elizabeth_link,lambda m: elizabeth(m,erails[0],cuts[0]),
                                  lambda m: elizabeth(m,erails[1],cuts[1])],
                                 [paint,paint,colour,finish,colour,cream,slate,paint | dict(blue=0xD2CFC7,tile=0xE8E5DE),porcelain,porcelain]):
        for detail in (True,False):
            m = Tube(colours,detail,0)
            if build is pavilions and detail:
                m.materials['clear'] = (0xA9BFBD,0,.08)
                m.tris['clear'] = []
            build(m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
