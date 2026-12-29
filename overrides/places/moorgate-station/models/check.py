"""Walk the solid meshes and check track approaches for 150 m beyond each cap."""
from station import *
from tube_check import check_walk


def route(z,*ps):
    return [(*at(x,y),z) for x,y in ps]


def routes():
    for e in entries:
        yield [(*e.o,0),(*e.at(7,0),H),(*e.at(8,0),H),(*e.at(8,0)+at(0,-6),H)]
    yield route(H,(49,-6),(8,-6),(-1.35,-6),(-1.35,8))+[
        (*main.at(-1,.82),H),(*main.at(0,.82),H),(*main.at(30,.82),I),(*main.at(31,.82),I)]+route(I,(-1.35,43),(32,43))
    for j,e in enumerate(flights):
        yield route(I,(32,43))+[(*e.o,I),(*e.at(17,0),N)]+route(N,(32,bays[j]))
    for y in bays:
        for i,r in enumerate(rails[:2]):
            yield route(N,(32,y))+[(*r.at(r.t(y),2.4),levels[i])]
    yield route(H,(-1.35,-6),(-10,-6),(-32,-6),(-32,-17.54))+route(M,(-32,-21.54),(-32,-24.44))
    yield route(H,(0,-6),(0,-10))+route(U,(0,-22.5),(0,-32.5))+route(M,(0,-44),(0,-48),(-15,-48))
    for e in moor:
        yield [(*e.o,0),(*e.at(3,0),0)]+route(0,(-15,-49),(-32,-49),(-32,-55.5),(-31,-55.5),(-31,-54.68),(-30,-54.68))+[
            (*west.at(11,.82),M),(*west.at(12,.82),M)]+route(M,(-15,-55.5),(-15,-48))
    for y in (-34.4,-39.36,-48.48):
        yield route(M,(-15,-48),(-15,y),(-28,y))
    yield route(H,(35.8,-6),(35.8,2),(34.98,3),(34.98,4))+route(G,(34.98,20),(34.98,21),(35.8,28),(35.8,74))+route(N,(35.8,101),(35.8,103),(32,103))
    for y in gn_bays:
        yield [(*r.at(r.t(y),2.4),G) for r in rails[-2:]]
    for r,h in zip(rails,levels):
        yield [(*r.at(x,2.3),h) for x in (-6,*(x for x in r.joints if -6<x<133),133)]


def check_bores():
    # Bound the whole vault, including the bed and back wall, through the caps.
    footprints = []
    extensions = []
    for i,r in enumerate(rails):
        xs = sorted(set((-32,-7,*r.joints,134,159)))
        centre = [r.at(x,0) for x in xs]
        if i<2:
            # The two approaches towards Bank turn before the tangents meet.
            south,north = [
                ([(23.67,-51.82),(26.75,-91.7),(29.34,-131.62),(31.38,-166.56)],
                 [(5.75,218.86),(-.18,258.42),(-8.39,297.56),(-17.18,331.43)]),
                ([(37.89,-51.95),(38.98,-91.93),(41.22,-131.87),(43.62,-166.79)],
                 [(29.77,218.63),(20.5,257.52),(8.74,295.75),(-2.86,328.77)])][i]
            extended = s.LineString([*[at(*p) for p in south[::-1]],
                                     *centre[::1 if i else -1],*[at(*p) for p in north]])
        else:
            for k,adjacent in ((0,1),(-1,-2)):
                u = centre[k]-centre[adjacent]
                centre[k] = centre[k]+150*u/np.linalg.norm(u)
            extended = s.LineString(centre)
        shell = s.union_all([s.Polygon([r.at(a,-2.02),r.at(b,-2.02),
                                        r.at(b,5.42),r.at(a,5.42)])
                             for a,b in zip(xs,xs[1:])])
        for j,other in enumerate(footprints):
            if (j,i)==(3,4):  # Two edges of the same island.
                continue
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
