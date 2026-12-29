"""Walk a strip through each entrance, ticket hall and connecting passage."""
from station import ROOT, H, heights, entries, gates, names, court, square, hotel, arches, at, links, north, curve
from station import first, shaft, run, base, deep, other, cross, D, B, N
from station import banks, lines, pair, sub, access, C
from tube_check import check_walk


def path(*points):
    return [(*p,H) for p in points]


def routes():
    for a,length,w in entries:
        v = 1.4 if w>3 else 0
        yield [(*a.at(x,v),z) for x,z in [(.1,heights[a]),(.3,heights[a]),(length,H),(length+2,H)]]
    for a,length in gates:
        yield [(*a.at(x,0),z) for x,z in [(.3,H*.3/length),(length,H),(length+2,H)]]
    yield path(court.at(12.5,1.4),at(-26,-12),at(-35,0),at(-35,47.1),at(-35,133),at(-34.4,141))
    yield path(square.at(23.1,1.4),at(-35,47.1))
    yield path(hotel.at(16,0),hotel.at(16,5),hotel.at(70,5))
    yield path(arches.at(13,0),hotel.at(49.45,5))
    yield path(hotel.at(16,7),hotel.at(6,7),at(-26,-33),at(-26,-12))
    yield path(at(-59,135.3),at(-35,135.3))
    yield path(at(-65,152.6),at(-57.5,142),at(-57.5,135.3))

    yield path((-57,141),(-63,148),(-78,148),(-96.6,159.3),curve[0],(-129,170))
    yield path(*curve)
    yield [(*north.at(x,0),2.87+(H-2.87)*x/14.31) for x in (.35,14.31)]
    for a,length in links:
        yield [(*a.at(x,0),.44+(H-.44)*x/length) for x in (.3,length)]
    yield path(links[0][0].at(16,0),links[0][0].at(21,0),(-129,170),(-139,181),(-156,187),(-162,190),links[1][0].at(15.5,0),links[1][0].at(10.5,0))

    yield path((-35,129),(-49.175,129),(-49.175,121))
    yield [(*first.at(0,.825),H),(*first.at(28,.825),D),(-49.175,89,D),
           (*shaft.at(-3.8,.825),D),(*shaft.at(0,.825),D),(*shaft.at(run,.825),B),(*base.at(-18,16),B)]
    yield [(*base.at(x,y),z) for x,y,z in [(-18,16,B),(-18,0,B),(-16,0,B),(-4,0,N),(-2,0,N)]]
    for x in cross:
        yield [(*base.at(x,y),N) for y in [-5,5]]
    for axis in [deep,other]:
        yield [(*axis.at(x,3.5),N) for x in [-6,133]]


    yield [(16,.825,H),(20,.825,H),(35,.825,D),(38,.825,D),(38,89,D)]
    yield [(-48,89,D),(132,89,D)]
    for (a,length),(plan,h,doors) in zip(banks,lines):
        x,y = a.at(-4,.825)
        yield [(x,89,D),(x,y,D),(*a.at(0,.825),D),(*a.at(length,.825),h),(*a.at(length+2.5,.825),h)]
        for v in doors:
            yield [(*plan.at(v,y),h) for y in [-5,5]]
        for a in pair(plan):
            yield [(*a.at(x,3.5),h) for x in [-6,133]]
    yield [(38,14,D),(35,14,D),(13,14,B),(11,14,B),(11,18,B),(*base.at(63,-7),B),(*base.at(63,0),B),(*base.at(60,0),B),(*base.at(48,0),N),(*base.at(46,0),N)]


    yield path(hotel.at(32,5),hotel.at(32,10.72),sub.at(-5,19.25))
    yield path(sub.at(-5,-19.25),sub.at(28,-19.25))
    for x in access:
        yield path(*[sub.at(x+v,y) for v,y in [(0,19.25),(-3.75,19.25),(-3.75,-19.25),(0,-19.25)]])
        for d in (-1,1):
            yield [(*sub.at(x,d*y),z) for y,z in [(19.25,H),(17.25,H),(9.25,C),(7,C)]]
    for d in (-1,1):
        yield [(*sub.at(x,7*d),C) for x in (-70,70)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
