"""The furniture of the plaza at Old Street: steel bollards, black lamp columns, slatted seats round a planted bed with two
young trees, a run of benches in front of the hire bikes and the dark stone benches that face the station. The places were
measured in three photos. Their cameras were solved together against the outlines of the enclosure, the vent and the screens
in OSM, and not against the model of the station, whose canopy is wider than in the photos. Places are good to about 0.5 m
near a camera and 1 to 2 m further away. Each group is a file of its own, so that it stands on the ground at its own place."""

from pathlib import Path

import numpy as np

from kit import Model

HERE = Path(__file__).parent
LOOKS = {"steel": (0xb4b7b9, .7, .35), "band": (0x17181a, .1, .6), "stone": (0x2f3032, 0, .85),
         "top": (0x55565a, 0, .7), "wood": (0x8d857a, 0, .85), "lamp": (0xdfe3e2, 0, .3), "leaf": (0x34421f, 0, 1)}
# Metres to the east and north of E532000 N182000.
WEST = [(711.0 + .35 * k, 494.1 - 1.44 * k) for k in range(5)]
# The kerb line of two photos. The middle part is hidden behind people in both.
KERB = np.array([(748.5, 524.4), (752.9, 519.1), (757.6, 512.2), (762.4, 509.2)])
LAMP = (0, 0)
# The paving lies this much above the ground that a model stands on.
PAVING = .14


class Group:
    """A full and a simple model round one point. The simple one is also what a person walks into."""
    def __init__(self, name, at):
        self.name, self.at, self.full, self.far = name, np.array(at, float), Model(LOOKS), Model(LOOKS)

    def ring(self, points):
        return np.asarray(points, float) - self.at

    def round(self, name, at, radius, y0, y1, sides=14, far=True):
        for model, n in ((self.full, sides), (self.far, 6))[:1 + far]:
            turn = (np.arange(n) + .5) * 2 * np.pi / n
            model.prism(name, self.ring(at) + radius * np.column_stack([np.cos(turn), np.sin(turn)]), y0, y1)

    def block(self, a, b, width, height, slats=False, name="stone", top="top", under=-1.2):
        """A seat from a to b with its middle on that line. A slatted one has boards across, on a block that narrows down."""
        a, b = self.ring(a), self.ring(b)
        along = (b - a) / np.linalg.norm(b - a)
        side = np.array([-along[1], along[0]]) * width / 2
        box = lambda p, q, w: [p - side * w, q - side * w, q + side * w, p + side * w]
        self.far.prism(name, box(a, b, 1), under, height, "wood" if slats else top)
        if not slats:
            self.full.prism(name, box(a, b, 1), under, height - .1)
            self.full.prism(top, box(a, b, 1.02), height - .1, height)
            return
        deck = height - .11
        self.full.hexa(name, [(x, y, -z) for y, w in ((under, .8), (deck, 1)) for x, z in box(a, b, w)])
        count = max(2, round(width / .12))
        # The boards run along the seat, with gaps between them.
        for k in range(count):
            mid = side * (2 * (k + .5) / count - 1)
            half = side / count * .78
            self.full.prism("wood", [a + mid - half, b + mid - half, b + mid + half, a + mid + half], deck, height)

    def save(self):
        for model in (self.full, self.far):
            for parts in model.tris.values():
                for tris in parts:
                    tris[..., 1] += PAVING
        self.full.save(HERE / f"{self.name}.glb")
        self.far.save(HERE / f"{self.name}-far.glb")


def bollards(name, places):
    group = Group(name, np.mean(places, axis=0))
    for at in places:
        group.round("steel", at, .15, -1.2, 1.12)
        for low, high in ((.08, .15), (.96, 1.03)):
            group.round("band", at, .156, low, high, far=False)
    group.save()


bollards("bollards-west", WEST)
far = np.r_[0, np.linalg.norm(np.diff(KERB, axis=0), axis=1).cumsum()]
row = np.column_stack([np.interp(np.linspace(0, far[-1], 15), far, KERB[:, i]) for i in (0, 1)])
bollards("bollards-north", row[:8])
bollards("bollards-east", row[8:])

lamp = Group("lamp-column", LAMP)
lamp.round("band", LAMP, .15, -1.2, 3.2, 12)
lamp.round("band", LAMP, .125, 3.2, 4.4, 12)
lamp.round("steel", LAMP, .13, 4.05, 4.12, 12, far=False)
lamp.round("lamp", LAMP, .105, 4.4, 5.05, 12)
lamp.round("band", LAMP, .125, 5.05, 5.15, 12)
lamp.save()

# The photo shows the western end and the south side of the bed. The north side and the east end are guesses.
bed = Group("planter", (717, 495.6))
bed.block((716, 495.75), (723.6, 495.75), 1.7, .1, name="leaf", top="leaf")
bed.block((715.3, 494.75), (715.3, 495.75), .55, .48)
bed.block((715, 496.75), (716.3, 496.75), .7, .43)
for x in (717.6, 719.6, 721.6):
    bed.block((x, 496.95), (x + 1.4, 496.95), .65, .43)
for x in (715.8, 717.5, 719.2, 720.9):
    bed.block((x, 494.35), (x + 1.4, 494.35), .62, .47, slats=True)
bed.block((712.2, 495.75), (713.8, 495.75), .75, .47, slats=True)
bed.block((712.4, 494.5), (714.2, 494.5), .5, .47, slats=True)
bed.block((712.4, 493.35), (713.3, 493.35), .6, .48)
# Two young trees, each a stem and a rough crown of a few balls.
rng = np.random.default_rng(4)
for x, y, top in ((719.6, 495.7, 4.7), (721.2, 496.1, 4.4)):
    bed.round("wood", (x, y), .05, 0, top - 1.6, 6)
    for k in range(5):
        turn, size = k * 2 * np.pi / 5 + x, .75 if k else .9
        mid = bed.ring((x, y)) + (.45 * np.array([np.cos(turn), np.sin(turn)]) if k else 0)
        mid = np.array([mid[0], top - size - (.35 + .28 * (k % 3) if k else 0), -mid[1]])
        up, round_ = np.linspace(0, np.pi, 6), np.arange(8) * np.pi / 4
        ball = np.array([[(np.sin(u) * np.cos(v), np.cos(u), np.sin(u) * np.sin(v)) for v in round_] for u in up])
        ball[1:-1] *= rng.uniform(.88, 1.1, (4, 8, 1))
        ball = mid + size * ball
        a, b = ball[:-1], ball[1:]
        c, d = np.roll(a, -1, axis=1), np.roll(b, -1, axis=1)
        tris = np.concatenate([np.stack([a, c, d], 2)[1:].reshape(-1, 3, 3), np.stack([a, d, b], 2)[:-1].reshape(-1, 3, 3)])
        bed.full.add("leaf", tris)
        bed.far.add("leaf", tris)
bed.save()

# Seats with and without a back, and a narrow shelf behind them at the height of a table.
RUN = np.array([(716.4, 480.9), (720.2, 480.7), (724.8, 480.6), (729.3, 481.9), (734.6, 485.8)])
run = Group("bench-run", RUN.mean(0))
for k, (a, b) in enumerate(zip(RUN, RUN[1:])):
    along = (b - a) / np.linalg.norm(b - a)
    out = np.array([along[1], -along[0]])  # To the south, where the bikes are.
    a, b = a + along * .1, b - along * .1
    run.block(a, b, .6, .47)
    p, q = run.ring(a + out * .55), run.ring(b + out * .55)
    run.full.prism("wood", [p - out * .2, q - out * .2, q + out * .2, p + out * .2], .82, .88)
    run.far.prism("stone", [p - out * .2, q - out * .2, q + out * .2, p + out * .2], -1.2, .88, "wood")
    for f in (.06, .5, .94):
        c = p + (q - p) * f
        run.full.prism("band", [c - along * .04 - out * .12, c + along * .04 - out * .12, c + along * .04 + out * .12,
                                c - along * .04 + out * .12], -1.2, .82)
    if k % 2 == 0:
        for j in range(4):
            c, d = (run.ring(a + (b - a) * (.12 + .19 * j + e)) + out * .24 for e in (0, .175))
            run.full.prism("wood", [c - out * .03, d - out * .03, d + out * .03, c + out * .03], .47, .8)
run.save()

# The bench is in two parts, with a way through to the station between them. Its northern end is outside every photo.
arc = Group("stone-benches", (738, 492))
for line in ([(735.8, 501.0), (736.7, 499.5), (737.9, 497.6)],
             [(739.0, 489.2), (739.1, 488.0), (739.7, 487.0), (740.5, 486.2), (741.6, 485.5)]):
    for a, b in zip(line, line[1:]):
        arc.block(a, b, .62, .45, top="stone")
arc.save()
