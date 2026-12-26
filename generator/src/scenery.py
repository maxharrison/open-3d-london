"""OSM land cover, in grid metres."""

import json

import shapely as s


def features(source):
    with open(f"data/build/{source}.geojson") as file:
        for feature in json.load(file)["features"]:
            props = feature["properties"]
            geom = s.geometry.shape(feature["geometry"])
            # City boundary clipping can leave stray lines beside the polygons.
            if source == "areas" and geom.geom_type == "GeometryCollection":
                geom = geom.buffer(0)
            yield props.get("other_tags", {}) | props, geom


def tidal(tags):
    """Whether an area is a beach or mud that the tide covers."""
    natural = tags.get("natural")
    return tags.get("wetland") == "tidalflat" or natural in ("beach", "shingle", "mud") and tags.get("tidal") == "yes"


# Sports that are played on grass.
FIELDS = ("soccer", "football", "cricket", "rugby", "rugby_union", "rugby_league", "bowls", "field_hockey", "hockey",
          "american_football", "gaelic_games", "archery", "rounders", "baseball", "golf", "croquet", "lacrosse")


def cover(tags):
    use, natural, surface = tags.get("landuse"), tags.get("natural"), tags.get("surface")
    if tags.get("amenity") == "fountain":
        return "fountain"
    if natural == "water" or tags.get("waterway") == "dock" and tags.get("dock") != "drydock":
        # banks.py draws the rivers.
        return None if tags.get("water") == "river" else "lake"
    if tidal(tags):
        return "gravel"
    if natural in ("scrub", "wetland"):
        return "scrub"
    if use in ("flowerbed", "construction"):
        return use
    if "grass" in (surface, use, tags.get("landcover")):
        return "grass"
    if surface in ("cobblestone", "unhewn_cobblestone"):
        return "cobbles"
    if surface == "sett":
        return "setts"
    if surface in ("sand", "gravel", "fine_gravel", "compacted"):
        return "sand" if surface == "sand" else "gravel"
    if tags.get("amenity") == "courtyard" or tags.get("place") == "square" or tags.get("leisure") == "outdoor_seating":
        return "plaza"
    if natural == "sand":
        return "sand"
    if natural == "wood" or use == "forest":
        return "scrub"
    if tags.get("leisure") == "pitch":
        # Grass is not worth a tag to most mappers. The others are courts.
        soft = surface in (None, "artificial_turf") and tags.get("sport", "soccer").split(";")[0] in FIELDS
        return "grass" if soft else None
    if natural in ("grassland", "heath") or use in ("meadow", "farmland", "greenfield", "orchard"):
        return "grass"
    if (tags.get("amenity") == "parking" and surface in (None, "asphalt", "paved", "tarmac")
            and tags.get("parking", "surface") in ("surface", "street_side", "lane")):
        return "asphalt_path"
    # What is mapped inside these lies above them.
    if (tags.get("leisure") in ("park", "garden", "common", "golf_course", "nature_reserve", "dog_park")
            or use in ("recreation_ground", "cemetery", "village_green", "playing_fields", "allotments")
            or tags.get("amenity") == "grave_yard"):
        return "garden"
