"""Street surface rules on small made-up layouts, in British National Grid metres."""

import io

from shapely import union_all
from shapely.geometry import LineString, Point

import streets
from streets import build_network, material, metres, runs


def surfaces(ways, areas=(), kerbs=()):
    out = io.StringIO()
    net = build_network(ways, areas, kerbs, out)
    return net, out.getvalue().splitlines()


def covered(net, kind, xy):
    return union_all(net.layers[kind]).buffer(.01).contains(Point(xy))


def test_metres():
    assert metres("5.5", 2) == 5.5
    assert metres("6 m", 2) == 6
    assert metres(None, 2) == 2
    assert metres("0", 2) == 2
    assert metres("wide", 2) == 2


def test_runs_skip_single_samples():
    assert list(runs([False, True, True, False, True, False, True, True, True])) == [(1, 3), (6, 9)]


def test_material():
    assert material("road", {"surface": "sett"}) == "sett_road"
    assert material("pavement", {"surface": "cobblestone"}) == "cobbles"
    assert material("pavement", {"surface": "asphalt"}) == "asphalt_path"
    assert material("cycleway", {"surface": "paving_stones"}) == "paved_cycleway"
    assert material("road", {}) == "road"


def test_residential_road_with_sidewalks():
    road = {"osm_id": "1", "highway": "residential", "sidewalk": "both"}
    net, features = surfaces([(road, LineString([(0, 0), (100, 0)]))])
    # 7 m carriageway, then 2.2 m pavements on both sides.
    assert covered(net, "road", (50, 3.4)) and not covered(net, "road", (50, 3.6))
    assert covered(net, "pavement", (50, 5.6)) and covered(net, "pavement", (50, -5.6))
    assert not covered(net, "pavement", (50, 6))
    assert {'"kind": "road"' in f for f in features} == {True, False}


def test_pavement_extends_to_a_separate_sidewalk():
    """A road side without its own sidewalk is paved out to a parallel sidewalk way."""
    road = ({"osm_id": "1", "highway": "residential"}, LineString([(0, 0), (100, 0)]))
    sidewalk = ({"osm_id": "2", "highway": "footway", "footway": "sidewalk"}, LineString([(0, 7), (100, 7)]))
    net, _ = surfaces([road])
    assert not covered(net, "pavement", (50, 5))
    net, _ = surfaces([road, sidewalk])
    assert covered(net, "pavement", (50, 5))
    assert not covered(net, "pavement", (50, -5))


def test_zebra_crossing_is_striped():
    road = ({"osm_id": "1", "highway": "residential"}, LineString([(0, 0), (100, 0)]))
    crossing = ({"osm_id": "2", "highway": "footway", "footway": "crossing", "crossing:markings": "zebra"},
                LineString([(50, -6), (50, 6)]))
    net, _ = surfaces([road, crossing])
    stripes = net.layers["crossing"]
    assert len(stripes) == 10
    assert all(abs(s.bounds[2] - s.bounds[0] - 2.2) < .01 for s in stripes)


def test_path_ends_are_round_only_where_they_join():
    path = ({"osm_id": "1", "highway": "footway"}, LineString([(0, 0), (20, 0)]))
    branch = ({"osm_id": "2", "highway": "footway"}, LineString([(20, 0), (20, 20)]))
    net, _ = surfaces([path, branch])
    pavement = union_all(net.layers["pavement"])
    assert not pavement.contains(Point(-.5, 0))  # Dead end: square.
    assert pavement.contains(Point(20.5, -.5))  # Joint: rounded.


def test_bridge_footways_are_kept_off_the_ground_layers():
    deck = ({"osm_id": "1", "highway": "footway", "bridge": "yes", "layer": "1", "name": "Highwalk"},
            LineString([(0, 0), (30, 0)]))
    net, _ = surfaces([deck])
    assert not any(net.layers.values())
    assert list(net.bridges) == [("Highwalk", "1")]


def test_module_import_has_no_side_effects():
    # The build runs only through main(), so tests and tools can import the module.
    assert callable(streets.main)
