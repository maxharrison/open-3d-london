"""Goodge Street. Plan x follows Tottenham Court Road northwards."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis
from tube_link import GRID, Station, Track
from tube_early import lift_bank, oxblood, period_platform, shaft_mesh

ROOT = Path(__file__).parent
L,H,P = 27.5,3.7,-1.9
rails = [Track((0,0),(1,0),[(-96,2.81),(0,4.86),(96,3.43)],P,88,1,'Northern','northbound','left'),
         Track((0,0),(-1,0),[(-96,6.61),(0,4.85),(96,7.24)],P,39,2,'Northern','southbound','left')]
site = Station(ROOT,'Goodge Street',(529539,181829),(-.55,.835),L,rails)
host = {'way/230341556':36}
photos = [4421788,25795417,4421831,106436342]
front = Axis((-1,7.48),(1,0))
shaft = Axis((7,25),(-1,0))
steps = 150
bays = [(2.85,2.07),(13.84,2.07)]
site.exits = [[front.at(c-w,0),front.at(c+w,0)] for c,w in bays]
site.cuts = [s.box(-.96,7.51,15.61,21.56)]
top = [shaft.at(x,3.4) for x in (.95,2.95)]
bottom = [shaft.at(x,3.4) for x in (-.95,-2.95)]
site.room('hall',L,s.box(-1,7.48,15.65,21.6),site.exits+[top])
land = [bottom]
for r,y in zip(rails,(15,-15)):
    a,b = site.run('stairs',H,P,(10,y),(21.5,y),1.55)
    land.append(a)
    left,right = sorted(r.mouth(),key=lambda p:p[0])
    outer = y+np.sign(y)*1.55
    site.room('stairs',P,s.Polygon([*b,(right[0],outer),right,left,(left[0],2*y-outer)])
              if y>0 else s.Polygon([*b[::-1],(right[0],outer),right,left,(left[0],2*y-outer)]),[b,[left,right]])
site.room('landing',H,s.box(.1,-18,10,21.6),land)
site.extra.append('shaft')

def colours(name):
    return dict(blue=0x903639 if name=='hall' else 0x255B36,green=0x177B43,
                wood=0x6D4C40,tile=0xE8DFC6,steel=0x797C7C,iron=0x242425)

def features(m,name,r):
    if name=='shaft':
        shaft_mesh(m,shaft,L,H,steps)
    if name=='hall':
        m.prism('blue',[(-1,7.48),(15.65,7.48),(15.24,32.7),(.42,32.6),(-1,30)],L+3.21,L+8.16)
        m.prism('wood',[(-1,7.48),(15.65,7.48),(15.36,19.6),(-1,19.6)],L+8.16,L+23.5)
        GRID.box(m,'iron',-.8,15.45,7.65,19.55,L+23.5,L+23.88)
        GRID.box(m,'wood',.1,14.6,9.8,17.7,L+23.88,L+25.15)
        oxblood(m,front,16.65,bays,L,23.5,True)
        lift_bank(m,Axis((0,21.6),(1,0)),(1,12,14.4),L)
        if m.detail:
            for x in np.arange(.4,15,1.86):
                GRID.box(m,'iron',x,x+.24,13,14.45,L,L+1)
                GRID.box(m,'steel',x,x+.24,13,14.45,L+1,L+1.09)
                GRID.box(m,'lamp',x,x+.14,8.1,12.7,L+3.05,L+3.16)
    if name=='landing':
        lift_bank(m,Axis((.24,0),(0,1)),(6,9,12,15),H)
    if name=='stairs' and m.detail:
        for _,e,t,w,z,h,_ in site.runs:
            for y in (-w+.11,w-.11):
                for v in (.1,.32,2.32,2.81):
                    e.box(m,'iron',0,t,y-.02,y+.02,z+v,z+v+.13,z-h)
                for v in np.arange(.22,3.1,.22):
                    e.box(m,'steel',0,t,y-.01,y+.01,z+v,z+v+.01,z-h)
                for x in np.arange(.1,t,.26):
                    a = z-(z-h)*x/t
                    e.box(m,'steel',x,x+.011,y-.01,y+.01,a,a+3.15)
    if r:
        period_platform(m,r,'blue')


if __name__=='__main__':
    site.build(colours,features)

views = [('street',(7,-10,L+1.6),(7,7.48,L+4.6),.93),
         ('hall',(5.4,8.25,L+1.62),(6.3,21,L+1.5),.56),
         ('stairs',(10.2,15,H+1.55),(22,15,P+1.45),.54)]
