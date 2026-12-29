"""Walk the solid meshes and check track approaches for 150 m beyond each cap."""
from station import *
from tube_check import check_walk


def routes():
    yield [(94.94,-40.59,.1),(94.94,-42.2,.1),(*third.o,.1),
           (*third.at(7,0),-3.75),(*third.at(8.6,0),-3.75),
           (*third.at(15.6,0),H),(76,-42.2,H),(76,-35,H),(82,-35,H)]
    yield [(*upper.at(-3,6.51),0),(*upper.at(-3,.82),0),(*upper.at(0,.82),0),
           (*upper.at(15.65,.82),H),(*upper.at(20,.82),H),(82,-55,H),(76,-55,H),(76,-35,H),(82,-35,H),
           (*main.at(-2,0),H),(*main.at(-1,.82),H),(*main.at(0,.82),H),
           (*main.at(16.5,.82),L),(38,-35,L),(*at(-24,0),L),(*last.o,L),
           (*last.at(10,0),X),(*at(13,0),X)]
    yield [(*suburban.at(.1,0),-3.046),(*suburban.at(10,0),H),(*suburban.at(23,0),H),(68,-31,H),(68,-35,H)]
    for r in rails[:2]:
        yield [(*at(13,0),X),(*r.at(r.centre+r.sign*13,2.3),X)]
    yield [(82,-35,H),(*east.at(-2,0),H),(*east.at(-1,.82),H),(*east.at(0,.82),H),
           (*east.at(19,.82),L),(*east.at(23,0),L),(*ca(-65,8),L)]
    for j,e in enumerate(banks):
        yield [(*ca(-65,8),L),(*e.at(-9,0),L),(*e.at(-2,.82),L),(*e.at(0,.82),L),
               (*e.at(31,.82),V),(*e.at(34,0),V),(*ca(25,centres[j]),V)]
        for sign in (-1,1):
            k = 2*j+int(sign>0)
            h = levels[k+2]
            yield [(*ca(4,centres[j]),V),(*ca(4,centres[j]+sign*2.55),V),
                   (*ca(4,offsets[k]-sign*5.3),h),(*ca(4,offsets[k]-sign*2.3),h)]
    for path in walkways:
        yield [(*at(-24,0),L),*[(x,y,L) for x,y in path]]
    for path in ties:
        yield [(x,y,L) for x,y in path]
    yield [(*at(13,0),X),(*at(40,7),X)]
    for r in rails[:2]:
        yield [(*at(40,7),X),(*r.at(r.centre+r.sign*40,2.3),X)]
    for r,h in zip(rails,levels):
        yield [(*r.at(x,2.3),h) for x in (-6,*(x for x in r.joints if -6<x<133),133)]


def check_bores():
    # Bound the whole vault, including the bed and back wall, through the caps.
    footprints = []
    # Sampled approach profiles from the OSM network and the page solver.
    # North of P1 and P2 continue along ways 537699409 and 230065330.
    approaches = [
        ([(-51.63, -79.77, 2.62), (-76.47, -96.56, 2.62), (-102.33, -111.77, 2.62), (-128.24, -126.88, 2.62), (-154.65, -143.12, 2.62)],
         [(47.95, 128.71, 2.62), (45.74, 152.23, 2.62), (38.8, 173.38, 2.62), (22.62, 207.33, 2.62), (7.88, 232.73, 2.62), (-18, 270, 2.62)]),
        ([(56.36, 126.14, 2.62), (53.08, 152.73, 2.62), (45.52, 178.05, 2.62), (28.28, 214.34, 2.62), (6, 248, 2.62)],
         [(-62.58, -95.8, 2.62), (-88.48, -110.95, 2.62), (-114.39, -126.06, 2.62), (-140.03, -141.63, 2.62), (-165.88, -158.74, 2.62)]),
        ([(278.74, 78.65, -5.51), (298.27, 101.43, -5.42), (318.16, 123.89, -5.69), (339.11, 145.35, -6.15), (362.15, 166.08, -6.76)],
         [(64.48, -49.47, -5.35), (34.98, -54.72, -4.81), (5.01, -55.69, -4.49), (-24.92, -53.86, -4.3), (-55.62, -49.57, -4.19)]),
        ([(52.61, -34.32, -10.22), (28.43, -52.06, -10.74), (5.6, -71.51, -11.01), (-16.36, -91.95, -11.13), (-38.4, -113.75, -11.14)],
         [(274.51, 82.92, -10.19), (301.57, 95.87, -10.52), (328.97, 108.08, -10.46), (356.62, 119.71, -10.18), (385.42, 131.19, -9.73)]),
        ([(228.18, 68.64, -10.19), (254.05, 83.83, -10.57), (280.24, 98.47, -10.64), (306.78, 112.45, -10.51), (334.56, 126.2, -10.23)],
         [(6.98, -49.84, -10.24), (-16.3, -68.72, -10.82), (-37.78, -89.66, -11.2), (-58.14, -111.69, -11.47), (-78.37, -135.18, -11.68)]),
        ([(31.94, -4.7, -8.38), (2.54, -10.49, -8.38), (-27.41, -11.91, -8.38), (-57.34, -10.18, -8.38), (-87.98, -5.51, -8.38)],
         [(254.34, 111.2, -8.43), (278.31, 129.23, -8.59), (301.93, 147.72, -8.82), (325.89, 165.77, -9.09), (351.32, 183.51, -9.4)]),
    ]
    extensions = []
    for i,(r,row,(before,after)) in enumerate(zip(rails,tracks(),approaches)):
        xs = sorted(set((-32,-7,*r.joints,134,159)))
        points = np.array(row['points'])-[*ORIGIN,0]
        profile = np.vstack([before[::-1],points,after])
        extended = s.LineString(profile)
        assert extended.project(s.Point(points[0]))>=150
        assert extended.length-extended.project(s.Point(points[-1]))>=150
        shell = s.union_all([s.Polygon([r.at(a,-2.02),r.at(b,-2.02),
                                        r.at(b,5.42),r.at(a,5.42)])
                             for a,b in zip(xs,xs[1:])])
        for j,other in enumerate(footprints):
            path = extensions[j]
            for cross in s.get_parts(extended.intersection(path)):
                if not cross.is_empty:
                    z = extended.interpolate(extended.project(cross)).z
                    h = path.interpolate(path.project(cross)).z
                    assert abs(z-h)>=4.4,(i+1,j+1,z,h)
                    print('crossing',i+1,j+1,round(abs(z-h),3))
            plan = shell.distance(other)
            vertical = abs(levels[i]-levels[j])-(4.57+1.58)
            assert max(plan,vertical)>.1,(platforms[j],platforms[i],plan,vertical)
            print(platforms[j],platforms[i],f'{plan:.3f} m in plan')
        footprints.append(shell)
        extensions.append(extended)


if __name__=='__main__':
    check_bores()
    check_walk(ROOT,routes(),names)
