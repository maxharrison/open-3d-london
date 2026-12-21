"""heights.py: the heights it reports and how it finds buildings."""

import pytest
from shapely.geometry import box

import heights
import objects


@pytest.fixture
def buildings(monkeypatch):
    monkeypatch.setattr(objects, "extract_date", lambda: "2026-06-01T00:00:00Z")
    monkeypatch.setattr(heights, "DSM", "/nonexistent/dsm.tif")
    layers = {
        "buildings": [
            ({"osm_way_id": "1", "building": "office", "height": "40"}, box(0, 0, 30, 30)),
            ({"osm_way_id": "2", "building:part": "yes"}, box(0, 0, 10, 10)),
            ({"osm_way_id": "3", "building:part": "yes", "height": "60"}, box(10, 0, 20, 10)),
            ({"osm_way_id": "4", "building:part": "yes", "height": "-5"}, box(20, 0, 30, 10)),
            ({"osm_id": "5", "building": "yes", "building:levels": "3"}, box(100, 0, 120, 20)),
        ],
        "areas": [],
    }
    monkeypatch.setattr(heights, "features", lambda source: iter(layers[source]))
    return heights.load()


def by_id(buildings):
    return {b["id"]: b for b in buildings}


def test_import_does_not_run_main():
    assert callable(heights.main)


def test_heights_match_what_the_generator_draws(buildings):
    found = by_id(buildings)
    assert set(found) == {"way/1", "way/2", "way/3", "way/4", "relation/5"}
    assert (found["way/1"]["height"], found["way/1"]["how"]) == (40, "OSM tags")
    assert (found["way/2"]["height"], found["way/2"]["how"]) == (40, "height of the outline below")
    assert found["way/3"]["height"] == 60
    assert (found["way/4"]["height"], found["way/4"]["how"]) == (0, None)
    assert found["relation/5"]["height"] == pytest.approx(3 * objects.FLOOR)


def test_lidar_measures_only_what_nothing_taller_covers(buildings):
    found = by_id(buildings)
    # The 60 m part hides its square of the 40 m outline; the drawn parts are cut out of the outline.
    assert found["way/1"]["visible"].area == pytest.approx(900 - 300)
    assert found["way/2"]["visible"].area == pytest.approx(100)
    assert found["way/3"]["visible"].area == pytest.approx(100)


def test_target_by_id_and_point(buildings):
    assert heights.target(["w4"], buildings)[1][0]["id"] == "way/4"
    assert heights.target(["relation/5"], buildings)[1][0]["id"] == "relation/5"
    point, found = heights.target(["5", "5"], buildings)
    assert (point.x, point.y) == (5, 5)
    assert [b["id"] for b in found] == ["way/2", "way/1"]  # Smallest first.
    with pytest.raises(SystemExit):
        heights.target(["way/99"], buildings)


@pytest.mark.parametrize("m, height, reason", [
    ({"pixels": 10, "max": 30, "p98": 25, "median": 20}, 30, "small footprint"),
    ({"pixels": 100, "max": 60, "p98": 30, "median": 28}, 30, "thin spire"),
    ({"pixels": 100, "max": 50, "p98": 45, "median": 20}, 45, "roof varies"),
    ({"pixels": 100, "max": 31, "p98": 30, "median": 28}, 30, "ignores isolated returns"),
])
def test_suggest(m, height, reason):
    got, why = heights.suggest(m)
    assert got == height and reason in why
