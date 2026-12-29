"""Battersea terminus. Coordinates run along the island towards Nine Elms."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis, lift_front, point, surface, wall
from tube_extension import Island, GRID, bank, barrier, bench

ROOT = Path(__file__).parent
L,H,P = 4.6,-7.7,-13.5
site = Island(ROOT,'Battersea Power Station',(529043,177255),(.764,.645),L,P,80,5.65,5.8)
host = {'way/925859532':9}
photos = [110292284,176297240,110292263,110292265,176297215]
east = s.box(60,-19,63.6,-7)
west = s.Polygon([(-72,-11.8),(-62,-17.8),(-59,-17.8),(-59,-7),(-72,-7)])
front = Axis((-72,-11.8),(10,-6))
site.exits = [[(63.6,-17.8),(63.6,-9.8)]]
site.exits += [[front.at(x,0),front.at(x+4.9,0)] for x in (.6,6)]
upper = [Axis((60,-14),(-1,0)),Axis((-59,-14),(1,0))]
site.cuts = [a.union(s.box(*b)).buffer(-.035,join_style='mitre') for a,b in
             [(east,(40,-17.8,60,-10.2)),(west,(-59,-17.8,-39,-10.2))]]
def room(area):
    return dict(area=[site.grid.at(*v).round(3).tolist() for v in area.exterior.coords[:-1]],height=5.1)
site.rooms = [room(west.union(s.box(-59,-17.8,-49,-10.2)).buffer(.22,join_style='mitre'))]
for x in (.6,6):
    site.rooms.append(room(s.Polygon([front.at(u,v) for u,v in
                           [(x,.5),(x,-1),(x+4.9,-1),(x+4.9,.5)]])))
site.wells = [s.box(14,-1.9,25.7,1.9),s.box(-25.7,-1.9,-14,1.9)]
deck = s.union_all([s.box(-39,-19.6,40,-8.5),s.box(-6,-9,6,0),s.box(-58,-4,58,4)])
floors = [(east,L),(west,L),(deck.difference(s.union_all(site.wells)),H)]


def colours(name):
    own = dict(green=0x367F67,tile=0xDBDAD3,steel=0xA9A9A5,blue=0x2B3F9A,iron=0x242528,dark=0x30363C)
    # The wood of the ceiling is not the wood of the sleepers.
    return own if name=='tracks' else own | dict(wood=0xC9AC68)


def shell(m,area,z,height,doors,holes=()):
    surface(m,area.difference(s.union_all(holes)) if holes else area,z,'steel')
    surface(m,area,z+height,'tile',True)
    edges = area.boundary.difference(s.union_all([s.LineString(p).buffer(.00001) for p in doors]))
    for line in s.get_parts(edges):
        for a,b in zip(line.coords,list(line.coords)[1:]):
            wall(m,np.array(a),np.array(b),z,z+height,trim=False)
    for a,b in doors:
        wall(m,np.array(a),np.array(b),z+3.2,z+height,trim=False)


def hall(m):
    shell(m,east,L,4.8,[site.exits[0],upper[0].opening(0,3.8)])
    shell(m,west,L,4.8,site.exits[1:]+[upper[1].opening(0,3.8)])
    box = lambda mat,a,b,c,d,z,h: GRID.box(m,mat,a,b,c,d,L+z,L+h)
    box('steel',45,59.98,-19.1,15.8,3.5,6.8)
    box('steel',45,60,-19.1,-17.91,0,3.5)
    box('steel',45,60,-10.09,15.8,0,3.5)
    box('steel',45,53,-17.91,-10.09,0,3.5)
    box('dark',60,62,-7,15.8,0,6.8)
    box('dark',63.64,63.77,-19,-7,3.22,6.8)
    box('blue',63.77,63.83,-17.8,-9.8,3.3,4)
    if m.detail:
        for y in np.arange(-5.8,14.6,1.6):
            box('iron',62,62.08,y,y+.08,0,6.8)
        for y in np.arange(-17.8,-9,1.6):
            box('iron',63.77,63.83,y,y+.08,4,6.8)
    box('wood',44.6,66,-20,16.3,6.8,7.28)
    for y in (-18.55,-8.1,-1,7,15):
        x = 63.8 if y<-7 else 62.1
        box('tile',x-.32,x+.32,y-.48,y+.48,0,6.8)
        if m.detail:
            for u in np.arange(y-.45,y+.46,.09):
                box('steel',x+.32,x+.38,u,u+.028,0,6.8)
    for a,b in site.exits[1:]:
        e = Axis(a,b-a)
        e.box(m,'blue',0,4.9,-.14,-.09,L+3.22,L+3.55)
        e.box(m,'iron',0,4.9,-.14,-.09,L+3.56,L+3.84)
        for x in (0,4.9):
            e.box(m,'tile',x-.16,x+.16,-.18,.13,L,L+4.85)
    for x in (61,-61,-65):
        GRID.box(m,'lamp',x,x+.16,-17 if x!=-65 else -15,-8,L+4.65,L+4.74)


def escalators(m):
    for e in upper:
        bank(m,e,20,3.8,L,H,3)
        for y in (-3.8,3.8):
            e.box(m,'steel',0,20,y-.07,y+.07,L-.25,L+3.4,L-H)
        e.box(m,'tile',0,20,-3.8,3.8,L+3.2,L+3.35,L-H)
        e.box(m,'iron',0,20,-3.8,3.8,L-.38,L-.06,L-H)
        for y in (-3.45,3.45):
            e.box(m,'lamp',0,20,y-.07,y+.07,L+3.12,L+3.18,L-H)
    for d in (-1,1):
        e = Axis((14*d,0),(d,0))
        bank(m,e,11.7,1.9,H,P,2)
        m.hexa('steel',[point(e.at(x,y),z) for a,b in [(P-.2,P-.2),(H-.08,P-.08)]
                        for x,y,z in [(0,-1.9,a),(11.7,-1.9,b),(11.7,1.9,b),(0,1.9,a)]])
        for y in (-1.9,1.9):
            e.box(m,'tile',0,11.7,y-.08,y+.08,H-.32,H+1.14)
        e.box(m,'tile',11.7,11.84,-1.96,1.96,H-.32,H+1.14)


def concourse(m):
    shell(m,deck,H,5,[e.opening(20,3.8) for e in upper],site.wells)
    barrier(m,Axis((0,-7),(1,0)),H,np.arange(-4.8,5,1.6))
    for d in (-1,1):
        lift_front(m,Axis((57.8*d,0),(0,-d)),H)
    if m.detail:
        for x in np.arange(-36,39,6):
            GRID.box(m,'steel',x,x+.82,-11.5,-10.42,H,H+5)
            GRID.box(m,'iron',x-.04,x+.86,-11.54,-10.38,H,H+.19)
            GRID.box(m,'tile',x,x+.8,-19.55,-8.6,H+4.37,H+5)
            GRID.box(m,'lamp',x+.81,x+1.09,-18.5,-11.6,H+4.8,H+4.93)
        for y in (-18.8,-11,-3.3,3.3):
            t = 38 if y<-4 else 57
            GRID.box(m,'lamp',-t,t,y,y+.18,H+4.15,H+4.28)
        GRID.box(m,'blue',-39,40,-19.49,-19.46,H+3.12,H+3.72)
        GRID.box(m,'iron',-39,40,-19.49,-19.37,H,H+.18)
        for x in np.arange(-38,39,1.4):
            GRID.box(m,'steel',x,x+.018,-19.51,-19.44,H+.18,H+3.11)
            GRID.box(m,'steel',x,x+.025,-19.5,-8.7,H+4.95,H+5)
        for x in np.arange(-36,37,6):
            GRID.box(m,'lamp',x,x+4.7,-19.41,-19.25,H+2.85,H+2.94)
            GRID.box(m,'iron',x,x+1.15,-19.43,-19.33,H+.8,H+2.39)
            GRID.box(m,'blue',x+.06,x+1.09,-19.33,-19.3,H+.86,H+2.33)
            for y in (-11.52,-10.4):
                GRID.box(m,'tile',x+.09,x+.72,y-.03,y+.03,H+.2,H+4.35)


def island(m):
    site.platform(m,posters=False,strip='steel')
    # The walls across the tracks are dark up to the ceiling.
    for d in (-1,1):
        GRID.box(m,'iron',-80,80,*sorted((d*(site.width-.12),d*site.width)),P+2.98,P+site.height-.45)
    for d in (-1,1):
        lift_front(m,Axis((57*d,0),(0,-d)),P)
    for x in np.arange(-74,76,7):
        if abs(x)<27 and abs(x)>11:
            continue
        GRID.box(m,'steel',x,x+1,-.63,.63,P,H)
        GRID.box(m,'iron',x-.04,x+1.04,-.67,.67,P,P+.18)
        if m.detail:
            for y in (-.65,.65):
                GRID.box(m,'tile',x+.12,x+.88,y-.02,y+.02,P+.2,H)
    if m.detail:
        for d in (-1,1):
            for x in np.arange(-79,79,1.25):
                y = d*(site.width-.15)
                GRID.box(m,'dark',x,x+.016,y-.04,y+.04,P+.08,P+site.height-.45)
        for y in np.arange(-2.52,2.56,.115):
            for a,b in [(-80,-25.8),(-14,14),(25.8,80)]:
                GRID.box(m,'wood',a,b,y,y+.089,H-.2,H-.02)
        for y in (-2.52,2.52):
            GRID.box(m,'lamp',-80,80,y-.07,y+.07,H-.32,H-.21)
        for x in (-48,-34,31,45):
            bench(m,x,0,P)


parts = dict(hall=hall,escalators=escalators,concourse=concourse,island=island,tracks=site.bores)
views = [('street',(77,-27,L+1.6),(61,-9,L+3),.64),
         ('hall',(-33,-15,H+1.6),(11,-15,H+2),.61),
         ('platform',(-50,3,P+1.6),(-26,2.9,P+1.6),.57),
         ('island',(32,0,P+1.6),(19,0,P+4.2),.68),
         ('facade',(-75,-26,L+1.6),(-66,-14,L+2.45),.62)]

if __name__=='__main__':
    site.build(parts,colours)
