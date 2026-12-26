# Contributing

You can help to build London. Pick one building or one place, model it and open a pull request.

You need a little Python and some patience. You do not need to know 3D software. A model is a short Python script that puts boxes and other shapes together.

## Licence of your work

Your work comes in under the same licences as the rest of this repository. That is MIT for code, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) for models and their scripts, and the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/) for map data, such as `models.geojson`. You keep your copyright. Only send work that you may share under these licences.

## What is welcome

- A model of one building, one bridge or one other place. One place per pull request.
- A better version of a model that is there already.
- A report of a fault in the map. Use the issue form **Report a fault**.

Please ask in an issue before you change `generator/` or `viewer/`. Those parts touch the whole map.

Good first places are small, with a clear shape and many open photos. A chapel, a pub, a clock tower or a small station works well. A cathedral does not.

## Say what you want to model

1. Look for the place in [the list of landmarks](overrides/docs/LANDMARKS.md) and in `overrides/places/`. Someone may have made it already.
2. Look for it in the open issues.
3. Open an issue with the form **Model a place**. Say that you are working on it.

Wait for an answer if the place is large. For a small one you can start at once.

## Set up

You need a Mac with Apple silicon, or Linux. On Windows, use Linux inside WSL. We have only tested the Mac. You also need about 4 GB of free space and Google Chrome.

1. Install [Nix](https://nixos.org/download/) and [turn on flakes](https://wiki.nixos.org/wiki/Flakes#Setup). Nix brings all other tools.
2. Fork this repository and clone your fork.
3. Open a terminal in the folder and run `nix develop`. The first time takes a few minutes. Run all commands below in that shell.
4. Download the data and build a small map:

```sh
AREA=bank ./scripts/download.sh
AREA=bank ./scripts/build.sh
```

The download is about 200 MB. The build takes one to two minutes. Then open `out/map.html` in your browser. You see the streets around the Bank of England.

### Build the streets around your place

`bank` is one of [eight small areas](generator/README.md#changing-the-area). If your place is somewhere else, add an area of your own:

1. Find your place on [OpenStreetMap](https://www.openstreetmap.org). The address of the page ends in its latitude and longitude, such as `51.51146/-0.09145`. Turn them into metres on the British grid, with the longitude first:

```sh
echo "-0.09145 51.51146" | gdaltransform -s_srs EPSG:4326 -t_srs EPSG:27700
```

2. The first number is the easting and the second the northing. Open `generator/src/boundary.py` and add a line to `AREAS`. It has the west, south, east and north edge. An area of 300 by 300 m is enough.

```python
    "mine": ("My place", (531600, 181500, 531900, 181800)),
```

3. Run both scripts again with `AREA=mine`.

Do not commit this line.

### See how it looks today

`preview.py` takes pictures of the finished map without opening a window. This one looks down at an office near Cannon Street:

```sh
uv run --locked overrides/tools/preview.py --map . --view "532687,180941,14,50,100,60"
```

The first three numbers are the point to look at: easting, northing and height above sea level. The last three say where the camera stands from there, in metres east, up and south. Add more `--view` for more pictures. They are in `data/preview/map/sheet.jpg`. The same six numbers work in the browser, after a `#` at the end of the address of `out/map.html`.

## Make a model

This example replaces a plain office near Cannon Street. It stands in the `bank` area, so you can try it as it is.

### 1. Find the building

Open [OpenStreetMap](https://www.openstreetmap.org), go to the building, right-click it and choose **Query features**. Click its outline. The address of the page ends in its ID, such as `way/1548292556`.

These commands print its outline and its height:

```sh
uv run --locked overrides/tools/outline.py way/1548292556
uv run --locked generator/src/heights.py way/1548292556
```

The outline is in metres east and north of a point in the building. The height comes from a survey by laser from the air.

### 2. Write the script

Make a folder for the place, with a folder `models` in it. Put this in `overrides/places/my-place/models/my-building.py`:

```python
"""A plain office. The outline is OSM way/1548292556. The height comes from LiDAR."""

from pathlib import Path

from kit import Model, Wall

outline = [(-0.05, 11.57), (8.4, 8.24), (1.06, -12.17), (-7.48, -9.46)]
m = Model({"stone": (0xcfc6b4, 0, .85), "roof": (0x6a6d70, 0, .9), "glass": (0x5f7680, .7, .08)})
# From 2 m below the ground to the roof.
m.prism("stone", outline, -2, 28.3, "roof")
# Windows on the long side, seven floors of five.
wall = Wall(m, outline[1], outline[2], (0, 0))
for floor in range(7):
    for column in range(5):
        left, sill = 1.6 + 4 * column, 1.2 + 3.8 * floor
        wall.box("glass", left, left + 2.2, sill, sill + 2.3, -.1, .05)
m.save(Path(__file__).with_suffix(".glb"))
```

A material has a colour, how much it looks like metal, and how rough it is. Both numbers go from 0 to 1. [kit.py](overrides/tools/kit.py) has all shapes that you can use. Look at a finished script too, such as [39 Cornhill](overrides/places/cornhill/models/39-cornhill.py).

### 3. Write the entry

The entry says where the model stands and what it replaces. Put this in `overrides/places/my-place/models.geojson`:

```json
{
  "type": "FeatureCollection",
  "crs": { "type": "name", "properties": { "name": "urn:ogc:def:crs:EPSG::27700" } },
  "features": [
    {
      "type": "Feature",
      "id": "local:model-my-building",
      "geometry": { "type": "Point", "coordinates": [532687, 180941] },
      "properties": {
        "action": "add",
        "file": "models/my-building.glb",
        "sha256": "new-1",
        "replaces": { "way/1548292556": 1 },
        "source": "OSM way/1548292556 v1, LiDAR, and the photos listed",
        "photos": [
          { "page": "https://commons.wikimedia.org/wiki/File:...", "author": "Name", "date": "2022-06-03", "licence": "CC BY-SA 4.0" }
        ],
        "reason": "A corner that people walk past"
      }
    }
  ]
}
```

`outline.py` prints the right `coordinates` and `replaces` for your building. Leave `new-1` as it is. The next step puts the real value there. [The model format](overrides/docs/MODELS.md) explains every field, and also bridges and models that stand on their own.

### 4. Look at it

```sh
uv run --locked overrides/tools/preview.py overrides/places/my-place/models/my-building.py --map . --front 110
```

This takes about ten seconds. It runs your script and takes four pictures: the front, the back, from above and from the street. They are in `data/preview/my-building/sheet.jpg`. `--front` says where the front looks, in degrees clockwise from north. The tool leaves out buildings that stand in the way.

Change the script and run the command again, until it looks right beside the photos.

### 5. Build it

```sh
AREA=bank ./scripts/build.sh
```

Only the build runs all checks. It stops and says what is wrong. When it has finished, open `out/map.html` and walk around your building. Choose **Walk** and go close.

## Limits

| Kind | Triangles | File size |
| --- | --- | --- |
| Something added to a building | 5,000 | 100 KB |
| A whole building | 15,000 | 300 KB |
| A landmark or a bridge | 40,000 | 800 KB |

Aim for about 5,000 triangles for an ordinary building. Ask in your issue before you make a landmark. Close detail is fine at street level. Nobody sees the screws.

- Use metres and the true size.
- Use plain colours. Photos and textures do not go into a model.
- Model no logos, brand names, shop signs with text, adverts, number plates or registrations of aircraft and ships. A blank sign is fine.

## Sources

You may measure and compare. You may not copy.

- Good sources are OpenStreetMap, the LiDAR survey, your own photos and open photos, such as those on [Wikimedia Commons](https://commons.wikimedia.org) and [Geograph](https://www.geograph.org.uk).
- A photo needs a licence that allows reuse, such as CC0, CC BY or CC BY-SA. A photo that anyone can see on the web is not open by itself.
- You need at least one such photo of the side that people see, and you have to look at it. A memory or a description is not enough. If there is no photo, choose another place.
- List every photo in the entry, with its page, author, date and licence. For your own photo, link to a page that shows it with its licence.
- Do not use Google Maps, Google Earth, Street View, Apple Maps, Bing or any other commercial map or 3D model. Their terms forbid it. Do not even look up a height there.
- Do not trace a photo, a drawing or a plan. Do not import a model that someone else made.
- Say what you guessed. Nobody has a photo of every back wall.

## AI tools

AI tools are welcome. Most models here were made with them. You answer for the result, as if you had written every line. So read the script, look at the pictures yourself and check each source. Say in the pull request which tool you used.

If you have an AI coding agent on your computer, such as Claude Code or Codex, you can give it this prompt:

```text
Help me model a real building for Open 3D London, an open 3D model of London.

1. Clone https://github.com/maxharrison/open-3d-london, read CONTRIBUTING.md and follow it.
2. Check that I have what it asks for, such as Nix and Google Chrome. Tell me what is missing and ask me before you install anything.
3. Ask me which building or place I want to model. If I have no idea, suggest three small ones that nobody has modelled yet and that have open photos. Check overrides/places/, overrides/docs/LANDMARKS.md and the open issues first.
4. Tell me how much there is to download and ask me first. Then build the small area around the place and show me how it looks today.
5. Write the model with me. Use only OpenStreetMap, the LiDAR survey, my own photos and openly licensed photos. Never use Google Maps, Street View or other commercial maps. Look at a photo of the front before you start, because neither my memory nor yours is enough. Show me pictures after each round and ask me what looks wrong.
6. When I am happy, run the checks in CONTRIBUTING.md and prepare a pull request. Show it to me before you send anything, with the name and email address that will become public.

Explain things simply. I may not know Git, Python or 3D modelling.
```

## Open a pull request

Your commits carry the name and email address from your Git settings, and everyone can see both. GitHub can give you [an address that hides yours](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address).

Commit only files in `overrides/places/<your place>/`: the script, the GLB file and `models.geojson`. A model needs no change anywhere else. If yours does, ask in the issue first.

The form asks you for:

- the issue
- the sheet from `preview.py`
- a view from the street in the map, beside an open photo from the same side
- the photos that you used
- what you guessed.

## What a reviewer checks

1. The change touches only your place.
2. The script only computes shapes. It opens no files, uses no network and starts no programs. Reviewers run it in a [sandbox](overrides/docs/REVIEWING.md).
3. The script makes the same GLB file that you committed.
4. The build passes.
5. The model looks like the photos, from the street and from the air.
6. Every source is open and named.
7. People and cars can still get past, and the doors and passages of the map are free.

A reviewer may ask for changes, or say no. A model that is good but not perfect is welcome. Someone else can improve it later.
