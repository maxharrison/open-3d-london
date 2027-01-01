"""The flats of Fitzroy Place on Riding House Street, on the north side of the garden.

OSM gives the plan and the survey the heights and the steps of the roof. No photo at hand shows the fronts. They follow the white flats on the
west side of the garden and are guessed. On the garden the walls stand back from the outline of OSM, which seems to go round the balconies.
block.py tells how u, v and z lie."""

from pathlib import Path

from block import Block, flats

OUTLINE = [(-30.7, 106.4), (-30.5, 102.4), (-29.7, 86.4), (-17.2, 85.9), (-6.2, 85.4), (-6.1, 91.9), (5.4, 91.6), (5.5, 90.0), (40.1, 89.6), (38.5, 119.4), (20.9, 116.1)]
STEPS = [(-40, 80, 60, 130, 57.2), (-21.0, 87.0, -5.5, 109.5, 60.6)]

HERE, POINT = Path(__file__).parent, (529260, 181710)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 27.03)
    flats(m, OUTLINE, STEPS)
    m.finish(HERE / f"fitzroy-place-riding-house-street{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
