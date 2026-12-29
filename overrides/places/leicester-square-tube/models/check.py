"""Check all four stair mouths and the passages to both platforms on each line."""
from station import *
from tube_check import check_walk


def routes():
    def path(a,*pts):
        return [(*a.at(x,y),z) for x,y,z in pts]
    for (a,r,w,*_),(_,_,z) in zip(doors,entries):
        yield path(a,(0,0,z),(1,0,z),(9 if w==1.65 else r,0,H),(r+2,0,H))
    for a,r,z in banks:
        yield path(a,(-2,.825,H),(0,.825,H),(r,.825,z),(r+3,.825,z))
    for a,z,links in lines:
        yield path(a,(14,0,z),(58,0,z))
        for x in links:
            yield path(a,(x,-5.55,z),(x,5.55,z))
        for y in (-5.5,5.5):
            yield path(a,(-69,y,z),(69,y,z))
    for pts in [[(0,59),(0,67),(16,65),(16,34),(-22,34),(-22,24),(-18,24),(-18,16),(-12,19.4)],
                [(-48,33.7),(-55,33),(-55,24),(-22,24)],[(2,11.7),(16,11),(16,34)],[(-3,59),(0,59)]]:
        yield [(*p,H) for p in pts]


if __name__ == '__main__':
    check_walk(ROOT,routes(),names)
