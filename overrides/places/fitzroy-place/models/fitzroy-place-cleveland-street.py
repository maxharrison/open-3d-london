"""The flats of Fitzroy Place on Cleveland Street, on the east side of the garden.

OSM gives the plan and the survey the heights and the steps of the roof. No photo at hand shows the fronts. They follow the white flats on the
west side of the garden and are guessed. On the garden the walls stand back from the outline of OSM, which seems to go round the balconies.
block.py tells how u, v and z lie."""

from pathlib import Path

from block import Block, flats

OUTLINE = [(13.0, 67.6), (-2.5, 67.1), (-2.2, 54.3), (-.8, 54.4), (-.5, 43.95), (8.95, 44.15), (8.7, 53.6), (42.2, 54.2), (42.2, 62.3), (42.0, 74.3), (41.9, 81.3), (12.6, 81.2)]
STEPS = [(-9, 40, 60, 90, 51.6), (-9, 40, 40.3, 90, 58.8), (-9, 40, 36.0, 90, 63.4)]

HERE, POINT = Path(__file__).parent, (529293, 181685)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 27.62)
    flats(m, OUTLINE, STEPS)
    m.finish(HERE / f"fitzroy-place-cleveland-street{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
