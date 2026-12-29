"""Mornington Crescent. The front and the platform axes diverge at the lifts."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis, point
from tube_link import Station, Track, strip
from tube_early import lift_bank, oxblood, shaft_mesh

ROOT = Path(__file__).parent
L,H,P = 23.72,14.25,8.7
rails = [
    Track((-29.5,0),(-1,0),[(-96,-2.23),(-68,-4.94),(-29.5,-7.01),(14,-5.92),(96,-1.28)],P,34,1,'Northern','northbound','right'),
    Track((-29.5,0),(1,0),[(-96,-12.15),(-35,-9.57),(29.5,-7.21),(96,-10.62)],P,93,2,'Northern','southbound','right')]
site = Station(ROOT,'Mornington Crescent',(529211,183363),(-.54,.84),L,rails)
host = {'way/211958882':11}
photos = [92427028,92427030,4439523,108178638,92427039,145199401]
shop = Axis((4.77,35.84),(.825,-.565))
front = Axis(shop.at(18.85,0),-shop.u)
shaft = Axis(shop.at(12.1,-9.4),shop.u)
steps = 50
site.extra.append('shaft')
site.exits = [[shop.at(x,0) for x in (-2.13,2.13)]]
def rect(x,y,u,w):
    return s.Polygon([shop.at(i,j) for i,j in [(x,y),(u,y),(u,w),(x,w)]])

hall = rect(-2.73,-6,18.85,0)
site.cuts = [hall.buffer(-.04,join_style='mitre')]
top = [shaft.at(x,3.4) for x in (.95,2.95)]
bottom = [shaft.at(x,3.4) for x in (-.95,-2.95)]
site.room('hall',L,hall,site.exits+[top])
a,b = site.run('stairs',H,P,(11,0),(2.5,0),1.32)
bend = shop.at(3.4,-16)
lobby = s.union_all([rect(1.2,-6,16.5,-1),rect(1.2,-17.4,5.6,-4),
                     strip([shop.at(3.4,-13),bend,(14,3),(14,0)],1.8),s.box(11,-2,17,4)])
site.room('landing',H,lobby,[bottom,a])
lower,upper = [sorted(r.mouth(),key=lambda p:p[0]) for r in rails[::-1]]
floor = s.Polygon([*lower,(2.5,lower[1][1]),(2.5,upper[1][1]),*upper[::-1]])
site.room('stairs',P,floor,[lower,upper,b])


def colours(name):
    return dict(blue=0x93382E if name=='hall' else 0x302634,green=0x136251,
                wood=0x572D26,iron=0x28242C,tile=0xF1E2BA,steel=0xAAA28E)


def building(m):
    roof = [shop.at(x,y) for x,y in [(-2.73,0),(-2.73,-12),(0,-12),(0,-13.85),(19.6,-11.6),(18.85,0)]]
    m.prism('blue',roof,L+3.21,L+8.93)
    m.prism('steel',roof,L+8.93,L+9.16)
    oxblood(m,front,21.58,[(9.16,2.73),(18.85,2.13)],L,9.16)
    lift_bank(m,Axis(shop.at(0,-6),-shop.u),(-6.9,-9.55),L)
    for x in (-2.07,2.07):
        shop.box(m,'green',x-.095,x+.095,-.28,.04,L,L+3.2)
    shop.box(m,'green',7,12.4,-.04,.15,L,L+3.2)
    shop.box(m,'tile',-2.73,18.85,.245,.26,L+7.53,L+8.02)
    if not m.detail:
        return
    for x in (-1.85,1.85):
        for dx in np.arange(-.15,.16,.055):
            shop.box(m,'green',x+dx,x+dx+.035,-.08,.17,L,L+3.13)
    for x in (3.9,15.1,17.6):
        shop.box(m,'wood',x-.93,x+.93,.15,.24,L+.46,L+3.17)
        for k in (-.44,.44):
            shop.box(m,'iron',x+k-.38,x+k+.38,.24,.25,L+.55,L+2.96)
    for x in (4.12,6.65,9.18,11.71,14.24):
        shop.box(m,'green',x-1.18,x+1.18,-.2,-.12,L,L+1.26)
        shop.box(m,'wood',x-1.18,x+1.18,-.21,-.12,L+1.28,L+1.36)
    for x in np.arange(7.12,12.3,.79):
        shop.box(m,'iron',x,x+.68,.15,.2,L+.68,L+2.98)
    for x in np.arange(-2.5,18.7,.41):
        shop.box(m,'blue',x,x+.17,.16,.34,L+8.24,L+8.41)
    for x in (2.9,4.72,6.54,8.36):
        shop.box(m,'steel',x,x+.29,-4.77,-3.42,L,L+1.04)
        shop.box(m,'green',x,x+.29,-4.77,-3.42,L+1.04,L+1.14)
    for x in np.arange(-1.5,17,2.85):
        for y in (-1.57,-4.36):
            shop.box(m,'iron',x-.026,x+.026,y-.026,y+.026,L+2.73,L+3.2)
            for w,z in [(.23,2.58),(.17,2.64),(.11,2.70)]:
                m.prism('lamp',[shop.at(x+w*np.cos(t),y+w*np.sin(t)) for t in np.arange(10)*np.pi/5],
                        L+z,L+z+.06)


def features(m,name,r):
    if name=='shaft':
        shaft_mesh(m,shaft,L,H,steps)
    if name=='hall':
        building(m)
    if name=='landing':
        lift_bank(m,Axis(shop.at(0,-6),-shop.u),(-7.4,-13.9),H)
    if not m.detail:
        return
    if name=='stairs':
        _,e,t,w,z,h,_ = site.runs[0]
        for y in (-1.2,1.2):
            for v in (.3,.55,2.26,2.52):
                e.box(m,'iron',0,t,y-.02,y+.02,z+v,z+v+.1,z-h)
            for x in np.arange(.05,t,.2):
                q=z-(z-h)*x/t
                e.box(m,'steel',x,x+.012,y-.009,y+.009,q,q+3.12)
    if r:
        for x in np.arange(-5,134,6.4):
            for t,u in zip(np.linspace(0,2.45,24),np.linspace(0,2.45,24)[1:]):
                def at(a,b):
                    return point(r.at(a,1.65-3.59*np.cos(b)),P+1.05+3.47*np.sin(b))
                p,q,j,k = at(x,t),at(x,u),at(x+.115,u),at(x+.115,t)
                m.add('iron',[[p,q,j],[p,j,k],[p,j,q],[p,k,j]])
        for x,y in [(-7,r.door-1.6),(r.door+1.6,134)]:
            r.box(m,'tile',x,y,5.11,5.16,P+.19,P+2.69)
            for z in (.2,1.26,1.48,2.57):
                r.box(m,'blue',x,y,5.075,5.12,P+z,P+z+.1)
            r.box(m,'lamp',x,y,5.1,5.18,P+2.74,P+2.89)
        for x in (7,45,74,115):
            for i in range(4):
                u=x+i*.66
                r.box(m,'wood',u,u+.59,4.42,5.06,P+.43,P+.51)
                r.box(m,'wood',u,u+.59,4.94,5.05,P+.5,P+.99)
                r.box(m,'iron',u,u+.046,4.43,5.03,P,P+.71)
        if r.number==1:
            r.box(m,'wood',57,59.5,4.31,5.23,P,P+2.4)
            r.box(m,'iron',56.85,59.65,4.2,5.26,P+2.37,P+2.54)
            for x in (57.1,58.3):
                r.box(m,'iron',x,x+1.07,4.26,4.32,P+1,P+2.25)


if __name__=='__main__':
    site.build(colours,features)

views = [('street',(*shop.at(6,16),L+1.6),(*shop.at(7,0),L+4.5),.8),
         ('hall',(*shop.at(.3,-.7),L+1.6),(*shop.at(7,-3.9),L+1.42),.52),
         ('stairs',(10.5,0,H+1.58),(2,0,P+1.35),.53)]
