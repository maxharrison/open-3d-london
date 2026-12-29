"""The hotel on the north corner of Great Russell Street and Bloomsbury Street, late Victorian: red brick with stone bays, a
porch of granite and a slim round corner under a ribbed dome.
OSM way/28416536 gives the plan with the two round corners. The 1 m survey gives the cornice at 45.4 m above the sea, the slope
up to 50.6 m, the block at 52.5 m, the flat roof of 47.4 m in Bloomsbury Street and the yard at 30.5 m, with the ground at
26.05 m. The photo of Great Russell Street gives the order of the bays, the porch and the materials, and OSM the middle of the
porch. A camera fitted to a photo of Bloomsbury Street gives the round corner and its dome. The floors are as high as in the
hotel opposite, which fits that photo, and five low ones beside the round corner. The chimneys, which the survey cuts off, come from the photo from the air of July 2026.
Not in any photo, so guessed and kept plain: the front to Bloomsbury Street, the yard and the west side. The places of the
windows in Great Russell Street are read by eye."""
from pathlib import Path

import numpy as np
import shapely as s
from fronts import (BAND, CORNICE, FOOT, ROWS, TALL, Axis, Hotel, attic, bay, ccw, chimney, cornice, dormers, drum, flat, floors,
                    ground, loft, rail, round_bay, shift, wall)

E0, N0, LIFT = 529978, 181549, .32
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
SW, SE = p(966.4, 527.4), p(987.04, 534.89)
SOUTH = Axis(SW, SE)                                        # Great Russell Street, x from the west
EAST = Axis(p(990.46, 554.34), p(973.7, 578.19))            # Bloomsbury Street, x from the round bay to the north
SHORT = Axis(p(995.79, 543.3), p(992.67, 550.09))           # The short front between the two round corners
TOWER, RADIUS = p(995.08, 541.11), 2.61
ROUND = p(990.2, 551.52)
DOOR = 15.1
BACK = 1.1                                                  # The front stands back beyond x = 23.4
OUTLINE = [p(*q) for q in ((966.4, 527.4), (987.04, 534.89), (988.1, 536.41), (993.59, 538.7), (995.79, 543.3), (992.67, 550.09), (990.46, 554.34),
                           (973.7, 578.19), (967.46, 573.02), (969.66, 569.67), (976.47, 559.26), (977.54, 559.71), (978.52, 557.59), (956.94, 548.46),
                           (957.89, 546.3), (958.8, 544.5), (960.66, 545.35), (964.31, 537.08), (962.29, 536.29))]
PARAPET = 21.4
FIVE, EAVE = [5.0, 8.5, 11.35, 14.3, 17.2], 19.7            # Where the front stands back it has five low floors, and no cornice


def porch(m, w, far):
    """Granite columns, an arched niche over them and a balcony. The doors stand close behind."""
    c, half, deep = DOOR, 2.2, 1.5
    w.relief("iron", s.box(c-half, FOOT, c+half, 4.5), 0, .04, "none")
    w.relief("glass", s.box(c-1.5, .2, c+1.5, 2.8), .04, .07, "none")
    shape = s.box(c-half, 4.5, c+half, 8.0)
    hole = w.opening(c, 1.15, 5.3, 7.3, True, 4 if far else 10)
    w.relief("grey", shape.difference(hole), .02, deep)
    w.relief("iron", hole, .02, .3, "none")
    for x in (-half+.05, half-.05):
        w.box("grey", c+x-.3, c+x+.3, FOOT, 4.5, .02, .55, (0,))
        if far:
            w.box("grey", c+x-.25, c+x+.25, FOOT, 4.5, deep-.5, deep, (0,))
        else:
            w.box("grey", c+x-.36, c+x+.36, FOOT, .35, deep-.72, deep, (0,))
            w.lathe("grey", c+x, deep-.36, [(.33, .35), (.27, .55), (.25, 3.9), (.34, 4.1), (.38, 4.5)], 12)
    flat(m, "grey", s.Polygon([SOUTH.at(c+x, d) for x, d in ((-half, .02), (half, .02), (half, deep), (-half, deep))]), 4.5, True)
    w.box("grey", c-half-.15, c+half+.15, 7.95, 8.2, .02, deep+.18)
    if far:
        return
    for x in (-.5, .5):
        w.box("white", c+x-.05, c+x+.05, .1, 2.9, .04, .12, (0, 1, 4))
    w.box("grey", c-half-.1, c+half+.1, 5.0, 5.25, deep-.05, deep+.14, (4,))
    w.relief("stone", w.opening(c, 1.4, 5.3, 7.55, True).difference(w.opening(c, 1.15, 5.2, 7.3, True)), deep, deep+.1)
    for x in (-1.7, 1.7):                                   # Two stone lumps for the lions, and two lamps
        w.box("stone", c+x-.22, c+x+.22, 8.2, 9.0, deep-.8, deep-.1, (0,))
        w.bump("stone", c+x, 9.05, .24, deep-.45, .3, 6)
        w.box("iron", c+x*.65-.035, c+x*.65+.035, 8.2, 10.0, deep-.2, deep-.13, (0,))
        w.box("iron", c+x*.65-.16, c+x*.65+.16, 10.0, 10.5, deep-.32, deep)
    w.box("iron", c-half, c+half, 9.0, 9.06, deep-.05, deep+.01)


def middle(w, far):
    """The windows of three lights in stone over the porch."""
    for h in ROWS[1:]:
        if not far:
            w.relief("stone", s.box(DOOR-1.95, h-.25, DOOR+1.95, h+TALL+.35).difference(s.union_all([s.box(DOOR+x-.43, h, DOOR+x+.43, h+TALL) for x in (-1.2, 0, 1.2)])), 0, .1)
        else:
            w.relief("stone", s.box(DOOR-1.95, h-.25, DOOR+1.95, h+TALL+.35), 0, .06, "none")
        for x in (-1.2, 0, 1.2):
            w.relief("glass", s.box(DOOR+x-.43, h, DOOR+x+.43, h+TALL), 0, .08 if far else .03, "none")
            if not far:
                w.relief("white", s.box(DOOR+x-.43, h+1, DOOR+x+.43, h+1.07), .03, .05, "none")
        w.box("stone", DOOR-2.05, DOOR+2.05, h+TALL+.35, h+TALL+.5, 0, .25, (4,))


def build(far=False):
    m = Hotel(far, LIFT)
    outline = s.Polygon(OUTLINE).buffer(0)
    at = SOUTH.at
    # The parts: a wing along each street and a taller block behind, round a low yard
    box = lambda x0, x1, d0, d1: s.Polygon([at(x0, d0), at(x1, d0), at(x1, d1), at(x0, d1)])
    along = lambda ax, x0, x1, deep: s.Polygon([ax.at(x0, .0), ax.at(x1, .0), ax.at(x1, -deep), ax.at(x0, -deep)])
    gap = 0 if far else .3
    main = [at(0, 0), at(23.4, 0), at(23.4, -11.4), at(1.25, -11.4), at(1.34, -9.81), at(-.83, -9.76)]
    corner = [at(23.4, -BACK), at(31.2, -BACK), SHORT.at(0, 0), SHORT.at(7.4, 0), at(23.4, -11.6)]
    m.prism("brick", shift(main, [-gap, 0, 0, 0, 0, 0]), FOOT, CORNICE, "slate")
    m.prism("brick", main, CORNICE-.1, PARAPET, "slate")
    m.prism("brick", shift(corner, [-gap, 0, -gap, 0, 0]), FOOT, EAVE, "slate")
    block = box(2.4, 14.0, -23.4, -11.4).intersection(outline)
    east = along(EAST, -1.5, 29.15, 8.6).intersection(outline.buffer(.1))
    for part, h in ((east.difference(along(EAST, -3, 31, gap)) if gap else east, PARAPET), (block, 24.0)):
        part = max(s.get_parts(part), key=lambda q: q.area)
        m.prism("brick", ccw(part.simplify(.05).exterior.coords[:-1]), FOOT, h, "slate")
    south = s.union_all([s.Polygon(main), s.Polygon(corner)])
    low = outline.difference(s.union_all([south, east, block]).buffer(.02, join_style="mitre"))
    for q in s.get_parts(low):
        if q.area > 3:
            m.prism("brick", list(q.simplify(.05).exterior.coords)[:-1], FOOT, 4.4, "slate")
    # The slate slopes: on the south wing towards the street, and round the block
    loft(m, "slate", main, PARAPET, shift(main, [-3.2, 0, 0, 0, 0, 0]), 24.55, "slate")
    loft(m, "slate", corner, EAVE, shift(corner, [-3.4, -3.6, -3.2, 0, 0]), 24.5, "slate")
    ring = ccw([at(2.4, -23.3), at(14, -23.3), at(14, -11.3), at(2.4, -11.3)])
    loft(m, "slate", ring, 24.0, shift(ring, -1.2), 26.45, "slate")
    m.prism("brick", [at(15.5, -12.3), at(22.5, -12.3), at(22.5, -9.2), at(15.5, -9.2)], 24, 28.1, "slate")
    m.prism("brick", [at(22, -19.5), at(26, -19.5), at(26, -15.5), at(22, -15.5)], 20, 28.3, "slate")

    # Great Russell Street
    w = wall(m, at(0, 0), at(23.4, 0))
    spots = [(x, h, hood) for x in (1.9, 4.6, 11.2, 18.4) for h, hood in zip(ROWS, (None, None, "point", None))]
    floors(w, "brick", spots, far)
    ground(w, [(.8, 3.4, "shop"), (4.0, 5.4, "arch"), (7.2, 8.8, "arch"), (10.6, 12.2, "arch"), (18.0, 19.4, "arch"), (20.4, 21.8, "arch")], far)
    bay(m, SOUTH, 8.0, far, 1.8, hoods=("point", None, None, None))
    bay(m, SOUTH, 21.2, far, 1.7, hoods=("point", None, None, None))
    middle(w, far)
    porch(m, w, far)
    cornice(w, -.2, 23.5, far)
    attic(w, [1.9, 4.6, 11.2, 14.2, 16.0, 18.4], far, hi=PARAPET)
    if not far:
        for x in np.arange(10.6, 19.6, 1.2):
            w.box("stone", x-.15, x+.15, 18.1, 18.7, -.1, .5, (4,))
    # The canopy of the restaurant
    w.box("iron", .6, 3.6, 3.35, 3.5, 0, 1.9)
    side = wall(m, at(23.4, 0), at(23.4, -BACK))
    side.relief("grey", s.box(0, FOOT, BACK, BAND), -.1, .02, "none")
    w = wall(m, at(23.4, -BACK), at(31.2, -BACK))
    floors(w, "brick", [(x, h, None) for x in (1.7, 4.1) for h in FIVE], far, hi=EAVE, rows=FIVE)
    ground(w, [(1.0, 2.4, "arch"), (3.4, 4.8, "arch")], far)
    w.box("stone", 0, w.width, EAVE-.15, EAVE+.05, -.2, .15)
    dormers(w, [1.3, 3.1], far, EAVE-.2, 1.2)
    chimney(m, SOUTH, 28.4, -BACK-1.2, 1.6, 1.3, 20, 25.4, far)
    for x in (.8, 6.6, 12.9, 17.4, 22.6):
        chimney(m, SOUTH, x, -1.3, 2.6, 1.1, 21, 26.2, far)
    dormers(wall(m, at(0, 0), at(23.4, 0)), [3.4, 10, 15.2, 20.2], far, PARAPET)

    # Bloomsbury Street, plain
    for ax, x1, n in ((SHORT, 7.4, 2), (EAST, 29.15, 9)):
        w = wall(m, ax.at(0, 0), ax.at(x1, 0))
        first = 1.8 if ax is EAST else 1.9
        step = (x1-first*1.6)/(n-1) if ax is EAST else 2.7
        cols = [first+k*step for k in range(n)]
        floors(w, "brick", [(x, h, None) for x in cols for h in ROWS], far, plain=True)
        ground(w, [(x-.7, x+.7, "arch") for x in cols], far)
        if ax is EAST:
            cornice(w, 0, x1, far)
            attic(w, cols, far, hi=PARAPET, plain=True)
        else:
            w.relief("brick", s.box(0, CORNICE-.8, x1, EAVE), -.25, 0, "none")
            w.box("stone", 0, x1, EAVE-.15, EAVE+.05, -.2, .15)
    north = wall(m, p(973.7, 578.19), p(967.46, 573.02))
    north.box("stone", 0, north.width, PARAPET-.12, PARAPET+.05, -.2, .02, (4,))

    # The slim round corner with its dome, and the rounded bay
    def street(centre, r):
        def seen(t):
            q = np.array(centre) + (r+.2)*np.array([np.cos(t), np.sin(t)])
            return (SOUTH.of(q)[1] > -BACK+.2 and SOUTH.of(q)[0] > 28) or SHORT.of(q)[1] > .3
        return seen
    drum(m, TOWER, RADIUS, [(h, 1.8) for h in FIVE[:4]] + [(18.0, 1.7), (20.3, 1.1)], 17.3, 22.1, 25.5, far, street(TOWER, RADIUS), 12, True)
    n = 6
    for r, y0, y1 in ((.55, 25.3, 26.0), (.2, 26.0, 26.5)):
        m.prism("lead", [(TOWER[0]+r*np.cos(t), TOWER[1]+r*np.sin(t)) for t in np.arange(n)*2*np.pi/n], y0, y1)
    k = 12 if far else 24
    body = round_bay(m, ROUND, 2.75, BAND, CORNICE-.6, far, "stone", k)
    round_bay(m, ROUND, 2.8, FOOT, BAND, far, "grey", k)
    round_bay(m, ROUND, 3.3, CORNICE-.55, CORNICE, far, "stone", k)
    round_bay(m, ROUND, 2.75, CORNICE-.1, PARAPET, far, "brick", k)
    flat(m, "stone", s.Point(ROUND).buffer(3.25, quad_segs=k//4), CORNICE-.55, True)
    flat(m, "slate", s.Point(ROUND).buffer(2.7, quad_segs=k//4), PARAPET+.02)
    for j in range(k):
        t = (j+.5)*2*np.pi/k
        q = np.array(ROUND) + 2.9*np.array([np.cos(t), np.sin(t)])
        if EAST.of(q)[1] < .3 and SHORT.of(q)[1] < .3 or (not far and j % 2):
            continue
        q = wall(m, body[j], body[(j+1) % k])
        for h in ROWS:
            hole = s.box(q.width/2-.3, h, q.width/2+.3, h+TALL)
            if not far:
                q.relief("white", hole.buffer(.05, join_style="mitre"), 0, .03, "none")
            q.relief("glass", hole, 0, .05, "none")

    # Railings, where OSM has them
    w = wall(m, at(0, 0), at(34, 0))
    rail(w, 4.0, DOOR-2.2, 1.4, far)
    rail(w, DOOR+2.2, 33.4, 1.2, far)
    q = wall(m, at(4.0, .1), at(4.0, 1.4))
    rail(q, 0, q.width, 0, far)
    line = [at(33.4, 1.2), at(34.9, -.2), at(35.2, -2.4), SHORT.at(1.5, 1.3), SHORT.at(7.0, 1.3), SHORT.at(7.6, .1)]
    for a, b in zip(line, line[1:]):
        q = wall(m, a, b)
        rail(q, 0, q.width, 0, far)
    return m.finish()


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "radisson-great-russell-street.glb")
    build(True).save(here / "radisson-great-russell-street-far.glb")
