# Barbican Estate

Run `PYTHONPATH=overrides/tools uv run --locked overrides/places/barbican-estate/models/estate.py` in the development shell. Each row of PLANS writes a full model and its simple solid. The three towers stay in the separate barbican-towers place. The origin of each file is at 14 m OD. The plans in the script omit the common 532000 m east and 181000 m north.

## Evidence and estimates

The IDs, versions and Wikimedia Commons photo credits are in models.geojson. The OSM extract was projected to British National Grid with OSTN15. OSM gives the outlines and routes. The Environment Agency 1 m surface survey gives the main roof and paving heights. Elevations, structural bays, lower storeys and planting use estimates from the photos. Nothing from a photo is mapped onto the model.

- The southern terraces run on axes of about -19 and 71 degrees. Most pairs of roof barrels reach 48.2 m OD. The northern group turns to 18 and 108 degrees and reaches 49 to 50 m. The repeating 2.78 m storey follows the towers. The recesses, end walls, roof rooms and planters vary more in reality.
- Seddon uses relation 19322384 and way 270499392. The Postern, Wallside and Lambert Jones Mews each group the individual houses and parts. Brandon Mews has a separate row of curved roofs. The bronze tunnel over the footway is omitted.
- The crescent follows a fitted arc and straight returns. The survey gives about 32.5 m on the Arts Centre, 46 m on the fly tower and 51.5 m at the top of the crescent. The glasshouse, schools and theatre use simplified volumes. The conservatory glass is reflective. Its plants and interior are omitted.
- St Giles has a 23.9 m aisle parapet, a nave near 29 m and a lantern reaching 50.7 m. The tracery, clock and small pinnacles are simplified or omitted.
- The concrete uses the viewer’s rough render finish and a grey-brown tint. Two greens distinguish trailing foliage from the planter tops. Compare the daylight views by Ewan-M (Barbican Fountains, 2008) and Tilman2007 (Defoe House, 2025). Trees, garden ground and water remain generated. There are no signs, sculptures or interiors.

## Paving and seating

The map has no red brick ground surface. A local area with `map:replace=yes` can replace the shape but only with an existing ground material. The model uses the viewer’s brick finish on Lakeside Terrace (way 34040002), St Giles’ Terrace (way 1467662608) and the highwalks. The two aprons stand at 14.77 and 15.63 m OD, above the generated paving. These levels fit this test build. A native brick ground material would follow future changes to the terrain.

The tall rings were automatic dock rails from Generator’s bank mesh around the inlets of Barbican Lake (relation 2094128). The simple GLB covers the seating bays and projecting fingers so Generator omits the rails there. The five seat centres are one step down at 14.60 m OD. A deeper recess would need a cut in the generated ground. The seats and caps are brick, with openings towards the tables. Some trees still hide the water.

## Walking

The main walking surface is at 21.03 m OD, just above the 21 m podium. This is a compromise between the surveyed levels. The real estate has more changes of level and covered passages. The model leaves space under the main decks. Some original lower walkways and footbridges remain in the map. The steps have rises up to 0.17 m and a smooth solid underneath.

| Approach | Bottom E, N, m OD | Top E, N |
| --- | --- | --- |
| Lakeside Terrace to Defoe Place | 532320.1, 181815.7, 14.55 | 532302.6, 181822.1 |
| Southern stair to John Wesley Highwalk | 532171.5, 181644.7, 13.4 | 532175.5, 181658.3 |
| North of Cromwell Tower | 532435.3, 181914.9, 16.9 | 532425, 181922 |

Stair landings and some path centres move a few metres from OSM to clear the modelled piers and tower bases. The routes across Gilbert Bridge, past the schools, along the northern terrace and around the west side have a sampled clear strip 1.2 m wide. A local geometry check sampled the centre and both sides at about 25 cm intervals on both sets of GLBs. It also checked the simple walls and columns, the three tower solids and neighbouring OSM footprints. A second check used the viewer’s floor, ceiling and push-out functions on the built map. It sampled 15 routes in both directions every 10 cm, including the three stairs, Gilbert Bridge, Andrewes and Defoe, the lake and church terraces, a passage beneath the blocks and the five seating bays. All 14,540 samples had a dry floor and clear passage. This does not exercise the keyboard controller or test every possible route among the planters and tables.
