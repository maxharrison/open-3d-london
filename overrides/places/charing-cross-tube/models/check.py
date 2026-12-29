from station import site, rails, ROOT, B, N, strand, entries, np
from tube_check import check_walk


def routes():
    for e,t,z,h,w in entries:
        yield [[*e.at(x,-1 if w==2.25 else 0),v-site.level] for x,v in [(0,z),(t,h)]]
    for _,e,t,w,z,h,_ in site.runs:
        yield [[*e.at(x,0),v-site.level] for x,v in [(0,z),(t,h)]]

    def flat(z,points):
        return [[*p,z-site.level] for p in points]

    yield flat(B,[(47,-169),(47,-161),(60.12,-161),(82.42,-161),(82.42,-165),
                  (88.47,-165),(95,-165),(100,-164)])
    yield flat(B,[(60.12,-163),(60.12,-161)])
    yield flat(B,[(82.42,-160),(82.42,-162)])
    yield flat(B,[(88.47,-163),(88.47,-165)])
    yield flat(-5.4,[(47,-192),(47,-213.4),(36,-213.4)])
    for path in [[(-9,-35),(-9,-23),(25,-23),(25,.6),(32,.6),(32,4.7),(29,4.7)],
                 [(33,33.42),(34.5,33.42),(34.5,22),(32,22),(32,4.7)],
                 [(36,31.82),(34.5,31.82),(34.5,32.5)],
                 [(9.55,-31),(9.55,-23)], [(-14,-29.37),(-9,-29.37)],
                 [(29,-2.26),(25,-2.26)],[(42,-36.23),(26,-36.23),(26,-23)]]:
        yield flat(N,[strand.at(x,y) for x,y in path])
    for i,r in enumerate(rails):
        start = (20,-213.4) if i<2 else strand.at(-1,4.7)
        yield flat(r.z,[start,r.at(r.door,7.8),r.at(r.door,2.4)])
        yield flat(r.z,[r.at(x,3) for x in [-6,*r.joints[1:-1],133]])


if __name__=='__main__':
    check_walk(ROOT,routes(),site.names)
