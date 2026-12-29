from station import ROOT,site,parts,L,H,P,front
from tube_check import check_walk


def routes():
    for d in (1,-1):
        for start in ([[(63.55,-14,L)]] if d==1 else
                      [[(*front.at(x,.03),L),(*front.at(x,1.3),L),(-63,-11,L),(-61,-14,L)] for x in (3,8)]):
            for side in (-1,1):
                points = start+[(60 if d==1 else -59,-14,L),(40 if d==1 else -39,-14,H),
                                (.8,-14,H),(.8,side*.9,H),(14*d,side*.9,H),
                                (25.7*d,side*.9,P),(28*d,side*.9,P),(28*d,side*3.85,P)]
                yield [[*(site.grid.at(x,y)-site.grid.o),h-L] for x,y,h in points]


if __name__=='__main__':
    check_walk(ROOT,routes(),list(parts))
