"""Walk through the hall and spiral to both platform edges."""
import numpy as np

from station import ROOT, H, N, S, at, front, shaft, rails
from tube_check import check_walk

names = ('station','spiral','passage','northbound','southbound')


def routes():
    path = [(*front.at(0,y),0) for y in (0,1.4)]
    path += [(*at(x,y),0) for x,y in [(0,14),(0,18),(-1.95,19.6),(-1.95,21.4)]]
    for i in range(141):
        t = -i*np.pi/20
        path.append((*shaft.at(1.95*np.cos(t),1.95*np.sin(t)),H*i/140))
    path += [(*at(x,y),H) for x,y in [(1.95,21.4),(1.95,18.2),(4,17.4),(4,11.4),(7.5,11.4),(7.5,7.35)]]
    yield path
    yield [(*at(7.5,7.35),H),(*at(6,7.35),H),(*at(0,7.35),N),(*at(-3,7.35),N),
           (*rails[0].at(131,1.56),N)]
    yield [(*at(7.5,7.35),H),(*at(7.5,-.35),H),(*at(9,-.35),H),(*at(19,-.35),S),
           (*at(22,-.35),S),(*rails[1].at(-4,1.56),S)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
