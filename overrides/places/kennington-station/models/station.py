"""Kennington. Local x follows the tracks northeast and y points northwest."""
import json
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, PLATFORM, Tube, gates, lift_front, panel, passage, point, side_platform, spiral_shaft, surface, wall

ROOT = Path(__file__).parent
ORIGIN = (531600,178300)
LEVEL = 3.57
H = -11.2
grid = Axis((0,0),(.5,np.sqrt(.75)))
at = grid.at
shaft = Axis(at(3.6,-30.2),grid.u)
outline = np.array([(46.65,-15.95),at(5.7,-48.3),at(5.7,-35.45),(30.15,-18.67),
                    (25.07,-15.56),(24.27,-17.02),(14.45,-11.1),(13.74,-6.94),
                    (18.49,1.08),(22.71,-1.53),(24.27,-2.44),(31.69,-6.96),(35.77,-9.4)])
hall = s.Polygon(outline)
front = Axis((outline[6]+outline[7])/2,outline[6]-outline[7])
cut = np.array(hall.buffer(-.2,join_style='mitre').exterior.coords)[:-1]
paint = dict(tile=0xEEE5D4,stone=0xAA5037,iron=0x282B2F,green=0xDAA928,
             steel=0x969F9F,blue=0x162452,wood=0x64372A,lamp=0xFFFFFB)
# Track offset, platform side in the plan, edge ODN, northern branch.
tracks = {1:(16.8,-1,-13.1,'Charing Cross'),2:(-16.5,1,-15.4,'Charing Cross'),
          3:(2.8,1,-12.9,'Bank'),4:(-2.5,-1,-15.6,'Bank')}
# Centre of each interchange, floor, length of the flights and cross passage positions.
pairs = [(9.8,-13-LEVEL,10,(-72,-49,-27,-13,19)),
         (-9.5,-15.5-LEVEL,14,(-72,-49,-30,-17,23))]


def dome(m):
    centre = at(3.6,-27.5)
    count = 48 if m.detail else 16
    def ring(r,z):
        return [point(centre+r*np.array([np.cos(t),np.sin(t)]),z)
                for t in np.arange(count)*2*np.pi/count]
    def band(a,b,mat):
        for i in range(count):
            m.add(mat,[[a[i-1],a[i],b[i]],[a[i-1],b[i],b[i-1]]])
    profile = [(4,4.45),(4,5.6),(4.24,5.6),(4.24,5.82),(4,5.82)]
    profile += [(4*np.cos(t),5.82+5.28*np.sin(t)) for t in np.linspace(0,1.36,13 if m.detail else 5)[1:]]
    profile += [(.85,11.16),(.85,11.42),(.68,11.42),(.68,12.35),(.87,12.35),(.87,12.53),(.57,13),(.14,13.23)]
    for i,(a,b) in enumerate(zip(profile,profile[1:])):
        band(ring(*a),ring(*b),'tile' if i==0 else 'iron' if i in (2,len(profile)-6) else 'steel')
    last = ring(*profile[-1])
    for i in range(count):
        m.add('steel',[last[i-1],last[i],point(centre,13.3)])
    if m.detail:
        for i in range(0,count,2):
            angle = i*2*np.pi/count
            u = np.array([np.cos(angle),np.sin(angle)])
            for (r,z),(R,Z) in zip(profile[4:16],profile[5:17]):
                m.beam('iron',point(centre+r*u,z),point(centre+R*u,Z),.045,.045,point([-u[1],u[0]],0))
            if i%4==0:
                Axis(centre,u).box(m,'tile',.66,.78,-.055,.055,11.4,12.36)


def building(m):
    void = s.Polygon([shaft.at(x,y) for x,y in [(-3.4,-3.4),(3.4,-3.4),(3.4,3.4),(-3.4,3.4)]])
    surface(m,hall.difference(void),0,'steel')
    surface(m,hall,3.95,'tile',True)
    m.prism('stone',outline,3.95,4.48,'iron')
    dome(m)
    for i,a in enumerate(outline):
        if i==6:
            continue
        b = outline[(i+1)%len(outline)]
        wall(m,a,b,0,3.95,'stone',False)
        if m.detail:
            edge = Axis(a,b-a)
            size = np.linalg.norm(b-a)
            for h,k,mat in [(0,.76,'iron'),(.76,.91,'tile'),(2.86,3.04,'tile'),
                            (3.52,3.74,'tile'),(4.19,4.31,'iron'),(4.32,4.46,'tile')]:
                edge.box(m,mat,0,size,.085,.18,h,k)
            for z in np.arange(1,3.52,.12):
                panel(m,edge,'wood',0,size,.098,z,z+.009)
            for z in np.arange(.2,3.92,.21):
                panel(m,edge,'steel',0,size,-.1,z,z+.012)
            panel(m,edge,'tile',0,size,-.096,0,3.94)
            panel(m,edge,'blue',0,size,-.11,.8,.94)
    for side in (-1,1):
        front.box(m,'tile',side*1.63,side*2.17,-.18,.17,0,4.4)
    front.box(m,'tile',-2.12,2.12,-.18,.17,3.15,5.4)
    front.box(m,'blue',-3.09,3.09,-1.29,.2,3.14,3.49)
    front.box(m,'steel',-2.1,2.1,-.25,.3,-.16,0)
    gates(m,Axis(at(3.6,-25),-grid.v),0,.13)
    if not m.detail:
        return
    for x in (-1.6,1.6):
        front.box(m,'green',x-.065,x+.065,-.23,.19,0,3.15)
    front.box(m,'lamp',-1.56,1.56,-.9,-.7,3.05,3.14)
    for i in (5,7,10,11,12):
        a,b = outline[i],outline[(i+1)%len(outline)]
        face = Axis(a,b-a)
        size = np.linalg.norm(b-a)
        for x in np.arange(.28,size-.45,3.1):
            face.box(m,'tile',x,x+.29,.1,.2,.78,3.62)
        if size>4:
            face.box(m,'tile',size-2.6,size-.8,.1,.19,1,2.53)
            face.box(m,'iron',size-2.51,size-.89,.18,.2,1.08,2.45)
            face.box(m,'steel',size-2.46,size-.94,.2,.21,1.14,2.4)
    bay = Axis(outline[7],outline[8]-outline[7])
    for x in np.arange(3.5,8.45,.83):
        bay.box(m,'wood',x,x+.81,.19,.245,.76,2.7)
        bay.box(m,'steel',x+.05,x+.76,.24,.26,.85,2.62)
    for j in range(24):
        def arch(k,r):
            t = np.pi*k/24
            return point(bay.at(5.95+r*np.cos(t),.27),2.65+.68*np.sin(t))
        left,right = arch(j,2.51),arch(j+1,2.51)
        centre = point(bay.at(5.95,.27),2.64)
        m.add('steel',[[centre,right,left]])
        m.beam('wood',left,right,.084,.07,point(bay.v,0))
    for i in (5,7):
        edge = Axis(outline[i],outline[i+1]-outline[i])
        size = np.linalg.norm(outline[i+1]-outline[i])
        edge.box(m,'tile',0,size,.12,.22,3.74,3.85)
        for x in np.arange(.2,size-.1,.4):
            edge.box(m,'tile',x,x+.14,.18,.28,3.42,3.6)
    bay.box(m,'tile',1.75,3.32,.14,.28,.04,3.01)
    bay.box(m,'wood',1.94,3.13,.28,.32,.03,2.61)
    bay.box(m,'tile',.18,1.58,.21,.24,.94,2.27)
    bay.box(m,'steel',.25,1.51,.24,.26,1.01,2.2)
    flank = Axis(outline[5],outline[6]-outline[5])
    for x in (1,3.96,7.1):
        flank.box(m,'iron',x,x+1.57,.18,.24,1.21,2.74)
        for z in np.arange(1.3,2.72,.12):
            flank.box(m,'wood',x,x+1.57,.24,.27,z,z+.04)
    for x in np.arange(-.7,9,.62):
        grid.box(m,'iron',x,x+.008,-25,-18,0,.004)
    for y in np.arange(-25,-18,.62):
        grid.box(m,'iron',-.7,9,y,y+.008,0,.004)
    for x in (1.2,5.8,8):
        grid.box(m,'lamp',x,x+.16,-26,-17,3.81,3.94)


def staircase(m):
    spiral_shaft(m,shaft,H)
    grid.box(m,'tile',7,9.6,-27.2,-26.8,0,3.94)
    for h in (0,H):
        lift_front(m,Axis(at(8.35,-26.8),-grid.u),h)
        lift_front(m,Axis(at(9.6,-24.45),-grid.v),h)
    if m.detail:
        for z in np.arange(H+.32,3.8,.35):
            for x in (-3.31,3.31):
                panel(m,Axis(shaft.o,grid.v),'steel',-3.36,3.36,x,z,z+.015)


def concourse(m):
    # This bridge clears the crowns of both northbound tunnels.
    shape = s.box(.2,-26.8,9.6,-22).union(s.box(1.3,-23,4.7,11.5))
    holes = [[(.65,-26.8),(2.65,-26.8)]]
    for y,h,run,links in pairs:
        shape = shape.union(s.box(-1,y-1.7,7,y+1.7))
        for x,sign in [(-1,-1),(7,1)]:
            holes.append([(x,y-1.4),(x,y+1.4)])
            stair = Axis(at(x,y),sign*grid.u)
            stair.stairs(m,0,run,1.4,H,h,round((H-h)/.18))
            stair.box(m,'iron',-.08,.01,-1.4,1.4,H-.23,H)
            for v in (-1.4,1.4):
                stair.box(m,'tile',0,run,v-.07,v+.07,H-.32,H+3.2,H-h)
            stair.box(m,'tile',0,run,-1.4,1.4,H+3.2,H+3.35,H-h)
            for d,z in [(0,H),(run,h)]:
                stair.box(m,'tile',d-.08,d+.08,-1.4,1.4,z+3.202,z+3.29)
            if m.detail:
                stair.box(m,'lamp',0,run,-.1,.1,H+3.08,H+3.19,H-h)
    passage(m,grid,shape,holes,H)
    if m.detail:
        grid.box(m,'lamp',2.85,3.14,-25,11,H+3.09,H+3.19)


def trim(m,rail,h,openings):
    backing = Axis(rail.at(0,5.2),rail.u)
    start = -7
    for a,b in sorted(openings)+[(134,134)]:
        for z in (.42,2.32):
            panel(m,backing,'blue',start,a,-.04,h+z,h+z+.085)
        panel(m,backing,'wood',start,a,-.04,h+.01,h+.4)
        for x in np.arange(start+.12,a-.13,2.15):
            panel(m,backing,'blue',x,x+.074,-.05,h+.42,h+2.4)
        start = b
    # Wall-mounted clocks face along the platform.
    for x in (36,108):
        rail.box(m,'iron',x-.06,x+.06,4.05,5.25,h+3.07,h+3.15)
        for side in (-1,1):
            def face(t,r,depth):
                return point(rail.at(x+side*depth,4.04+r*np.cos(t)),h+2.91+r*np.sin(t))
            for i in range(36):
                left,right = i*np.pi/18,(i+1)*np.pi/18
                for r,d,mat in [(.35,.07,'iron'),(.302,.075,'tile')]:
                    tri = [face(0,0,d),face(left,r,d),face(right,r,d)]
                    m.add(mat,tri if side>0 else tri[::-1])
                if i%3==0:
                    m.beam('iron',face(left,.246,.084),face(left,.287,.084),.016,.012,point(rail.u,0))
            for t,r in [(.6,.22),(2.6,.16)]:
                m.beam('iron',face(t,0,.088),face(t,r,.088),.025,.015,point(rail.u,0))


def platforms(m,pair):
    y,h,run,links = pairs[pair]
    for p in (pair+1,pair+3):
        offset,sign,z,branch = tracks[p]
        start = -95 if sign>0 else 39
        rail = Axis(at(start,offset),sign*grid.u)
        openings = [((x-start)*sign-1.4,(x-start)*sign+1.4) for x in links]
        side_platform(m,rail,z-LEVEL,openings)
        # Back the joint between the separately rounded end cap and track bed.
        for d in (-32,159):
            rail.box(m,'iron',d-.04,d+.04,-1.93,1.93,z-LEVEL-1.5,z-LEVEL-1.351)
        if m.detail:
            trim(m,rail,z-LEVEL,openings)
    for i,x in enumerate(links):
        # The two branch levels differ by 20 cm. Split it into two low thresholds.
        for z,k,mat in [(h-.24,h,'steel'),(h+3.2,h+3.41,'tile')]:
            grid.box(m,mat,x-1.4,x+1.4,y-1.7,y+1.7,z,k)
        for side in (-1,1):
            a = x+side*1.4
            if i<3 or (i==3 and side<0) or (i==4 and side>0):
                grid.box(m,'tile',a-.065,a+.065,y-1.71,y+1.71,h-.15,h+3.3)
            else:
                b = x+side*2
                for v in (-1,1):
                    grid.box(m,'tile',a-.08,a+.08,y+v*1.33,y+v*1.74,h-.16,h+3.31)
                grid.box(m,'steel',a,b,y-1.4,y+1.4,h-.22,h)
                grid.box(m,'tile',a,b,y-1.4,y+1.4,h+3.2,h+3.39)
                for v in (-1.4,1.4):
                    grid.box(m,'tile',a,b,y+v-.07,y+v+.07,h-.25,h+3.3)
                grid.box(m,'tile',a-.07,a+.07,y-1.7,y+1.7,h+3.2,h+3.38)
        for v in (-1.7,1.7):
            grid.box(m,'iron',x-1.4,x+1.4,y+v-.07,y+v+.07,h-.19,h-.001)
            grid.box(m,'tile',x-1.4,x+1.4,y+v-.07,y+v+.07,h+3.1,h+3.32)
        if m.detail:
            grid.box(m,'lamp',x-.12,x+.12,y-1.5,y+1.5,h+3.03,h+3.09)


def write_tracks():
    rows = []
    for p,(y,side,z,branch) in tracks.items():
        def xyz(x):
            e,n = at(x,y)+ORIGIN
            return [round(e,3),round(n,3),round(z-.98,3)]
        north = p in (1,3)
        ends = [-127,-95,39,64] if side>0 else [-120,-95,39,71]
        rows.append(dict(station='Kennington',line='Northern',platform=p,branch=branch,
                         direction='northbound' if north else 'southbound',
                         points=[xyz(x) for x in (ends if north else ends[::-1])],
                         stop=xyz(-28),doors='right' if p<=2 else 'left',
                         loop={1:'from platform 2',2:'to platform 1'}.get(p),
                         estimates=['straightened centre line','rail offset','train midpoint','tunnel ends']))
    (ROOT/'tracks.json').write_text(json.dumps(rows,indent=2)+'\n')


if __name__ == '__main__':
    write_tracks()
    for detail in (True,False):
        for name,build in [('station',building),('spiral',staircase),('passage',concourse),
                           ('northbound',lambda m: platforms(m,0)),('southbound',lambda m: platforms(m,1))]:
            m = Tube(dict(PLATFORM,blue=0x204C3E) if name.endswith('bound') else paint,detail,H)
            build(m)
            m.save(ROOT/(name+('.glb' if detail else '-far.glb')),asset_extras={'underground':True})
