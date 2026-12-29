"""Sample the exported solids through each entrance, flight and platform."""
from station import *
from tube_check import check_walk


def route(z,*ps):
    return [(*p,z) for p in ps]


def routes():
    for e,length,w in heads:
        v = 1.35 if e is main else 0
        yield [(*e.at(0,v),0),(*e.at(length,v),H),(*e.at(length+2,v),H),(*e.at(length+3,0),H)]
    yield route(H,main.at(heads[0][1]+3,0),(65,-4),(65.5,-9.47))
    yield route(H,city.at(heads[2][1]+3,0),(38,4),(47,3.8),(61,1.8),(65,-3),(65.5,-9.47))
    yield route(H,cowper.at(heads[1][1]+3,0),(96,-51),(74.45,-42.67),(65.5,-12),(65.5,-9.47))
    yield route(H,(65.5,-9.47),gate.o)+route(T,gate.at(2.59,0),(73,-9.47),(73,-6),(81,-6),(81,-13),
            esc.at(-1,.82),esc.at(0,.82))+route(I,esc.at(28,.82),esc.at(29,.82),(81,-55),(66,-55))
    path = route(T,(81,-6),(93.95,-6),head.o)+route(S,head.at(3.6,0))
    for i in range(141):
        t = -i*np.pi/20
        path.append((*shaft.at(1.95*np.cos(t),1.95*np.sin(t)),S+(I-S)*i/140))
    yield path+route(I,(90.05,-11),(98,-11),(98,-49),(81,-49),(81,-55))
    for i,e in enumerate(stairs[:2]):
        yield route(I,(66,-55),e.o)+route(N,e.at(11,0),e.at(13,0))
    yield route(I,(73,-55),(73,-37),(62,-32),(62,-26))+route(G,(62,-13),(62,-11))
    for j,ys in enumerate(bays):
        for y in ys:
            yield [(*r.at(r.t(y),2.3),levels[j*2]) for r in rails[2*j:2*j+2]]
    for r,h in zip(rails,levels):
        yield [(*r.at(x,2.3),h) for x in (-6,*(x for x in r.joints if -6<x<133),133)]


def check_bores():
    # Bound the whole vault, including the bed and back wall, through the caps.
    footprints = []
    extensions = []
    for i,r in enumerate(rails):
        xs = sorted(set((-32,-7,*r.joints,134,159)))
        centre = [r.at(x,0) for x in xs]
        for k,adjacent in ((0,1),(-1,-2)):
            u = centre[k]-centre[adjacent]
            centre[k] = centre[k]+150*u/np.linalg.norm(u)
        extended = s.LineString(centre)
        shell = s.union_all([s.Polygon([r.at(a,-2.02),r.at(b,-2.02),
                                        r.at(b,5.42),r.at(a,5.42)])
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
