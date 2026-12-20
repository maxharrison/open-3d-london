"""Building footprint and height rules shared by the generator and heights.py."""

import pytest
from shapely.geometry import Polygon, box

import objects
from objects import FLOOR, estimator, footprints


@pytest.fixture(autouse=True)
def extract(monkeypatch):
    monkeypatch.setattr(objects, "extract_date", lambda: "2026-06-01T00:00:00Z")


def way(id, **tags):
    return {"osm_way_id": str(id), **tags}


def test_levels_include_roof_levels():
    (outline,), _, _ = footprints([(way(1, building="yes", **{"building:levels": "5", "roof:levels": "1"}),
                                    box(0, 0, 20, 20))])
    assert outline[3] == pytest.approx(6 * FLOOR)


def test_parts_without_height_stay_in_their_outline():
    outlines, children, detached = footprints([
        (way(1, building="office", height="40"), box(0, 0, 30, 30)),
        (way(2, **{"building:part": "yes"}), box(0, 0, 10, 10)),
        (way(3, **{"building:part": "yes", "height": "60"}), box(10, 0, 20, 10)),
    ])
    assert len(outlines) == 1 and not detached
    assert sorted(row[3] for row in children[0]) == [0, 60]


def test_construction_needs_a_height_or_type():
    rows = [(way(1, building="construction"), box(0, 0, 20, 20)),
            (way(2, building="construction", construction="office"), box(30, 0, 50, 20)),
            (way(3, building="construction", height="12"), box(60, 0, 80, 20))]
    outlines, _, _ = footprints(rows)
    assert [row[1]["osm_way_id"] for row in outlines] == ["2", "3"]


def test_demolished_by_date_or_tag():
    rows = [(way(1, building="yes", end_date="2025"), box(0, 0, 20, 20)),
            (way(2, building="yes", end_date="2027"), box(30, 0, 50, 20)),
            (way(3, building="demolished"), box(60, 0, 80, 20))]
    outlines, _, _ = footprints(rows)
    assert [row[1]["osm_way_id"] for row in outlines] == ["2"]


def test_site_outline_filled_by_measured_buildings_is_skipped():
    rows = [(way(1, building="yes"), box(0, 0, 20, 10)),
            (way(2, building="yes", height="20"), box(0, 0, 10, 10)),
            (way(3, building="yes", height="30"), box(10, 0, 20, 10))]
    outlines, _, _ = footprints(rows)
    assert sorted(row[1]["osm_way_id"] for row in outlines) == ["2", "3"]


def test_monument_without_building_tag_is_drawn():
    (outline,), _, _ = footprints([(way(1, historic="monument", height="61"), box(0, 0, 5, 5))])
    assert outline[1]["building"] == "yes" and outline[3] == 61


def test_estimates_for_missing_heights():
    known = [(way(i, building="yes", height=str(h)), box(i * 30, 0, i * 30 + 20, 20))
             for i, h in enumerate([10, 20, 30, 40, 50, 60, 70], 1)]
    shed = (way(100, building="shed"), box(0, 100, 5, 105))
    block = (way(101, building="yes"), box(0, 200, 20, 220))
    outlines, _, _ = footprints(known + [shed, block])
    missing = estimator(outlines, [], [], lidar=None)
    assert missing(shed[1]) == (3.5, "default for a small building")
    assert missing(block[1])[0] == 40  # Median of the 7 nearest outlines with heights.
    # Parts outside any outline are never treated as sheds.
    assert missing(Polygon([(0, 100), (5, 100), (5, 105)]), outline=False)[0] == 40
