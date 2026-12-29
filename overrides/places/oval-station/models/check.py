"""Walk each entrance and both links between platforms on the exported solids."""
from station import ROOT, at, front, es, length, N, S, LOW
from tube_check import check_walk


def routes():
    for side in (-1,1):
        if side<0:
            path = [(*front.at(2.3,y),0) for y in (0,2)]
            path += [(*at(3,y),0) for y in (23,27,33,38)]
        else:
            path = [(*front.at(25,y),0) for y in (0,2)]
            path += [(*at(10,41),0),(*at(6,40),0)]
        path += [(*es.at(x,side*.82),h) for x,h in [(-2,0),(0,0),(length,N),(length+1.25,N)]]
        path += [(*at(25,13),N)]
        if side<0:
            path += [(*at(14,13),N),(*at(14,9),N),(*at(14,7.06),N)]
        else:
            path += [(*at(27,12),N),(*at(27,9),N),(*at(20,9),N),(*at(20,7.06),N)]
        yield path
        x = 0 if side<0 else 44
        yield [(*at(25,13),N),(*at(x-side*10,13.4),N),(*at(x-side*2,13.4),LOW),
               (*at(x,13.4),LOW),(*at(x,2.55),LOW),(*at(x,.35),S),(*at(x,-3.94),S)]


if __name__ == '__main__':
    check_walk(ROOT,routes())
