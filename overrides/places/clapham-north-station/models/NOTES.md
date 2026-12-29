# Clapham North

Both models and their solids use BNG (530000, 175700), 14.35 m ODN. GLB axes are east, up and south. Load both pairs together. All four assets have `extras.underground` set. The detailed files use `lamp` only for lights.

| Level | From street (m) | ODN (m) |
|---|---:|---:|
| Coping | 7.39 | 21.74 |
| Flat roof | 4.94 | 19.29 |
| Hall | 0 | 14.35 |
| Lower passage | -11.69 | 2.66 |
| Platform | -15.65 | -1.30 |
| Rail top | -16.63 | -2.28 |
| Track bed | -17.00 | -2.65 |

[TfL station depths, FOI-0493-2223](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 98.7 m for both platforms. Subtract 100 m to convert London Underground Datum to ODN. The notes discuss rail levels, settlement and wear. This model assigns the published level to the platform edge by convention and places the rail top an estimated 0.98 m below it. Keep the terrain-derived street level. The [TfL station diagram via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-cdefg-14651/) informed the route connections only. Dimensions and finishes are inferred unless specified.

## Evidence and estimates

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Osmium and GDAL with OSTN15 gave the following plan.

- Station n21507731 v50, entrance n1783610445 v5 and building w166971697 v4. The door is centred on the chamfer containing the entrance node. The building follows the footprint, including the service wing. The red brick, glazing, cream tiles, coping and canopy follow the street photo.
- Footway w491894414 v1 has a warning that its routing is inaccurate. It turns back under the hall. The level -1 corridor w1385533015 v1 and stairs w1385533018 v1 to level -2 locate the platform approach. I moved the turn back to clear the raised vault and extended the final flight to 7 m.
- The [station history](https://en.wikipedia.org/wiki/Clapham_North_tube_station) confirms escalators and the shared island. [London Drum](https://londondrum.com/transport/train-journey.php?from=clapham-north&to=waterloo) describes an escalator ride and 20 steps. The diagram gives the turn in the hall, but no dimensions. The two machines, gate line, ticket machines and hall finishes are estimates. The 20.75 m escalator run at about 29° drops 11.69 m. An 8.02 m level link leads to two paths around a tiled pier. The 20 final steps drop another 3.96 m.
- Platform ways 1385533019 v3 (1) and 1385533017 v4 (2) share an edge. Both are marked as drafts. Their mapped length is about 73 m. I extended the island to 134 m by 3.4 m for the train, with 6.5 m track spacing. Stop nodes 7792581385 v2 and 7792555884 v2 are near opposite ends of the mapped section. They do not locate the middle of a stopped train.

The Environment Agency [1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc) gave 14.351 m at the entrance. The [first return DSM](https://environment.data.gov.uk/dataset/df4e3ec3-315e-48aa-aaaf-b5ae74d7b2bb) suggests a 5 m roof with a 7 to 8 m parapet. © Environment Agency 2022, OGL v3.

## Ground cut

Use the single `opens` ring in the station entry of `../models.geojson`. It follows the inside of the building, 0.08 m inside the wall centre lines and 0.20 m behind the entrance. This removes terrain beneath the hall floor and the escalator well. Close this BNG ring from the last vertex to the first.

```
530028.800 175679.091
530032.764 175676.334
530031.602 175674.775
530032.713 175646.215
530022.262 175646.046
530023.339 175656.767
530023.446 175657.810
530021.904 175662.908
530019.982 175665.273
530019.262 175668.200
530020.096 175672.029
530019.201 175675.022
530027.598 175677.758
```

## Train connections

`tracks.json` gives [easting, northing, rail top ODN] in travel order. OSM one-way tracks 689129020 v34 and 689129018 v43 and the platform sign in the photos agree. Platform 1 is northbound and 2 southbound. Both open on the right. The estimated stop is the train midpoint 67 m along the island. The curve starts at 60 m and bends left on an estimated 540 m radius for 74 m. The track file samples that curve at the mesh joints. The end tunnels are straight for 25 m beyond each station wall.

| Platform | Southwest cap centre E, N | Northeast cap centre E, N |
|---|---|---|
| 1 | 529997.610, 175676.048 | 530077.402, 175848.788 |
| 2 | 530003.384, 175673.063 | 530083.529, 175846.620 |

Each mouth is perpendicular to the final track segment. Its semicircle is centred at -0.82 m ODN, 1.46 m above the running rail. Use a radius of 1.91 m, 20 equal angular segments for detail and 10 for collision. Extend both sides vertically down 1.83 m to the flat bed. The opening is 3.82 m wide and 3.74 m high. Remove the corresponding black faces in `tube.tunnel_caps` when connecting tracks. Preserve the opposite caps until that end has a tunnel.

## Commons photos

Used for shape and colour only. No images, adverts or branding are embedded.

- [Entrance](https://commons.wikimedia.org/?curid=5605170), Sunil060902, 2008-12-22, CC BY-SA 3.0.
- [Looking north](https://commons.wikimedia.org/?curid=4768233) and [looking south](https://commons.wikimedia.org/?curid=4768248), Sunil060902, 2008-09-11, CC BY-SA 3.0.
- [Looking down on the platform](https://commons.wikimedia.org/?curid=128086694), David Martin, 2015-01-29, CC BY-SA 2.0.
- [Platform stairs](https://commons.wikimedia.org/?curid=158391173), Tee Cee, 2018-05-07, CC BY 2.0.
- [Fisheye views](https://commons.wikimedia.org/?curid=45236967), Wyco, 2012-10-27, CC BY-SA 3.0.

## Checks

From the project root in the Nix shell, run these commands.

```sh
export PYTHONPATH=overrides/tools
D=overrides/places/clapham-north-station/models
uv run --locked python "$D/station.py"
uv run --locked python "$D/check.py"
```

Both branches of the walk passed across a 1.2 m strip, with 15,155 samples, 2.52 m minimum headroom and 42 mm maximum sampled rise on the ramps. The solid covers the entire ground cut. From 456 positions, 16,384 directions each, no ray escaped either model pair with the street doorway masked. Engine still needs to check the street join and the walk in the map.
