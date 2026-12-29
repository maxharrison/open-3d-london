"""Walk both entrances, escalator banks, southbound stair flights and all four edges."""
from station import ROOT, at, front, shafts, N, S, MID, stairs, tracks
from tube_check import check_walk

names = ('station','northbound','southbound')


def routes():
    for p,(y,x,sign) in tracks.items():
        axis,d,h = shafts[0 if p<=2 else 1]
        lane = .82 if p%2 else -.82
        path = [(*front.at(5.9 if p%2 else 13,0),0),(*front.at(5.9 if p%2 else 13,1),0),(*at(52,27),0),(*at(52,33),0),
                (*at(52,40),0),(*axis.at(-2,lane),0),(*axis.at(0,lane),0),(*axis.at(d,lane),h),(*axis.at(d+1.1,lane),h)]
        if p<=2:
            a = 0 if p==1 else 2.6
            path += [(*at(31,12),N),(*at(a,11.6),N)]
        else:
            v = stairs[p-3]
            a = 40.5
            path += [(*at(65,17),MID),(*at(65,v),MID),(*at(60,v),MID),(*at(53,v),S),(*at(a,v),S)]
        path += [(*at(a,y+sign*3.4),h if p<=2 else S),(*at(a,y+sign*1.56),N if p<=2 else S)]
        yield path
    yield [(*at(65,17),MID),(*at(65,5.75),MID),(*at(60,5.75),MID),(*at(53,5.75),N),(*at(50,5.75),N)]
    for a,h in [(-41,N),(-25,N),(-46,S),(-24,S),(0,S)]:
        yield [(*at(a,v if h==N else -v),h) for v in (5.8,18.1)]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
