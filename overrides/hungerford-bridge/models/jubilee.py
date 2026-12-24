"""The Golden Jubilee Bridges. The three intermediate river fans follow the
railway piers. A split fan clears Brunel's south tower (photos 13 and 28)."""

import numpy as np

from thames import IRON, SIDES, bar, box, save, tube
from walks import floors

COLOURS = {"white": (0xF2F1E9, .13, .57), "concrete": (0xCEC8B8, 0, .82),
           "steel": (0x828B8E, .3, .43), "silver": (0xCCD2D2, .44, .35),
           "stone": (0xA19B88, 0, .8), "paving": (0x938B84, 0, .84),
           "dark": (0x535E61, .19, .68), "glass": (0x82969D, .23, .42)}


def crown(m, head, ends):
    """Pointed cap and two flared anchor plates, from photo 35."""
    x, y, h = head
    tube(m, "white", head, (x, y, h+2.39), .54, 7, .11)
    for side in SIDES:
        d = y+side*.32
        for sign in ends:
            m.hexa("white", [(x+sign*u, v, h+z) for v in (d-.105, d+.105)
                             for u, z in ((0, -.88), (2.47, -1.29), (2.34, -.97), (0, 1.26))])
        tube(m, "steel", (x, d, h+.59), (x, d+side*.19, h+.59), .195, 8)


def brace(m, x, y, q, far):
    """Triangulated shoe between the independent concrete foot and the iron pier."""
    foot = (x, y-5.4*q, 4.25)
    hub = (x, y-7.55*q, 8.36)
    if far:
        bar(m, "white", foot, hub, .5)
        return
    tube(m, "white", hub, foot, .235, 8)
    for v in ((x, y-2.05*q, 11.3), (x, y+1.92*q, 11.3), (x, y-9.65*q, 4.3),
              (x, y-9.35*q, 10.9)):
        bar(m, "white", hub, v, .235)
    for sign in SIDES:
        tube(m, "silver", (x, *hub[1:]), (x+sign*.36, *hub[1:]), .68, 10)
        tube(m, "white", (x+sign*.32, *hub[1:]), (x+sign*.46, *hub[1:]), .32, 8)
    box(m, "stone", x-1.52, x+1.52, *sorted((y-10*q, y-5.1*q)), 2.48, 4.28)


def stays(m, q, far):
    y = -25.1 if q < 0 else 24.65
    for x in (-128, *IRON[:3], 76.65, 87.85, IRON[3]):
        split = 70 < x < 90
        head = (x, y+.62*q, 35.35)
        if split:
            sign = -1 if x < 82 else 1
            feet = [(82.25 + sign*2.45, y+6.6*q, 5.1)]
            ends = (sign,)
            for i in ((0,) if far else (-1, 0, 1)):
                end = (82.25+sign*1.1+i*.48, y+14*q, 5.12)
                bar(m, "white", head, end, .5 if far else .14)
                if not far:
                    bar(m, "silver", end, np.add(end, .06*np.subtract(head, end)), .26)
        else:
            feet = [(x, y-5.4*q, 4.31)]
            if x == -128:
                feet.append((x, y+5.1*q, 4.5))
            else:
                brace(m, x, y, q, far)
            ends = SIDES
        for foot in feet:
            if far:
                bar(m, "white", foot, np.add(head, [0, 0, 2.35]), 1.03)
            else:
                tube(m, "white", foot, head, .56, 12, .4)
                tube(m, "silver", foot, np.add(foot, .02*np.subtract(head, foot)), .71, 10)
            if not split:
                tube(m, "stone", (x, foot[1], -6.5), foot, 2.12, 6 if far else 16, 1.68)
        if not far:
            crown(m, head, ends)
            if not split:
                # Paired backstays terminate on the railway pier, clear of the deck.
                for offset in (-.45, -.15, .15, .45):
                    bar(m, "white", (x+offset*.35, head[1], 35.68),
                        ((-126 if x == -128 else x)+offset, y-q*8.56, 10.87), .12)
        for sign in ends:
            for distance in ((4.5, 9.5, 14.5, 19.5, 24.5) if far else np.arange(2.45, 25, 2.45)):
                u = x+distance*sign
                if u > 155.8:
                    continue
                for side in ((1,) if far else SIDES):
                    end = (u, y+q*side*2.48, 11.53)
                    if far:
                        bar(m, "silver" if distance in (9.5, 19.5) else "white", head, end, .5)
                        continue
                    start = (x+sign*distance*.096, head[1]+q*side*.32, 34.56-distance*.016)
                    bar(m, "white", start, end, .105)
                    bar(m, "silver", end, np.add(end, .04*np.subtract(start, end)), .18)
                    # Deck-edge socket and pin.
                    axis = np.array([0, q*side, 0])
                    tube(m, "white", end-.23*axis, end+.12*axis, .215, 6)
                    tube(m, "steel", end+.11*axis, end+.16*axis, .102, 5)
    bar(m, "white", (76.65, y+.62*q, 35.35), (87.85, y+.62*q, 35.35), .5 if far else .2)
    centre = y+11.4*q
    tube(m, "stone", (82.25, centre, -6.5), (82.25, centre, 5.16), 6.15, 9 if far else 28)
    if not far:
        tube(m, "concrete", (82.25, centre, 4.07), (82.25, centre, 5.21), 6.24, 28)
        for sign in SIDES:
            bar(m, "white", (82.25+sign*2.45, y+6.6*q, 5.1),
                (82.25+sign*4.4, y+1.9*q, 11.23), .26)


def finish_deck(m, q):
    y = -25.1 if q < 0 else 24.65
    # Joints in the stone paving, staggered down the length of the bridge.
    def joint(a, b, u, v):
        r = np.array([(a, u, 11.986), (b, u, 11.986), (b, v, 11.986), (a, v, 11.986)])
        m.add("dark", r[[[0, 1, 2], [0, 2, 3]]])

    for i in range(10):
        v = y-2.1+i*.42
        joint(-158, 155.7, v, v+.009)
        for x in np.arange(-158+.45*(i%2), 155.7, .9):
            joint(x, x+.009, v+.009, v+.42)
    for j in SIDES:
        edge = y+j*1.94
        box(m, "concrete", -158, 155.7, edge-.25, edge+.25, 10.99, 11.26)
        box(m, "steel", -158, 155.7, edge-.027, edge+.027, 11.96, 12.003)
    for x in np.arange(-157.5, 155.7, 2.45):
        box(m, "concrete", x-.095, x+.095, y-1.74, y+1.74, 11.02, 11.2)


def approaches(m, q, far):
    # The two lift paths end at ground level, directly under their upper lobbies.
    x = 158.2 if q > 0 else 158
    y = 24.65 if q > 0 else -25.1
    foot = 5.18 if q > 0 else 5.14
    a, b = sorted((y-2.3*q, y-4.2*q))
    box(m, "steel", x-1.22, x+1.22, a, b, 3.7, 16.21)
    if not far:
        box(m, "dark", x-1.32, x+1.32, a-.11, b+.11, 16.16, 16.48)
        for side, level in ((-q, foot), (q, 11.98)):
            d = b if side > 0 else a
            box(m, "dark", x-.94, x+.94, d-.05, d+.05, level, level+2.46)
            for j in SIDES:
                u = x+j*.42
                box(m, "silver", u-.409, u+.409, d-.064, d+.064, level+.03, level+2.34)
        for j in SIDES:
            u = x+j*1.22
            box(m, "glass", u-.025, u+.025, a+.15, b-.15, foot+.18, 16.02)
    a, b = sorted((y-4.2*q, y-4.95*q))
    box(m, "paving", x-1.22, x+1.22, a, b, foot-.55, foot)
    if q > 0:
        for x, y, z in ((181, 30, 7.8),
                        (207, 29, 7.8), (232, 28, 7.8), (257, 27, 7.8)):
            box(m, "stone", x-.63, x+.63, y-.63, y+.63, 2, z)


def make(path, q, centre=(0, 0)):
    def build(m, far):
        floors(m, q, far)
        stays(m, q, far)
        approaches(m, q, far)
        if not far:
            finish_deck(m, q)

    save(path, COLOURS, build, centre)
