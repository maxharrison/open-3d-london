"""Join the hand-made models of bridges to the road decks. The deck keeps its road, pavements, kerbs and markings, and
the model brings everything else. overrides/docs/MODELS.md has the rules."""

import json
import os
import sys
from pathlib import Path

import numpy as np
import shapely as s

from models import ENTRIES, require, triangles
from scenery import features

SECTIONS = Path("data/build/decks.json")
# Metres between the sections of a deck that SECTIONS lists.
STEP = 5
# A model stays this far below the road, and leaves this much room above it.
BELOW = .1
ROOM = 2.4
# The face of a parapet can lean over the deck by this much.
INSIDE = .15
# A parapet stands within this distance of the edge of the deck, and rises this high above the road.
REACH = .8
PARAPET = .8
# A model can stand on the deck beside the road, and leaves this much room to walk on one side.
WALK = 1.5


def outlines(origin):
    """The mapped outlines of bridges by their OSM ID, in the coordinates of the tiles."""
    return {f"way/{tags['osm_way_id']}" if tags.get("osm_way_id") else f"relation/{tags['osm_id']}":
            s.transform(geom.buffer(0), lambda xy: (xy - origin) * [1, -1]) for tags, geom in features("bridges")}


def stretch(deck, outline):
    """The part of a deck on a bridge. The deck can be wider than the outline, so go by the length of its roads."""
    lines = s.MultiLineString([xy for xy, _ in deck.lines]).intersection(outline)
    if lines.length < .5 * outline.length / 2:
        return s.Polygon()
    return deck.area.intersection(lines.buffer(20, cap_style="flat").union(outline.buffer(.1)))


class Span:
    """All the decks on one bridge, because each side of a wide road can have its own."""
    def __init__(self, decks, outline):
        found = [(deck, on) for deck in decks if (on := stretch(deck, outline)).area]
        self.decks, self.parts = [deck for deck, _ in found], [on for _, on in found]
        # Two decks side by side can leave a slit between them.
        self.on = s.union_all(self.parts, grid_size=.01).buffer(.5, join_style="mitre").buffer(-.5, join_style="mitre")
        self.mouths = [mouth for deck in self.decks for mouth in deck.mouths]
        self.stairs = s.union_all([opening for deck in self.decks for opening in deck.openings])
        # Other decks that join it from the side.
        self.beside = [deck for deck in decks if deck not in self.decks and deck.area.dwithin(self.on, .15)]

    def field(self, xy):
        """The height of the road, on the nearest deck."""
        away = [s.distance(part, s.points(xy)) for part in self.parts]
        return np.choose(np.argmin(away, axis=0), [deck.field(xy) for deck in self.decks])


def section(span, point, across):
    """The left edge, the middle and the right edge of a bridge where a line crosses it, with the road's height."""
    line = s.LineString([point - 40 * across, point + 40 * across])
    parts = [part for part in s.get_parts(line.intersection(span.on)) if part.length > 2]
    if not parts:
        return None
    part = min(parts, key=lambda part: part.distance(s.Point(point)))
    ends = s.get_coordinates(part)[[0, -1]]
    ends = ends[np.argsort(ends @ across)]
    xy = np.array([ends[0], ends.mean(axis=0), ends[1]])
    return np.column_stack((xy, span.field(xy)))


def sections(span, outline, origin):
    """Sections every few metres along a bridge, in British National Grid."""
    box = s.get_coordinates(outline.oriented_envelope)
    sides = sorted(np.diff(box[:3], axis=0), key=np.linalg.norm)
    length = np.linalg.norm(sides[1])
    along = sides[1] / length
    # Always go east, or north where a bridge runs straight north.
    along = along if (along[0], -along[1]) > (0, 0) else -along
    across = np.array([-along[1], along[0]])
    centre = np.array(outline.oriented_envelope.centroid.coords[0])
    rows = [section(span, centre + d * along, across) for d in np.arange(-length / 2, length / 2 + STEP, STEP)]
    return [(row * [1, -1, 1] + [*origin, 0]).round(3).tolist() for row in rows if row is not None]


def rim(span):
    """The edges of a bridge, without the ends where the road runs on."""
    openings = s.union_all([mouth.buffer(1) for mouth in span.mouths])
    outside = s.union_all([deck.area for deck in span.decks]).buffer(.5).buffer(-.5)
    edge = span.on.boundary.intersection(outside.boundary.buffer(.05)).difference(openings.union(span.stairs))
    for deck in span.beside:
        # The buffer itself can cross its own edge.
        joint = s.get_coordinates(s.segmentize(edge.intersection(deck.area.buffer(.15).buffer(0)), .5))
        level = abs(span.field(joint) - deck.field(joint)) < .2
        edge = edge.difference(s.multipoints(joint[level]).buffer(.3))
    return [line for line in s.get_parts(s.line_merge(edge)) if line.length > 1]


def edges(span, origin):
    """The edges as lines with the road's height, in British National Grid. A parapet stands on them."""
    result = []
    for line in rim(span):
        xy = s.get_coordinates(s.segmentize(line.simplify(.02), 5))
        result.append((np.column_stack((xy, span.field(xy))) * [1, -1, 1] + [*origin, 0]).round(3).tolist())
    return result


def place(xy, origin):
    return "E{:.0f} N{:.0f}".format(*(xy * [1, -1] + origin))


def placed(entry, key, origin):
    """The triangles of one file of a model, in the coordinates of the tiles."""
    x, y = (np.array(entry["point"]) - origin) * [1, -1]
    return triangles(Path(entry[key]))[..., [0, 2, 1]] + [x, y, 0]


def feet(origin, level):
    """What the shown models with heights above sea level put into a river, by the level of its water."""
    solids = [placed(entry, "far" if "far" in entry else "file", origin) for entry in json.loads(ENTRIES.read_text())
              if (entry["role"] == "bridge" or entry.get("level") == "sea") and entry["shown"]]
    return s.STRtree([shape for solid in solids for shape in
                      s.convex_hull(s.multipoints(solid[solid[..., 2].min(axis=1) < level][..., :2]))])


def standing(origin):
    """What the shown models that stand on their own cover, seen from above."""
    entries = [entry for entry in json.loads(ENTRIES.read_text()) if entry["role"] == "alone" and entry["shown"]
               and len(entry["places"]) == 1]
    flat = [s.polygons(placed(entry, "far" if "far" in entry else "file", origin)[..., :2]) for entry in entries]
    return s.union_all([s.union_all(shapes[s.area(shapes) > 1e-6], grid_size=.01) for shapes in flat])


def strips(entry, span, origin):
    """Where a model can stand on the deck, such as the towers between a road and its footway."""
    def local(xy):
        return (np.asarray(xy) - origin) * [1, -1]

    road = [p for deck in span.decks for kind in ("road", "paved_road", "sett_road", "bus_lane", "cycleway")
            for p in deck.level.layers[kind]]
    road, edge = s.transform(s.union_all(road), local), s.union_all(rim(span))
    shapes = [s.LineString(local(strip["line"])).buffer(strip["width"] / 2, cap_style="flat")
              for strip in entry["on_deck"]]
    for shape in shapes:
        at = place(np.array(shape.centroid.coords[0]), origin)
        require(not shape.intersects(road), f"the on_deck strip at {at} stands on the road")
        # People can pass on either side.
        free = shape.distance(edge), shape.distance(road)
        require(max(free) >= WALK, f"the on_deck strip at {at} leaves {free[0]:.2f} m to the edge of the deck and "
                                   f"{free[1]:.2f} m to the road, and has to leave {WALK} m on one side")
    return s.union_all(shapes)


def fits(entry, span, origin):
    """Check that both files of a model leave the road free, and return the triangles of the simple one."""
    inside = span.on.buffer(-INSIDE).difference(strips(entry, span, origin))
    for key in ("file", "far"):
        solid = placed(entry, key, origin)
        # Look at points about every 0.5 m on each triangle.
        size = np.linalg.norm(solid - np.roll(solid, 1, axis=1), axis=2).max(axis=1)
        found = []
        for count in np.unique(np.ceil(size / .5).clip(1, 200).astype(int)):
            group = solid[np.ceil(size / .5).clip(1, 200).astype(int) == count]
            i, j = np.meshgrid(np.arange(count + 1), np.arange(count + 1))
            i, j = i[i + j <= count] / count, j[i + j <= count] / count
            found.append((group[:, None, 0] + i[:, None] * (group[:, None, 1] - group[:, None, 0])
                          + j[:, None] * (group[:, None, 2] - group[:, None, 0])).reshape(-1, 3))
        points = np.concatenate(found)
        points = points[s.contains_xy(inside, points[:, 0], points[:, 1])]
        over = points[:, 2] - span.field(points[:, :2])
        bad = (over > -BELOW + .005) & (over < ROOM)
        if bad.any():
            worst = points[bad][over[bad].argmax()]
            require(False, f"{entry[key]} rises {over[bad].max():.2f} m above the road at "
                           f"{place(worst[:2], origin)}, "
                           f"and has to stay {BELOW} m below it")
    return solid


def closed(entries, solid, span, origin):
    """Check that the simple files of all the models on a bridge together make a parapet along its whole edge."""
    flat = np.linalg.norm(np.cross(solid[:, 1] - solid[:, 0], solid[:, 2] - solid[:, 0])[:, :2], axis=1)
    steep = solid[flat > 1e-6]
    walls = steep[np.ptp(steep[..., 2], axis=1) > .5]
    tree = s.STRtree(s.buffer(s.convex_hull(s.multipoints(walls[..., :2])), .01))
    gaps = []
    for line in rim(span):
        xy = s.get_coordinates(line.interpolate(np.arange(.5, line.length, 1)))
        level = span.field(xy)
        p, k = tree.query(s.points(xy), predicate="dwithin", distance=REACH)
        good = (walls[k, :, 2].min(axis=1) < level[p] + .05) & (walls[k, :, 2].max(axis=1) > level[p] + PARAPET)
        found = np.zeros(len(xy), dtype=bool)
        found[p[good]] = True
        gaps.extend(xy[~found])
    names = ", ".join(entry["id"] for entry in entries)
    require(not gaps, f"{names}: no parapet along {len(gaps)} m of the deck, such as at "
                      + ", ".join(place(gap, origin) for gap in gaps[::max(1, len(gaps) // 3)][:3]))


def join_models(decks, origin):
    """Strip each deck under a model down to its surfaces, and write the sections that a model is made from."""
    origin = np.array(origin)
    mapped = outlines(origin)
    spans = {key: span for key, outline in mapped.items() if (span := Span(decks, outline)).decks}
    SECTIONS.write_text(json.dumps({key: {"sections": sections(span, mapped[key], origin), "edges": edges(span, origin)}
                                    for key, span in spans.items()}))
    every, lost = json.loads(ENTRIES.read_text()), set()
    # A foot or railway bridge has no deck.
    found = {key: [entry for entry in every if entry["role"] == "bridge" and key in entry["bridge"]] for key in spans}
    for key, entries in found.items():
        try:
            check(entries, spans[key], origin)
        except ValueError as error:
            # Newer streets can move the deck, so only our own builds stop here.
            if os.environ.get("STRICT") == "1":
                raise
            print(f"WARNING: a bridge is drawn without its model. {error}", file=sys.stderr)
            lost |= {entry["id"] for entry in entries}
    if lost:
        ENTRIES.write_text(json.dumps([entry for entry in every if entry["id"] not in lost]))
    for key, span in spans.items():
        if any(entry["shown"] and entry["id"] not in lost for entry in found[key]):
            # The walls of the deck start right where the listed edges end. A slit between two decks has none.
            walled = s.union_all([span.on.buffer(-.01)] + [line.buffer(.06, cap_style="flat") for line in rim(span)])
            for deck, part in zip(span.decks, span.parts):
                deck.bare, deck.walled = deck.bare.union(part.buffer(.01)), deck.walled.union(walled)


def check(entries, span, origin):
    """Check that the models of one bridge fit its deck."""
    solids = []
    for entry in entries:
        try:
            solids.append(fits(entry, span, origin))
        except ValueError as error:
            raise ValueError(f"{entry['id']}: {error}") from error
        print(f"{entry['id']}: fits the deck", file=sys.stderr)
    # One bridge can have several models. Those that are shown have to close the edge without the pending ones.
    for group in (list(zip(entries, solids)), [pair for pair in zip(entries, solids) if pair[0]["shown"]]):
        if group:
            closed([entry for entry, _ in group], np.concatenate([solid for _, solid in group]), span, origin)
