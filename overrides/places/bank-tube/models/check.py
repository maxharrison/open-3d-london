"""Check each street stair, escalator runs and the platform edges."""
from station import *
from tube_check import check_walk


def routes():
    for e in entries:
        approach = []
        if e is nine:
            approach = [(*clock.o,-.85),(-76.4,12.55,-.518),(-84,12.55,0),(-84,9.75,0)]
        if e is g:
            approach = [(*g.at(-2,1.28),-.65),(*g.at(-2,0),-.65)]
        yield approach+[(*e.o,-.65 if e is g else 0),(*e.at(run,0),H),(*e.at(run+1,0),H)]
    for e,z in ((down,H),(cannon,K)):
        yield [(*e.at(-2,.82),z),(*e.at(0,.82),z),(*e.at(49,.82),N),(*e.at(50,.82),N)]
    yield [(*front.at(x,0),K) for x in (.1,7,12,14)]+[(*cannon.at(-2,.82),K)]
    yield [(6.72,29.66,H),(6.72,11,H),(10,0,H),(*down.at(-8,0),H),
           (*down.at(-2,0),H),(*down.at(-1,.82),H)]
    yield [(*at(x,y),N) for x,y in [(83,13.18),(23,14),(23,2.3)]]
    yield [(*at(x,y),N) for x,y in [(23,14),(23,sep-2.3)]]
    yield [(*at(x,y),N) for x,y in [(sx+1,sy+.82),(-9,sy),(-9,14),(23,14)]]
    yield [(12.93,27.48,H),(12.93,20,H),(16,20,H),(17,23.2,H),(28,23.2,H),
           (*central.at(-5.5,0),H),(*central.at(-2,0),H),(*central.at(-1,.82),H),(*central.at(0,.82),H),
           (*central.at(length,.82),C),(*central.at(length+1,.82),C),(-10,5.5,C)]
    for i in (2,3):
        a,b = doors[i][1]
        yield [(-10,5.5,C),(*rails[i].at((a+b)/2,2.3),C)]
    yield [(-10,5.5,C),(*change.at(-2,.82),C),(*change.at(0,.82),C),
           (*change.at(18,.82),bridge),(*change.at(22,.82),bridge),(-37,-1,bridge),
           (*travel.at(crest,0),bridge),(*travel.at(foot,0),N),
           (*travel.o,N),(*at(67,14),N)]
    yield [(-1,4,H),(-48,4,H),(*incline.at(-6,0),H),(*incline.o,H),
           (*incline.at(slope,0),CITY),(*city.at(10,0),CITY),(*city.at(-35,0),CITY)]
    for y in (-4.5,4.5):
        yield [(*city.at(-35,0),CITY),(*city.at(-35,y),CITY)]
    yield [(*at(23,14),N),(*at(23,25.18),N),(*dock.at(0,.82),N),
           (*dock.at(18,.82),D),(*at(-5,26),D)]
    for y in (offset9+2.3,offset10-2.3):
        yield [(*at(-5,26),D),(*at(-5,y),D)]
    yield [(*at(-9,14),N),(*at(-57,14.82),N),(*rise.at(33,.82),N),
           (*rise.at(0,.82),L),(*rise.at(-6,0),L),(*ma(2,21),L),(*ma(30,20),L)]
    for i in (1,-1):
        yield [(*ma(30,20),L),(*ma(30,i*21),L),(*ma(38,i*21),L),
               (*ma(38,i*18.46),L),(*ma(38,i*7.46),M),(*ma(38,i*4.46),M)]
        yield [(*ma(21,0),U),(*ma(21,i*17),U),(*ma(10,i*17),U),
               (*ma(10,i*14.5),U),(*ma(10,i*7.46),M),(*ma(10,i*4.46),M)]
    for e in heads:
        yield [(*e.o,0),(*e.at(flight,0),U),(*e.at(flight+1,0),U)]
    for r,h in zip(rails,levels):
        yield [(*r.at(x,2.3),h) for x in (-6,*(x for x in r.joints if -6<x<133),133)]


def check_bores():
    # w467581521 continues north of the cap, below the interchange.
    approach = s.LineString([(-46.71,52.79),(-36.03,16.68),(-17.27,-34.87),(25.13,-128.91)])
    crossing = approach.buffer(1.91).intersection(lower)
    start = min((p-travel.o)@travel.u for p in s.get_coordinates(crossing))
    assert start>crest+5 and deck(start)-.12 > N-.98+3.4

    # Bound the whole vault, including the bed and back wall, through the caps.
    footprints = []
    extensions = []
    for i,r in enumerate(rails):
        xs = sorted(set((-32,-7,*r.joints,134,159)))
        centre = [r.at(x,0) for x in xs]
        for k,adjacent in ((0,1),(-1,-2)):
            u = centre[k]-centre[adjacent]
            centre[k] = centre[k]+50*u/np.linalg.norm(u)
        extended = s.LineString(centre)
        shell = s.union_all([s.Polygon([r.at(a,-2.02),r.at(b,-2.02),
                                        r.at(b,5.42),r.at(a,5.42)])
                             for a,b in zip(xs,xs[1:])])
        for j,other in enumerate(footprints):
            # Monument shares one chamber. Check the two separate running skins.
            gap = extended.distance(extensions[j])
            if gap<3.82:
                assert abs(levels[i]-levels[j])>=4.4-1e-6,(platforms[i],platforms[j])
            if i==9 and j==8:
                print('Monument running skin gap',round(gap-3.82,3))
                assert gap>3.82
                continue
            plan = shell.distance(other)
            vertical = abs(levels[i]-levels[j])-(4.57+1.58)
            assert max(plan,vertical)>.1,(platforms[j],platforms[i],plan,vertical)
            print(platforms[j],platforms[i],f'{plan:.3f} m in plan')
        footprints.append(shell)
        extensions.append(extended)


if __name__=='__main__':
    check_bores()
    check_walk(ROOT,routes(),names,{'cannon':K})
