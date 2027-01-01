"""Charing Cross. Plan coordinates from E530000 N180600, heights OD."""
from pathlib import Path
import numpy as np
import shapely as s
from tube import Axis, point
from tube_link import Station, Track, GRID

ROOT = Path(__file__).parent
strand = Axis((190,-80),(.8,-.6))
rails = [
    Track((-9.5,0),(1,0),[(-96,-211.6),(-55,-218),(-18,-220.2),(28,-221.2),(54,-222.3),(96,-228.6)],
          -11.8,85,1,'Bakerloo','northbound','right'),
    Track((-9.5,0),(-1,0),[(-96,219.3),(-54,210),(-28,205.4),(18,205.5),(55,206.4),(96,202.1)],
          -11.8,42,2,'Bakerloo','southbound','right'),
    Track(strand.at(1.5,0),strand.u,[(-96,-8),(-52,-3),(-15,-2.8),(32,-4.2),(54,-4.1),(96,1.1)],
          -8.4,58,5,'Northern','northbound','right'),
    Track(strand.at(1.5,0),-strand.u,[(-96,-18.4),(-52,-11.5),(-15,-12.6),(32,-12.7),(54,-11.3),(96,-4.9)],
          -8.4,69,6,'Northern','southbound','right')]
# A curve begins behind this end.
rails[2].ends = (-32,151.5)
site = Station(ROOT,'Charing Cross',(530000,180600),(1,0),11.8,rails)
B,N = 5.8,6.6
entries = []
# The last two flights meet the railway concourse at its own thresholds.
def entry(axis,x,y,dx,dy,z,length,level,w=1.46):
    e = Axis(axis.at(x,y),dx*axis.u+dy*axis.v)
    entries.append((e,length,z,level,w))
    site.cuts.append(s.Polygon([*e.opening(.025,w-.04),*e.opening(length-.025,w-.04)[::-1]]))
    return e.opening(length,w)


west = [entry(GRID,60.12,-172.48,0,1,9.3,9.48,B),
        entry(GRID,82.42,-151.62,0,-1,10.1,8.38,B,1.3),
        entry(GRID,88.47,-155.03,0,-1,9.9,7.97,B,1.32)]
east = [entry(strand,21.94,33.42,1,0,12.4,11.06,N),
        entry(strand,44.51,31.82,-1,0,11.9,8.51,N),
        entry(strand,9.55,-42.92,0,1,12.4,11.92,N),
        entry(strand,-24.96,-29.37,1,0,12.5,10.96,N),
        entry(strand,38.70,-2.26,-1,0,11.8,9.7,N),
        entry(strand,60.16,-36.23,-1,0,11.8,18.16,N,2.25)]
# Two subways, linked on the paid side.
a,b = site.run('bakerloo',B,-5.4,(47,-169),(47,-192),2.5,True)
c,d = site.run('bakerloo',-5.4,-11.8,(36,-213.4),(20,-213.4),1.55)
site.room('bakerloo',-5.4,s.union_all([s.box(43,-216,51,-192),s.box(36,-216,44,-210)]),[b,c])
f,g = site.run('northern',N,-8.4,strand.at(29,4.7),strand.at(-1,4.7),1.65)
for name,axis,end,x,tracks in [('bakerloo',GRID,d,20,rails[:2]),('northern',strand,g,-1,rails[2:])]:
    lower,upper = [sorted(t.mouth(),key=lambda p:p@axis.u) for t in tracks]
    floor = s.Polygon([*lower,axis.at(x,(lower[1]-axis.o)@axis.v),
                       axis.at(x,(upper[1]-axis.o)@axis.v),*upper[::-1]])
    site.room(name,tracks[0].z,floor,[lower,upper,end])

join1,join2 = site.run('link',B,N,(100,-164),strand.at(-9,-35))
west_plan = s.union_all([s.box(40,-169,54,-157),s.box(54,-163,81,-159),
                         s.box(76,-168,96,-160),s.box(86,-168,91,-163)])
# The two short flights arrive on opposite sides of a dogleg.
west_plan = west_plan.difference(s.box(86.8,-163,90.2,-159))
west_plan = west_plan.union(s.Polygon([(96,-168),*join1,(96,-160)]))

site.room('hall',B,west_plan,west+[a,join1])
def rect(x,y,u,v):
    return s.Polygon([strand.at(i,j) for i,j in [(x,y),(u,y),(u,v),(x,v)]])

east_plan = s.union_all([rect(-14,-31,29,-15),rect(22,-20,29,2),
                         rect(28.9,-.55,36,35.5),rect(33,-38.9,42,-30),
                         rect(23,-38.9,36,-26),rect(28,9,36,24),rect(28,-18,29,10)])
# Keep each flight clear of the floor over the escalator.
east_plan = east_plan.difference(rect(20,2,29,7.4)).difference(rect(28,25,33,36))
east_plan = s.set_precision(east_plan,1e-7).union(s.Polygon([*join2,strand.at(-12,-30),strand.at(-6,-30)]))
site.room('strand',N,east_plan,east+[f,join2])


def entrance(m,e,t,z,h,w,inside):
    n = int(np.ceil((z-h)/.17))
    e.stairs(m,0,t,w,z,h,n)
    for y in (-w,w):
        e.box(m,'tile',0,t,y-.08,y+.08,h-.2,z+.07)
        e.box(m,'iron',0,t,y-.09,y+.09,z+.07,z+.16)
        if not inside:
            e.box(m,'iron',0,t,y-.035,y+.035,z+.98,z+1.05)
            for x in np.linspace(.02,t-.04,12 if m.detail else 2):
                e.box(m,'iron',x,x+.039,y-.035,y+.035,z+.1,z+1)
        if m.detail:
            for x in np.arange(.1,t,.24):
                e.box(m,'steel',x,x+.012,y-.09,y+.09,h,z)
            for v in np.arange(h+.22,z,.22):
                e.box(m,'steel',0,t,y-.09,y+.09,v,v+.014)
    if inside:
        e.box(m,'tile',t-.14,t+.06,-w-.08,w+.08,h+3.2,z+.17)
        e.box(m,'blue',-.23,.12,-w-.12,w+.12,z+2.7,z+3.18)
        for y in (-w,w):
            e.box(m,'tile',-.15,.15,y-.14,y+.14,z,z+3.2)
        if m.detail:
            e.box(m,'steel',0,t,-w,w,z+2.71,z+2.84)
            e.box(m,'lamp',.15,t,-.12,.12,z+2.6,z+2.7)
            for y in (-w,w):
                e.box(m,'tile',.05,t,y-.09,y+.09,z+.14,z+2.72)
                for x in np.arange(.23,t,.54):
                    e.box(m,'wood',x,x+.13,y-.1,y+.1,z-.35,z+2.68)
            count = 2 if w>2 else 1
            radius = w/count
            e.box(m,'steel',-.07,.08,-w-.12,w+.12,z+3.18,z+3.28+radius)
            for centre in np.linspace(-w+radius,w-radius,count):
                for v in np.arange(.02,radius-.14,.065):
                    a = np.sqrt((radius-.13)**2-v*v)
                    e.box(m,'iron',-.115,-.075,centre-a,centre+a,z+3.18+v,z+3.23+v)
                angles = np.linspace(0,np.pi,25)
                for t0,t1 in zip(angles,angles[1:]):
                    p,q,r,k = [point(e.at(-.14,centre+u*np.cos(v)),z+3.18+u*np.sin(v))
                               for u,v in [(radius,t0),(radius,t1),(radius-.16,t1),(radius-.16,t0)]]
                    m.add('tile',[[p,r,q],[p,k,r]])
            if count==2:
                e.box(m,'tile',-.14,.18,-.13,.13,z,z+2.7)
                e.box(m,'steel',.16,t,-.12,.12,z-.25,z+.89,z-h)
                e.box(m,'iron',.16,t,-.1,.1,z+.89,z+.97,z-h)
    else:
        e.box(m,'tile',t-.14,t+.06,-w-.08,w+.08,h+3.2,z+.17)
        if m.detail:
            e.box(m,'lamp',t-.17,t-.1,-w,w,h+3.09,h+3.19)
        e.box(m,'iron',t-.12,t+.02,-w,w,z+.98,z+1.05)
        for y in np.linspace(-w,w,11 if m.detail else 2):
            e.box(m,'iron',t-.06,t,y-.025,y+.025,z+.1,z+1)
    e.box(m,'steel',t-.015,t+.025,-w,w,h-.15,h)


site.hosts = [dict(area=[np.round(site.grid.o+e.at(x,y),3).tolist() for x,y in
                         [(-.5,-w-.2),(t+.2,-w-.2),(t+.2,w+.2),(-.5,w+.2)]],height=5.6)
              for e,t,z,h,w in entries[-2:]]


def colours(name):
    return dict(tile=0xDFD5C3 if name.startswith('bakerloo') else 0xECEAE4,
                iron=0x272629,steel=0xB5AFA5,blue=0xA35D35 if name.startswith('bakerloo') else 0x252936,
                wood=0x7F492F)


def features(m,name,r):
    if name=='hall':
        for i,args in enumerate(entries):
            entrance(m,*args,i>=7)
    if not m.detail:
        return
    if name=='link':
        _,e,t,w,z,h,_ = site.runs[-1]
        for x in np.arange(1,t-4,5):
            v=z+(h-z)*x/t
            for y in (-1.46,1.46):
                e.box(m,'iron',x,x+3.6,y-.035,y+.035,v+.36,v+2.6)
                e.box(m,'steel',x+.06,x+3.54,y-.04,y+.04,v+.42,v+2.54)
    if name in ('hall','strand'):
        axis,x,y,z = (GRID,47,-165,B) if name=='hall' else (strand,9,-23,N)
        for i in np.arange(-5,6,1.65):
            axis.box(m,'steel',x+i,x+i+.24,y,y+1.65,z,z+.94)
            axis.box(m,'iron',x+i,x+i+.24,y,y+1.65,z+.94,z+1.03)
        for i in range(-6,7,2):
            axis.box(m,'lamp',x+i,x+i+.14,y-3,y+4,z+3.09,z+3.17)
    if r and r.line=='Northern':
        for a,b in [(-7,r.door-1.6),(r.door+1.6,134)]:
            r.box(m,'iron',a,b,5.12,5.18,r.z+2.26,r.z+3.16)
            r.box(m,'lamp',a,b,5.105,5.13,r.z+2.18,r.z+2.25)
            for x in np.arange(a+.1,b-2.3,2.4):
                r.box(m,'tile',x,x+2.31,5.09,5.145,r.z+.37,r.z+2.12)
                for u in np.arange(x+.15,x+2.2,.32):
                    r.box(m,'steel',u,u+.024,5.08,5.1,r.z+.45,r.z+1.98)
        for x in np.arange(-6,132,7):
            r.box(m,'iron',x,x+.13,2.55,5.21,r.z+3.14,r.z+3.27)
            r.box(m,'iron',x,x+.13,2.55,2.63,r.z+3.23,r.z+4.44)
    if r and r.line=='Bakerloo':
        r.box(m,'wood',-7,134,-2,-1.94,r.z+.08,r.z+.76)


if __name__=='__main__':
    site.build(colours,features)
