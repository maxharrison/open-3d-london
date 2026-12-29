"""Walk the exported solids from the pavement to both platform faces."""
from station import *
from tube_check import check_walk


def route(z,*ps):
    return [(*p,z) for p in ps]


def routes():
    yield (route(0,at(-121.79,128.2),at(-121.79,126),upper.at(-6,0),upper.o)
           +route(I,upper.at(long_run,0),at(-121,end_y),lower.at(-2,0),lower.at(-1,.825),lower.at(0,.825))
           +route(P,lower.at(17,.825),lower.at(18,.825),south.at(south.t(-56),4.5),south.at(south.t(-56),2.3)))
    for x in bays:
        yield [(*r.at(r.t(x),2.3),P) for r in rails]
    for r in rails:
        yield [(*r.at(x,2.3),P) for x in (-6,*(x for x in r.joints if -6<x<133),133)]


def check_bores():
    # Bound the whole vault, including the bed and back wall, through the caps.
    footprints = []
    extensions = []
    for i,r in enumerate(rails):
        xs = sorted(set((-32,-7,*r.joints,134,159)))
        centre = [r.at(x,0) for x in xs]
        # Sample the bends towards Old Street and King's Cross beyond each cap.
        west,east = [
            ([(-135.5,24.36),(-173.95,13.39),(-211.61,-.09),(-244.14,-12.99)],
             [(134.84,11.68),(174.57,7.07),(214.28,2.24),(249.01,-2.05)]),
            ([(-135.36,-4.04),(-174.67,-11.35),(-213.47,-21.05),(-247.07,-30.86)],
             [(135.49,-.54),(175.44,-2.62),(215.31,-5.78),(250.15,-9.17)])][i]
        extended = s.LineString([*[at(*p) for p in west[::-1]],
                                 *centre[::1 if i else -1],*[at(*p) for p in east]])
        shell = s.union_all([s.Polygon([r.at(a,-2.02),r.at(b,-2.02),
                                        r.at(b,back+.12 if i==0 else 5.42),r.at(a,back+.12 if i==0 else 5.42)])
                             for a,b in zip(xs,xs[1:])])
        for j,other in enumerate(footprints):
            gap = extended.distance(extensions[j])
            if gap<3.82:
                assert abs(levels[i]-levels[j])>=4.4-1e-6,(platforms[i],platforms[j])
            plan = shell.distance(other)
            vertical = abs(levels[i]-levels[j])-(4.57+1.58)
            assert max(plan,vertical)>.1,(platforms[j],platforms[i],plan,vertical)
            print(platforms[j],platforms[i],f'{plan:.3f} m in plan')
        footprints.append(shell)
        extensions.append(extended)


if __name__=='__main__':
    check_bores()
    check_walk(ROOT,routes(),names)
