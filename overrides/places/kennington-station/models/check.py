"""Walk the shared spiral, four flights, both pairs and the interchange links."""
import numpy as np

from station import ROOT, H, LEVEL, at, front, shaft, pairs, tracks
from tube_check import check_walk

names = ('station','spiral','passage','northbound','southbound')


def routes():
    path = [(*front.at(0,y),0) for y in (0,1.4)]
    path += [(*at(x,y),0) for x,y in [(3.6,-19),(3.6,-23),(5.55,-25),(5.55,-26.8)]]
    for i in range(141):
        t = -i*np.pi/20
        path.append((*shaft.at(1.95*np.cos(t),1.95*np.sin(t)),H*i/140))
    yield path+[(*at(1.65,-25),H),(*at(3,-23),H),(*at(3,-9.5),H),(*at(3,9.8),H)]
    for j,(y,h,run,links) in enumerate(pairs):
        for p,x,sign in [(j+1,-1,-1),(j+3,7,1)]:
            offset,side,z,_ = tracks[p]
            d = x+sign*(run+2)
            yield [(*at(3,y),H),(*at(x,y),H),(*at(x+sign*run,y),h),(*at(d,y),h),
                   (*at(d,offset+side*3.5),z-LEVEL),(*at(d,offset+side*1.56),z-LEVEL)]
        for d in links:
            yield [(*at(d,y+v),h) for v in (-3,3)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
