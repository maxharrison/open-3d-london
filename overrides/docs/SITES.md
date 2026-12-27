# Construction sites

**The parts are ready. The build does not write the sites yet.**

| Part | State |
| --- | --- |
| The design, the mix of stages and the heights | Agreed on 2026-12-23 |
| The parts, such as cranes and diggers | Done on 2026-12-27, in `viewer/src/site-parts.js` |
| Sorting and placing rules, heights and pits | Generator writes them for the whole map |
| Tile format | One file for the whole map below. Generator and Engine agree on small files for each cell in its place. |

Construction sites are empty ground today. This design fills each one with buildings at different stages, cranes, diggers and hoardings. OSM rarely says what is being built, so most of it is invented from a fixed seed. It must look right and be the same on every build of the same area. It does not claim to show the real building.

Generator picks the kind of site, places the buildings and chooses their stage. Engine draws the parts.

## What OSM has

The central area has 222 `landuse=construction` sites, 90 ha in all. Only 7 have an `opening_date` and 5 a floor count. A trial of the rules below sorts them like this. The trial cut out buildings but not roads, so the build can differ:

| Kind | Sites | Area | What is drawn |
| --- | --- | --- | --- |
| Large, with several buildings | 45 | 44.1 ha | Buildings at a mix of stages, a yard, up to 4 cranes |
| One building | 70 | 18.7 ha | One building and a yard |
| Infill, under 900 m² | 53 | 2.6 ha | One building that fills the plot |
| Rail, road and water works | 13 | 16.5 ha | Open ground, hoardings, machines |
| Already built | 32 | 7.8 ha | The mapped buildings, hoardings round the rest |
| Too small or an odd shape | 9 | 0.7 ha | Hoardings and materials |

That makes about 263 invented buildings. The whole map has 792 sites with 445 ha: 423 with one or more buildings, 193 infill, 34 works, 133 already built and 9 too small. `brownfield` areas stay as they are, because nobody is building there yet.

## Sorting a site

Take the site's outline. Cut out every mapped building with 3 m round it, and every mapped road and path at its real width plus 1.5 m on each side. Tunnels and bridges do not cut a site. Drop pieces that become separate and are under 60 m². The largest piece left is the free area. Use the first rule that fits:

1. **Works.** The name, operator, description or website contains HS2, High Speed, Tideway, Crossrail, Network Rail, Transport for London, TfL, Underground, Thames Water, sewer, substation, Old Oak Common, station site, station box, station works or station upgrade. The word station alone does not count, because of names such as Station Road. Or `construction` is `widening`, `road`, `rail` or `railway`, or starts with `HS2`.
2. **Already built.** The free area is under 35% of the site.
3. **Too small.** The free area is under 60 m², or nowhere 6 m wide.
4. **Infill.** The free area is under 900 m².
5. **One or several buildings.** Everything else, by the number of plots it splits into.

A mapped `building=construction` outline inside a site is used as a building's footprint, in place of an invented one. It keeps its tagged height or floor count. One outside any site gets a stage as well, with hoardings 2 m out where there is room. Generator writes both to `sites.js` and leaves them out of `buildings.js`.

Trees inside a site are left out.

A site that touches a building with a 3D model gets no invention, and an override can turn it off too. It can also set the values below.

## Placing the buildings

- **Infill:** the footprint is the free area less 1 m on every side that has no neighbour.
- **Others:** start 4 m inside the site. Split the space across its long side, near the middle, with an 8 m gap. Go on until each plot is under 2,600 m² or fits in a 50 m square. Drop a plot under 150 m².
- With three plots or more, the plot nearest the gate is the yard. With one or two, each building takes 64% of its plot's length, and the end nearest the gate is the yard.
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
- On a large site, stages run in order from one end to the other, starting at a stage from the seed and going down by one for every one or two buildings. Real sites are built in phases like this.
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
| Netting | White, green or blue. A fine mesh of holes, not a see-through surface. | Stage 4, over the part with no walls yet |
| Tower crane | Mast 1.8 square on a 6 square base. Its jib is 10 above the final roof, 28 to 48 long, with a 14 counter-jib. | Beside a building at stages 2 to 4, at least 38 apart, up to 4 per site. Each is 4 higher than the last, so jibs clear each other. |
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
| `crane_base` | 156, 10 | On the ground |
| `crane_mast` | 140, 24 | One for each 4 m, from 1.4 m up |
| `crane_top_28`, `crane_top_38`, `crane_top_48` | up to 800, 38 | On top of the mast. The number is the length of the jib, which points towards +z. Take the nearest one that is not longer than `jib`. |
| `digger`, `tipper` | 316, 38 and 614, 34 | The lorry carries earth |
| `cabin`, `cabin_stairs` | 158, 14 and 182, 24 | A second row stands 2.6 m higher. The stairs lead to its landing. |
| `hoarding`, `gate` | 72, 4 and 408, 36 | One panel for each 2.4 m, stretched by a few percent to fit. The face looks at the street. |
| `scaffold`, `netting` | 76, 26 and 16, 4 | One bay is 2.4 m long and 2 m high, with the wall on its -z side |
| `edge_screen`, `starter` | 48, 4 and 60, 6 | The rail at the edge of a new floor, and the steel on top of a column that still has to grow |
| `form` | 180, 36 | One panel for each 2.5 m round the top of a core |
| `heap`, `planks`, `bricks`, `pipes`, `steel` | up to 276, 35 | Spoil and four kinds of material |
| `sheet_pile` | 48, 4 | The wall of a pit, 2.4 m wide and 5 m high |

The attribute `paint` is 1 on the faces that take the colour of a copy: the crane, the hoarding, the cabins, the cab of the lorry and the netting. The page makes the fine holes in the netting. Slabs, columns, cores and walls follow each footprint, so they are no parts.

## Tile format

`out/tiles/sites.js` lists every site. Generator always writes it, with an empty list if there are none. It uses the same local coordinates as `buildings.js`.

```js
document.currentScript.loadLayer([
  [hoardings, gate, buildings, cranes, props]
])
```

| Value | Meaning |
| --- | --- |
| `hoardings` | Open lines as `[x, y, z, x, y, z, ...]` |
| `gate` | `[x, y, z, angle]`, or `0` |
| `buildings` | `[ring, core, base, stage, floors, built, clad, style, seed]`. `ring` and `core` are outlines. At stage 1, `ring` is the edge of the pit and `core` is empty. `base` is the ground level round the building, and at stage 1 the level before the pit is lowered. `built` and `clad` are the floors that have a slab and walls. `style` is an index into `styles` in `buildings.js`. |
| `cranes` | `[x, y, z, height, jib, angle, colour]`. `height` is from the crane's foot to its jib. |
| `props` | `[kind, x, y, z, angle, seed]`. `kind` is 0 for cabins, 1 digger, 2 lorry, 3 materials and 4 spoil heap. |

Every `y` and `base` is a height above sea level. Generator reads each one from the terrain, because a site can slope and the viewer does not load distant terrain. In a pit, `y` is the pit's floor.

`angle` is in radians and means the same as in `buildings.js`: the direction is `(cos, sin)` in `x` and `z`. It is the way a crane's jib points, the way a digger or lorry faces, and the line that a gate stands along.

An infill site at stage 1 with no pit has no entry in `buildings`.

A finished stage 5 building could be a normal row in `buildings.js`. Keep it here instead, so that one layer switch and one rule cover all of a site.

Generator writes `buildings.js` and `sites.js` together, because they share `styles`.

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
