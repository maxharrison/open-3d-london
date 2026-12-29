"""Walk the exported solids, including every flight and platform connection."""
import numpy as np

from station import ROOT, at, road, york, down, M, N, banks, names, stairs, B3, B4, BRIDGE, bridges, rails, J, jrails, crossings, walkway, city, W
from tube_check import check_walk


def route(*points):
    return [(*at(x,y),h) for x,y,h in points]


def routes():
    yield [(*york.at(x,y),0) for x,y in [(-.2,0),(16.25,0),(16.25,10.5),(11,10.5)]] + [
        (*down.at(47,0),M),(*at(17,17),M),(*at(17,12.5),M)]
    for x,y,a,b,h in banks:
        yield route((x-6,y,h),(x-2,y,h),(x-2,y+.825,h),(x,y+.825,h),(a,y+.825,M),(a+3,y+.825,M),(a+3,12.5 if y>0 else -9,M))
    for y in [-9,12.5]:
        yield route((-59,y,M),(36,y,M))
    for x in stairs:
        yield route((x-1.8,-9,M),(x-1.8,12.5,M))
        yield route((x-1.8,2.5,M),(x,2.5,M),(x+11,2.5,N),(x+13,2.5,N))
        yield route((x+13,-4.4,N),(x+13,9.4,N))
    for y in [-2.5,7.5]:
        yield route((-66,y,N),(66,y,N))

    for x in bridges:
        yield route((x,12.5,M),(x,14.5,M),(x,20,BRIDGE),(x,43,BRIDGE))
        yield route((x,43,BRIDGE),(x+2,43,BRIDGE),(x+14,43,B3),(x+16,43,B3),(x+16,35.6,B3))
        yield route((x,43,BRIDGE),(x-2,43,BRIDGE),(x-8,43,B4),(x-10,43,B4),(x-10,50.4,B4))
    yield route((-9,43,B4),(-11,43,B4),(-17,43,B3),(-19,43,B3))
    for rail,h in zip(rails,[B3,B4]):
        yield [(*rail.at(x,3.5),h) for x in [0,*rail.joints,133]]

    def lower(*points):
        return [(*road.at(x,y),h) for x,y,h in points]

    for v in [-.825,.825]:
        yield lower((.25,np.sign(v)*.8,-.196),(4,np.sign(v)*.8,0),(12,np.sign(v)*.8,0),(16,v,0),(46,v,M),(49,v,M),(49,0,M))
    for d in [-1,1]:
        yield lower((49,0,M),(49,d*8,M),(25.325,d*8,M),(25.325,d*11,M),
                    (25.325,d*39,J),(25.325,d*41.5,J))
    for y in crossings:
        yield lower((19.5,y,J),(29.5,y,J))
    for rail in jrails:
        yield [(*rail.at(x,3.4),J) for x in [-6,133]]
    yield lower((34,8,M),(34,11,M))
    yield route(*[(x,y,M) for x,y in walkway[:2]])
    a,b = [at(*p) for p in walkway[1:3]]
    v = (b-a)/np.linalg.norm(b-a)
    for k in [-1.06,1.06]:
        offset = k*np.array([-v[1],v[0]])
        yield [(*p,M) for p in [a,a+v+offset,b-v+offset,b]]
    yield route(*[(x,y,M) for x,y in walkway[2:]],(5.5,-9,M))

    yield route((-65.65,-22,0),(-65.65,-16.6,0)) + [(*city.at(x,-10),0) for x in (88,83)]
    yield [(*city.at(83,y),0) for y in (-10,10)]
    for d in [-1,1]:
        yield [(*city.at(x,d*y),h) for x,y,h in [(83,10,0),(77,10,0),(59,10,W),(57,10,W),(57,6,W)]]
        yield [(*city.at(x,d*6),W) for x in (1,69)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
