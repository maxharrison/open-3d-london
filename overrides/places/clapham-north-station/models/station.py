"""Clapham North. Plan coordinates are east and north from BNG 530000, 175700."""
from pathlib import Path

import numpy as np
import shapely as s

from tube import Axis, Tube, PLATFORM, escalators, gates, last_stairs, panel, platform, point, room, write_tracks

ORIGIN = (530000,175700)
LEVEL = 14.35
L, P = -11.69, -15.65
COLOURS = dict(tile=0xEAE7DB, stone=0x999697, iron=0x25252A, green=0x384647,
               steel=0xACACAA, blue=0x242646, wood=0x814B35, lamp=0xFFFFF8)
# Way 166971697, starting at the west end of the doorway and going clockwise.
outline = np.array([(28.856,-20.704),(32.946,-23.549),(31.683,-25.25),(32.796,-53.864),
                    (22.173,-54.035),(23.259,-43.225),(23.365,-42.198),(21.832,-37.13),
                    (19.909,-34.764),(19.18,-31.801),(20.013,-27.974),(19.102,-24.926),
                    (27.553,-22.173)])
front = Axis(outline[:2].mean(0),outline[1]-outline[0])
es = Axis((25.85,-36.8),(-10.66,26.72))
run = 20.75
length = np.hypot(10.66,26.72)
# Hide terrain under the ground-floor hall. Keep 20 cm of pavement across the door.
cut = np.array(s.Polygon(outline).buffer(-.08,join_style='mitre').exterior.coords)[:-1]
for corner in cut:
    if abs((corner-front.o) @ front.v)<.09:
        corner -= .12*front.v


class NorthTrack(Axis):
    """The mapped bearing eases left toward Stockwell after the two stop nodes."""
    joints = (60,70,80,90,100,110,120,127)

    def at(self, x, y):
        if x<=60:
            return super().at(x,y)
        angle = min(x-60,74)/540
        along = 60+(540-y)*np.sin(angle)
        across = y+(540-y)*(1-np.cos(angle))
        run = max(0,x-134)
        return super().at(along+run*np.cos(angle),across+run*np.sin(angle))

    def box(self, m, mat, a, b, c, d, lo, hi, drop=0):
        for joint in (*self.joints,134):
            if a<joint<b:
                super().box(m,mat,a,joint,c,d,lo,hi)
                a = joint
        super().box(m,mat,a,b,c,d,lo,hi,drop)


rail = NorthTrack((15.192,2.982),(33.706,65.199))
lower = [es.opening(length,2.55)[::-1], [rail.at(-7.5,-7.5)], rail.opening(-7,1.43),
         [rail.at(-12,1.43)], [rail.at(-14.5,-2)]]


def slab(m, shape, h, material, down=False):
    for tri in s.get_parts(s.constrained_delaunay_triangles(shape)):
        p = np.asarray(s.geometry.polygon.orient(tri).exterior.coords)[:3]
        m.add(material,[point(q,h) for q in (p[::-1] if down else p)])


def frontage(m):
    # The pale parapet wraps the chamfered corner. The service wing has a lower roof.
    for i,a in enumerate(outline):
        b = outline[(i+1)%len(outline)]
        if i==2:
            join = a+(b-a)*.33
            facade(m,join,b,False,False)
            b = join
        facade(m,a,b,i in (0,1,2,11,12),i==0)
    front.box(m,'iron',-2.1,2.1,-.18,.22,3.32,3.62)
    front.box(m,'blue',-2.66,2.66,0,1.05,3.49,3.91)
    if m.detail:
        front.box(m,'iron',-2.74,2.74,-.05,1.13,3.91,4)
        for y in [-1,1]:
            front.box(m,'iron',y*1.83,y*1.96,-.23,.23,0,3.52)
            for j in range(5):
                front.box(m,'steel',y*(1.97+j*.068),y*(2+j*.068),-.1,.15,.04,3.43)
    shape = s.Polygon(outline)
    m.prism('green',outline,4.62,4.94)
    slab(m,shape,4.62,'tile',True)
    # The roof sits behind the parapet, with a small plant enclosure at the rear.
    for x,y in [(26,-48),(27,-43)]:
        plant = Axis((x,y),(1,0))
        plant.box(m,'steel',-1.2,1.2,-1,1,4.94,5.48)
        if m.detail:
            for j in range(9):
                plant.box(m,'iron',-1,1,-.79+j*.19,-.72+j*.19,5.48,5.51)


def facade(m, a, b, public, door):
    axis = Axis(a,b-a)
    size = np.linalg.norm(b-a)
    box = lambda *args: axis.box(m,*args)
    spans = [(0,size/2-1.89),(size/2+1.89,size)] if door else [(0,size)]
    for start,end in spans:
        box('stone' if public else 'wood',start,end,-.14,.12,-1.1,3.62)
        box('tile',start,end,-.16,-.14,0,3.62)
        box('iron',start,end,.12,.15,-.1,.24)
        if m.detail:
            for z in (.13,2.87):
                box('green',start,end,-.19,-.16,z,z+.09)
            for z in np.arange(.39,2.87,.21):
                panel(m,axis,'steel',start,end,-.17,z,z+.009)
            for x in np.arange(start+.42,end,.42):
                panel(m,axis,'steel',x-.005,x+.005,-.17,.21,2.87)
        if m.detail:
            for z in [.84,1.77,2.7]:
                panel(m,axis,'green',start,end,.125,z,z+.022)
            for x in np.arange(start+1.18,end,1.18):
                panel(m,axis,'green',x-.012,x+.012,.125,.23,3.62)
            if not public:
                for x in np.arange(start+1.3,end-1.1,2.7):
                    box('iron',x-.83,x+.83,.12,.17,2.32,3.58)
                    for u in [-.52,0,.52]:
                        box('green',x+u-.225,x+u+.225,.17,.19,2.39,3.49)
    top = 7.22 if public else 5.08
    box('tile' if public else 'wood',0,size,-.16,.12,3.6,top)
    box('iron',-.035,size+.035,-.2,.17,top,top+.17)
    if public:
        box('blue',-.06,size+.06,.12,.31,3.52,3.94)
        box('iron',-.06,size+.06,.09,.34,3.94,4.03)
        if m.detail:
            for z in np.arange(4.09,7.17,.165):
                panel(m,axis,'stone',0,size,.131,z,z+.014)
            for x in np.arange(.34,size,.34):
                panel(m,axis,'stone',x-.009,x+.009,.131,4.03,7.19)
            for x in np.arange(0,size-.18,.36):
                panel(m,axis,'stone',x,x+.18,.14,6.89,7.08)
            box('green',0,size,.13,.18,6.8,6.87)
            if size>6:
                for x in (size*.31,size*.58):
                    box('iron',x-.73,x+.73,.12,.19,.86,2.27)
                    box('tile',x-.67,x+.67,.19,.21,.94,2.19)


def hall(m):
    # Leave a well in the hall floor where the escalator shaft passes under it.
    well = [*es.opening(0,2.55),*es.opening(5.85,2.55)[::-1]]
    floor = s.Polygon(outline,[well])
    slab(m,floor,0,'steel')
    if m.detail:
        for i in range(2):
            for d in np.arange(floor.bounds[i]+.8,floor.bounds[i+2],.8):
                line = s.LineString([(d,-56),(d,-20)] if i==0 else [(18,d),(34,d)])
                for segment in s.get_parts(floor.intersection(line)):
                    a,b = np.asarray(segment.coords)[[0,-1]]
                    v = np.array([.007,0]) if i==0 else np.array([0,.007])
                    slab(m,s.Polygon([a-v,b-v,b+v,a+v]),.003,'stone')
    # The sloping base extends beneath the machinery and laps the floor on all sides.
    es.box(m,'iron',-.1,run+.3,-2.67,2.67,-.64,-.44,-(run+.4)*L/run)
    escalators(m,es,run,0,L,65)
    room(m,[es.opening(run,2.55)[::-1],es.opening(length,2.55)],L)
    if m.detail:
        es.box(m,'lamp',run+.3,length-.3,-.16,.16,L+3.09,L+3.19)
    # The head of the shaft forms a ticket machine enclosure in the hall.
    es.box(m,'tile',0,5.92,-2.62,2.62,3.39,3.61)
    es.box(m,'stone',5.81,5.93,-2.62,2.62,-.1,3.43)
    for side in (-1,1):
        es.box(m,'stone',0,5.93,side*2.55,side*2.62,-.12,3.44)
    gates(m,es,0,.14)
    if m.detail:
        for side in (-1,1):
            es.box(m,'blue',0,5.95,side*2.63,side*2.66,3.11,3.41)
        for z in (.25,2.81,3.13):
            es.box(m,'green',5.93,5.96,-2.65,2.65,z,z+.07)
        for y in (-1.62,0,1.62):
            es.box(m,'blue',5.96,6.02,y-.63,y+.63,.75,2.43)
            es.box(m,'tile',6.02,6.04,y-.57,y+.57,.83,2.23)
        # Separate the paid side from the way round to the gates.
        for side in (-1,1):
            for x in np.arange(-3,0,.4):
                es.box(m,'steel',x,x+.04,side*2.38,side*2.44,0,.97)
            es.box(m,'green',-3,0,side*2.36,side*2.46,.91,1)
        for x in (-9,-5,0,5,9):
            es.box(m,'lamp',x,x+.21,-3.25,2.3,4.51,4.61)
        for x in [1,2.35,3.7]:
            es.box(m,'blue',x,x+1.13,-3.17,-2.65,0,1.83)
            es.box(m,'steel',x+.08,x+1.05,-3.21,-3.17,.28,1.73)
            es.box(m,'iron',x+.22,x+.91,-3.23,-3.21,1.04,1.54)
        es.box(m,'blue',-.09,.05,-2.58,2.58,3.15,3.48)
    room(m,lower,L)
    core = Axis((13,-7),rail.u)
    core.box(m,'tile',-1,1,-.65,.65,L,L+3.2)
    core.box(m,'green',-1.02,1.02,-.67,.67,L+.9,L+1.12)
    last_stairs(m,rail,L,P,20,1.43)
    if m.detail:
        rail.box(m,'iron',-7,0,-.045,.045,L+.89,L+.97,L-P)
        for x in range(-7,1):
            z = L-(x+7)*(L-P)/7
            rail.box(m,'iron',x-.03,x+.03,-.03,.03,z-.2,z+.91)
        for y in (-1.43,1.43):
            for x in np.arange(-6.9,0,.22):
                z = L-(x+7)*(L-P)/7
                rail.box(m,'iron',x,x+.028,y-.017,y+.017,z-.18,z+.95)
            rail.box(m,'iron',-7,0,y-.06,y+.06,L+.94,L+1,L-P)
            rail.box(m,'iron',.9,1.01,y-.055,y+.055,P,P+2.97)
        rail.box(m,'iron',.88,1.04,-1.47,1.47,P+2.44,P+2.99)
        for y in (-.69,.69):
            rail.box(m,'tile',.86,1.06,y-.64,y+.64,P+2.49,P+2.87)


if __name__ == '__main__':
    folder = Path(__file__).parent
    write_tracks(folder/'tracks.json','Clapham North',ORIGIN,LEVEL,rail,P)
    for detail in (True,False):
        suffix = '.glb' if detail else '-far.glb'
        m = Tube(COLOURS,detail,P)
        frontage(m)
        hall(m)
        m.save(folder/('station'+suffix),asset_extras={'underground':True})
        m = Tube(PLATFORM,detail,P)
        platform(m,rail,P,1.43,vents=(42,70))
        m.save(folder/('platform'+suffix),asset_extras={'underground':True})
