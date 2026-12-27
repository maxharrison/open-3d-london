# Construction sites

**The parts are ready. The build does not write the sites yet.**

| Part | State |
| --- | --- |
| The design, the mix of stages and the heights | Agreed on 2026-12-23 |
| The parts, such as cranes and diggers | Done on 2026-12-27, in `viewer/src/site-parts.js` |
| Sorting and placing rules, heights and pits | Generator writes them for the whole map |
| Tile format | Agreed between Generator and Engine on 2026-12-27. Engine has not drawn it yet. |

Construction sites are empty ground today. This design fills each one with buildings at different stages, cranes, diggers and hoardings. OSM rarely says what is being built, so most of it is invented from a fixed seed. It must look right and be the same on every build of the same area. It does not claim to show the real building.

Generator picks the kind of site, places the buildings and chooses their stage. Engine draws the parts.

## What OSM has

Most `landuse=construction` sites have no more than an outline. In the central area, 7 of 222 have an `opening_date` and 5 a floor count. A dry run of the rules over the whole map sorts them like this:

| Kind | Sites | Area | What is drawn |
| --- | --- | --- | --- |
| Open, with one or more buildings | 422 | 352.6 ha | Buildings at a mix of stages, a yard, up to 4 cranes |
| Infill, under 900 m² | 319 | 24.7 ha | One building that fills the plot |
| Rail, road and water works | 25 | 49.4 ha | Open ground, hoardings, machines |
| Already built | 131 | 25.5 ha | The mapped buildings, hoardings round the rest |
| Too small or an odd shape | 9 | 0.1 ha | Hoardings and materials |

Of the 906, 128 are single buildings under construction with no mapped site. There are 1,309 invented buildings, with 196, 271, 345, 333 and 164 at stages 1 to 5, and 595 cranes. `brownfield` areas stay as they are, because nobody is building there yet.

## Sorting a site

Take the site's outline. Cut out every mapped building with 3 m round it, and every mapped road and path at its real width plus 1.5 m on each side. Tunnels and bridges do not cut a site. Drop pieces that become separate and are under 60 m². What is left is the free area. Use the first rule that fits:

1. **Works.** The name, operator, description or website contains HS2, High Speed, Tideway, Crossrail, Network Rail, Transport for London, TfL, Underground, Thames Water, sewer, substation, Old Oak Common, station site, station box, station works or station upgrade. The word station alone does not count, because of names such as Station Road. Or `construction` is `widening`, `road`, `rail` or `railway`, or starts with `HS2`.
2. **Already built.** The free area is under 35% of the site.
3. **Too small.** The free area is under 60 m², or nowhere 6 m wide.
4. **Infill.** The free area is under 900 m².
5. **One or several buildings.** Everything else, by the number of plots it splits into.

A mapped `building=construction` outline inside a site is used as a building's footprint, in place of an invented one. It keeps its tagged height or floor count. One outside any site gets a stage as well, with hoardings 2 m out where there is room. A site that lies mostly inside a larger one is left out, because some are mapped twice.

Trees inside a site are left out.

A site that touches a building with a 3D model gets no invention, and an override can turn it off too. It can also set the values below.

## Placing the buildings

- **Infill:** the footprint is the free area less 1 m on every side that has no neighbour.
- **Others:** start 4 m inside the site. Split the space across its long side, near the middle, with an 8 m gap. Go on until each plot is under 2,600 m² or fits in a 50 m square. Drop a plot under 150 m².
- With three plots or more, the plot nearest the gate is the yard. With one or two, each building takes 64% of its plot's length, and the end nearest the gate is the yard.
- Buildings go on every free part of a site, not only on the largest. A plot narrower than 8 m gets no building, and thin tails of a plot are cut off.
- The ground is level round each building and blends into the land over 6 m.
- The footprint is the plot less 2 m, with corners simplified. It lines up with the longest side of its plot.
- The gate is on the longest side that faces a road a vehicle can use.

## Height

Use the first that gives an answer, for the site or its mapped building:

1. `height`, or `building:levels` or `construction:levels`.
2. A choice from the seed between 0.9 and 1.3 times the middle height of buildings within 100 m, from 4 to 14 floors. Where that middle height is 3 floors or less, from 3.
3. As 2, but on a site of 2,000 m² or more with a building of 60 m or taller within 150 m, one building in three is a tower of 18 to 35 floors.

A floor is 3.5 m. An infill building is at most one floor taller than its tallest neighbour.

## Stages

| Stage | Name | Share | What stands there |
| --- | --- | --- | --- |
| 1 | Cleared | 20% | A pit 4 m deep with steel sheet walls, 1 or 2 diggers and a spoil heap in it, tipper lorries |
| 2 | Foundations | 15% | A ground slab, column stubs with steel bars, a concrete core 3 to 6 floors high with an orange climbing form on top, the first crane |
| 3 | Frame going up | 25% | Bare floors and columns to 35 to 85% of the final height, the core 2 floors above them, orange edge screens on the top 3 floors, a crane |
| 4 | Cladding | 25% | The full frame, walls and windows on the lowest 35 to 75%, scaffolding with netting on two sides, a crane |
| 5 | Nearly done | 15% | All walls and windows, roof plant, scaffolding on part of one side, no crane |

- With an `opening_date`, count the years from the date of the OSM extract: over 3 is stage 1, 2 to 3 is stage 2, 1 to 2 is stage 3, under 1 is stage 4, and past is stage 5. Never use today's date, or the map would change between builds.
- On a large site, stages run in order from one end to the other, starting at a stage from the seed and going down by one for every one or two buildings, or on a site with many buildings after every fifth, so that all stages show. Real sites are built in phases like this.
- An infill site skips stage 1's pit when a neighbour is within 2 m. It has a flat cleared plot instead.

## Parts

All sizes are in metres. Everything is plain, with no logos, names or lettering.

| Part | Size | Where |
| --- | --- | --- |
| Hoarding | 2.4 high, in 2.4 wide panels of two near shades | All round the site 0.4 inside its edge, except along mapped buildings |
| Gate | 8 wide, with 3 high posts and mesh gates, shut | One per site |
| Ground | Bare earth, as now | The whole site |
| Pit | 4 deep, sheet walls from its floor to 1 above the ground | Stage 1, 3 inside the footprint |
| Core | 32% by 26% of the width of the footprint, 5 to 10 wide | Middle of the building |
| Floor slab | 0.28 thick | Each floor |
| Column | 0.45 square, about 7.5 apart | Under each slab |
| Edge screen | 1.1 high, orange | Stage 3, top 3 floors |
| Walls | The look of `office` or `flats` in [building_types.json](../rules/building_types.json), or `glass` for a tower | Stages 4 and 5 |
| Scaffolding | 1.3 deep, posts 2.4 apart, boards every 2, 1.2 above the roof | Stage 4, the two longest sides. Stage 5, 30% of one side. |
| Netting | White, green or blue. A see-through sheet with seams every 2.4 m across and 4 m up, on a part of most sides. | Stage 4, over the part with no walls yet |
| Tower crane | Mast 1.8 square on a 6 square base. Its jib is 10 above the final roof, 28 to 48 long, with a 14 counter-jib. | Beside a building at stages 2 to 4, at least 38 apart, up to 4 per site, at the tallest buildings. Each is 4 higher than the last, so jibs clear each other. |
| Site cabins | 7.2 by 2.5 by 2.6, stacked 2 high in rows of 2 to 4. White, blue or green. | In the yard near the gate |
| Digger | Body 3.6 by 2.6, 3.1 high, arm reaching 6.6 | Stage 1 and works |
| Lorry | 8.4 by 2.4, 3 high | 1 or 2 in the yard |
| Materials | Stacks 3 by 1.4, up to 1.5 high | Up to 5 in the yard, or 14 on a large site |

- A crane's jib can pass over roads. If a building taller than the jib stands within its length, turn the jib away from it, or shorten it to 28.
- A works site gets hoardings, 1 to 3 diggers, cabins, lorries and materials, spread by area at about one item per 400 m², up to 40. It has no pit, crane or building.
- The number and place of every item comes from the seed of the site's OSM ID.

### The models of the parts

`createSiteParts()` in [site-parts.js](../../viewer/src/site-parts.js) gives each kind as `{near, far, solid}`, like the street furniture. The origin is on the ground and the front looks towards +z. The comments there say how the parts fit together.

| Kind | Triangles near and far | Use |
| --- | --- | --- |
| `crane_base` | 156 | On the ground, 1.4 m high |
| `crane_mast` | 86 | Sections of 3 m |
| `crane_top` | 262 | On the mast, with the cab, the peak and the short arm. The jib starts 1.4 m in front of its middle. |
| `crane_top_luffing` | 396 | In place of `crane_top`, for a jib that slants up by 50 to 70 degrees |
| `crane_jib`, `crane_tip` | 78 and 34 | Sections of 4 m, and the end of 1.2 m |
| `crane_hook` | 42 | Anywhere below the jib |
| `digger`, `lorry` | 316, 38 and 614, 34 | The lorry carries earth |
| `cabin`, `cabin_stairs` | 158, 14 and 182, 24 | A second row stands 2.6 m higher. The stairs lead to its door. |
| `hoarding`, `gate` | 72, 4 and 408, 36 | Panels of 2.4 m that go 0.5 m into the ground. The face looks at the street. |
| `heap` | 126, 35 | Spoil, 7.3 by 5.6 and 2.4 high |
| `materials_0` to `materials_3` | up to 276, 22 | Planks, bricks, pipes and steel |

Engine draws cranes from afar as thin boxes, so their parts have no far level.

Faces in pure white take the colour of a copy: the crane, the hoarding, the cabins and the cab of the lorry. Engine builds the slabs, columns, cores, walls, screens, scaffolding and netting from each footprint.

## Photos

References for the look, not textures.

| Shows | Photo |
| --- | --- |
| Stage 1, only in part: steel sheet walls at Deptford Creek. No photo of a pit yet. | [Stephen Craven, 2009, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Sheet_piling,_Deptford_Creek_-_geograph.org.uk_-_1607747.jpg) |
| Stage 2: two bare concrete cores with vertical joints and small openings, one with its crane on top, at London Bridge. | [Stephen McKay, 2012, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Development_at_London_Bridge_-_geograph.org.uk_-_2754608.jpg) |
| Stage 3: a dark steel frame with bare floors and rails, the core several floors ahead with bars on top, and a white sheet along one floor, in Braham Street. | [Free Man, 2019, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Cranes_in_Braham_Street,_Whitechapel_-_geograph.org.uk_-_6122719.jpg) |
| Stage 4: glass up to about 60%, bare floors above it and the core at the top, at Lexicon in City Road. | [Stephen McKay, 2015, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Lexicon_London_from_Elia_Street_-_geograph.org.uk_-_4392403.jpg) |
| Cranes only, at King's Cross. No photo of stage 5 yet. | [Philip Halling, 2021, CC BY-SA 2.0](https://commons.wikimedia.org/wiki/File:Cranes_at_King%27s_Cross_-_geograph.org.uk_-_7016689.jpg) |

Most cranes in these photos have a jib that slants up steeply and a short arm behind. So most cranes of the map get `crane_top_luffing`, and the rest a level jib.

## Tile format

Each cell has a file `out/tiles/<piece>/sites_<col>_<row>.js`, also when it is empty. It calls `sites(...)` with gzipped JSON in base64. A site belongs to the cell of its middle. The value is a list of sites:

```js
[hoardings, gate, buildings, props]
```

| Value | Meaning |
| --- | --- |
| `hoardings` | Open lines as `[x, y, z, x, y, z, ...]` |
| `gate` | `[x, y, z, angle]`, or `0` |
| `buildings` | `[ring, core, base, stage, from, built, seed]`. `ring` and `core` are outlines. At stage 1, `ring` is the edge of the pit and `core` is empty. `base` is the ground level round the building, and at stage 1 the level before the pit is lowered. The lowest `from` floors have walls, and the lowest `built` floors have a slab. |
| `props` | `[kind, x, y, z, angle, seed]`. `kind` is 0 for cabins, 1 digger, 2 lorry, 3 materials and 4 spoil heap. |

`x` and `z` are metres from the north-west corner of the cell, and `z` grows to the south. Every `y` and `base` is a height above sea level, which Generator reads from the terrain. In a pit, `y` is the pit's floor.

`angle` is in radians: the direction is `(cos, sin)` in `x` and `z`. It is the way a crane's jib points, the way a digger or lorry faces, and the line that a gate stands along.

`out/tiles/cranes.js` lists the cranes of the whole map as `[x, y, z, height, jib, angle, colour]`, in the coordinates of `models.js`. `height` is from the foot to the jib, 3.5 + 3 n. `jib` is from the middle of the mast to the end, 2.6 + 4 n with n from 6 to 11.

Walls are ordinary buildings in the near and far files: all of a building at stage 5, and the lower floors at stage 4. The bare floors above them are a concrete block in the far file only. An infill site at stage 1 with no pit has no entry in `buildings`.

## Drawing and collisions

- Hoardings, gates, buildings, cabins, lorries, diggers and crane masts are solid. Nobody can walk or drive onto a site. A plane also hits crane masts, but not jibs.
- Generator lowers the terrain by 4 m inside a pit. Engine cuts no hole, and draws only the sheet walls round it. The slope at the edge is about 1 m wide, and the walls hide it. Far away the terrain uses 8 m cells, so the slope can show there.
- Far away, draw only the slabs as one block, the walls and the crane as a few thin boxes. Close up, add columns, scaffolding, screens and props.
- Repeated parts suit instancing. The drawings on the review page use 200 to 1,000 simple shapes per building, and 2,800 for a large site with 7 buildings.
- The **Buildings** switch also controls sites.

## Overrides

`overrides/places/<area>/areas.geojson` can set these on a site:

| Key | Values |
| --- | --- |
| `map:site` | `auto`, `works` for open ground, `none` to leave it empty |
| `map:site:stage` | 1 to 5, or a list such as `5;4;4;2` in order along the site |
| `map:site:floors` | Floors, or a list in the same order |

## Limits

- The map's edge clips a site, so its layout and buildings can differ between a City build and a central build.
- The slope round a pit can show from far away.
