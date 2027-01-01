# Building styles

Steps 1 to 3 of [the build order](#order-to-build) are built.

| Part | State |
| --- | --- |
| The 24 styles and the seven glass types | Agreed on 2026-12-23 |
| The style of semi-detached houses, and brown tiles on detached houses | Agreed on 2026-12-26 |
| The seven stucco areas | Agreed on 2026-12-23 |
| Drawing and tile format | Engine's answers are in |
| Picking rules, tags and tile format | Generator's answers are in |

Every ordinary building gets a type, such as a pub or a Victorian terrace. The type decides its windows, doors, shopfront, roof and colours. [building_types.json](../rules/building_types.json) holds the look of each type. This page says how the type is picked, what each setting means, how to correct one building, and the tile format.

| Building | How it is made |
| --- | --- |
| An ordinary building | Its type, with no override |
| A named building or one on a main street | Its type, corrected with the tags below from a photo |
| An ornate front, a landmark or a tower known for its frame | A [3D model](MODELS.md) |

Modeller owns `building_types.json` and can tune a look without a change to the code. Generator reads it and Engine never sees it.

## Types

The counts come from a trial of the rules below, with the stucco areas, on 67,634 mapped buildings in the central area. It used OSM tags and LiDAR heights, taking the height that 90% of a roof is below. The real build will differ a little, because it draws parts and leaves some buildings out.

| # | Type | Name | Buildings | Share |
| --- | --- | --- | --- | --- |
| 1 | `victorian` | Victorian terrace | 18,120 | 26.8% |
| 2 | `terrace` | Georgian terrace | 9,329 | 13.8% |
| 3 | `period` | Older commercial building | 7,015 | 10.4% |
| 4 | `shop` | Shop with flats above | 4,805 | 7.1% |
| 5 | `outbuilding` | Garage, shed or other small building | 4,329 | 6.4% |
| 6 | `stucco` | Stucco terrace | 4,200 | 6.2% |
| 7 | `office` | Post-war office | 4,064 | 6.0% |
| 8 | `cafe` | Café or restaurant | 3,230 | 4.8% |
| 9 | `estate` | Council estate block | 2,852 | 4.2% |
| 10 | `mews` | Mews house | 2,460 | 3.6% |
| 11 | `mansion` | Mansion block | 1,744 | 2.6% |
| 12 | `house` | Detached house or villa | 1,139 | 1.7% |
| 13 | `flats` | New flats | 953 | 1.4% |
| 14 | `pub` | Pub | 794 | 1.2% |
| 15 | `school` | School | 559 | 0.8% |
| 16 | `hotel` | Hotel | 489 | 0.7% |
| 17 | `church` | Church | 368 | 0.5% |
| 18 | `glass` | Glass building | 212 | 0.3% |
| 19 | `hospital` | Hospital | 181 | 0.3% |
| 20 | `corner_shop` | Corner shop | 180 | 0.3% |
| 21 | `tower_flats` | Tower block | 151 | 0.2% |
| 22 | `theatre` | Theatre or cinema | 132 | 0.2% |
| 23 | `bank` | Bank | 118 | 0.2% |
| 24 | `warehouse` | Warehouse | 117 | 0.2% |
| 25 | `station` | Station | 93 | 0.1% |
| 26 | `semi` | Semi-detached house | - | - |

`semi` came later, for the suburbs. The [rules for it](#semi-detached-houses) give it to about 25,900 of the 284,500 mapped homes in the whole map, before the test of the height.

`map:building:class` accepts these names and overrides the rules. The old classes stay valid: `brick` and `stone` become the two looks of `period`, `mixed` becomes `office`, `plain` goes through the rules, and `monument` stays as it is.

## Picking the type

Use the first rule that fits. A use "inside" is a mapped point or area within the outline, on the ground floor or with no `level`. "Joined" means within 0.4 m of another building of more than 25 m². Height is the height that half of the building's ground area stays below, going by its parts and leaving out anything under 4 m. A tower on a low block then does not decide the type of the whole. Floors are `building:levels`, or the height less 1 m, divided by 3.3. "Home" means `building` is `house`, `residential`, `apartments`, `terrace`, `flats`, `detached`, `semidetached_house` or `dormitory`.

A `building=yes` counts as a likely home when at least 4 of the 10 nearest buildings with a clear tag are homes. A clear tag says what the building is, so `yes`, garages, sheds, roofs and the like do not count. Generator tested this on tagged buildings. Among workplaces, wrong homes fall from 46% to 23%. Real homes still found fall only from 95% to 94%.

1. `church`: `building` is `church`, `cathedral`, `chapel`, `synagogue`, `mosque`, `temple` or `bell_tower`, or it is `yes` with `amenity=place_of_worship`.
2. `station`: `building=train_station` or `railway=station`.
3. `outbuilding`: `building` is `garage`, `garages`, `shed`, `hut`, `kiosk`, `greenhouse`, `carport`, `roof`, `service`, `toilets`, `air_shaft` or something that floats, and it is under 12 m tall.
4. `theatre`: tagged as a theatre or cinema, or one is inside a building over 300 m² that is not a home or an office.
5. `hospital`: tagged as one, or over 200 m², not a home and inside an `amenity=hospital` area.
6. `school`: `building` is `school` or `kindergarten`, or it is `yes`, over 80 m² and inside an `amenity=school` area.
7. `outbuilding`: under 30 m² or under 4 m tall.
8. `pub`: tagged as one, or a pub is inside a building under 700 m² with up to 10 floors that is not an office or a hotel.
9. `hotel`: `building=hotel`, or `tourism=hotel` on a building over 250 m².
10. `bank`: tagged as one, or a bank is inside a building under 900 m² with up to 10 floors.
11. `warehouse`: `building` is `warehouse` or `industrial`.
12. 60 m or taller, or 18 floors or more: `tower_flats` for a home or in an estate. For the rest, `period` if built before 1935, or listed with no date, `office` if tagged as brick or stone, and `glass` otherwise.
13. `glass`: `building:material=glass`.
14. Under 600 m² and up to 7 floors, with `building=retail` or with a shop, café, restaurant, bar or takeaway inside: `corner_shop` for a food shop, newsagent, launderette or off-licence joined on one side at most, `cafe` for food and no shop, `shop` for the rest.
15. Flats, which means a home that is not `house`, `terrace`, `detached` or `semidetached_house`, and is over 280 m² if tagged `residential`:
    1. In an estate: `estate`. An estate is a `landuse=residential` area with "Estate" in its name or `residential=estate`.
    2. Named "Mansions" or "Chambers": `mansion`.
    3. Built since 1980: `flats`.
    4. A name ending in "House", "Tower", "Point", "Heights" or "Walk", with 3 floors or more and joined on one side at most: `estate`.
    5. Under 200 m² and joined: go on to rule 17.
    6. 36 m or taller, or over 10 floors: `tower_flats`. Mansion blocks are lower and older than the first towers, and rule 15.2 keeps the named ones.
    7. Joined with 5 floors or more, or a name ending in "Court", "Gardens" or "Lodge": `mansion`.
    8. Joined on one side at most with 4 floors or more: `estate`. Otherwise `flats`.
16. In an estate and over 120 m²: `estate`.
17. A home, or a `building=yes` that is a likely home, joined, and up to 260 m² and 22 m tall:
    1. `detached`, or not joined: `house`.
    2. One of the [semi-detached houses](#semi-detached-houses) below: `semi`.
    3. Under 10 m tall, not tagged `terrace`, and on a street with "Mews", "Yard", "Stables" or "Cottages" in its name: `mews`. The street is `addr:street`, or the nearest named one. Use the measured height first, and the mapped floor count only where there is none.
    4. Stucco by the material rule below: `stucco`.
    5. Built before 1840, or 4 floors or more and at least 12.5 m tall: `terrace`. Otherwise `victorian`. Then give the whole row the more common of the two, so that a terrace matches. A row is every `terrace` and `victorian` joined to the next. A tie is `victorian`.
18. Built since 1935: `office`.
19. Listed, tagged as stone, dated before 1935, or joined and up to 30 m tall and 1,200 m²: `period`.
20. Under 150 m² and 6 m tall: `outbuilding`. Otherwise `office`.

A mapped part gets a look of its own when it is 25 m or taller and rises to at least 1.5 times the height of the building:

- `tower_flats` on an estate or a tower block, or when it is tagged as a home.
- `office` when it is under 60 m, or has a mapped material.
- `glass` for the rest.

A `church`, `station`, `theatre`, `hospital`, `school`, `hotel`, `warehouse`, `period` or `glass` building keeps one look, and so does one with `map:building:class`. The tower of a church or of a grand old building belongs to the rest.

One outline tagged `terrace` holds several houses. Split its front into houses of 5.5 m for `victorian` and 6.5 m for `terrace` and `stucco`, and give each its own door and chimney.

### Semi-detached houses

`semi` is the suburban house from about 1920 to 1960: two floors, a tiled roof, and usually a bay window over both floors. It is for pairs and for rows of 3 or 4. A home that is not clearly from that time stays `victorian`. Outside a stucco area, a home gets `semi` when all of these are true:

- It is joined to one to three other homes, and the group has 2 to 4 homes.
- It is at most 11.5 m deep. Measure the longer side of the smallest rectangle round its outline.
- Its neighbours are like it. Take the 11 nearest homes that stand in groups of 2 to 4, with the home itself. At least 9 of them are at most 11.5 m deep.
- The highest part of its roof is at most 9.5 m above the ground. Use the height that 95% of the roof is below.
- It has no date before 1919.

Then a whole pair or row gets one type: `semi` when at least half of its homes pass, and `victorian` otherwise.

A tag `semidetached_house` alone is not enough, because Victorian pairs have it too. 1,529 houses with that tag are one outline that holds both homes. For them, use the shorter side as the depth. That part is not tried.

The depth tells old pairs from new ones, because older houses have a long wing at the back. OSM has a date for almost no house, so the rule was tried on districts whose age is known by name and from general knowledge. This is the share of homes in groups of 2 to 4 that gets `semi`:

| Built between the wars | Share | Older | Share |
| --- | --- | --- | --- |
| Downham estate | 98% | Barnes, Castelnau | 38% |
| Neasden | 97% | Brockley | 32% |
| Kingsbury | 91% | Walthamstow | 27% |
| Hanger Hill | 80% | Leyton | 19% |
| Kidbrooke and Shooters Hill | 68% | Kew, near its station | 14% |
| Wembley Park | 55% | East Dulwich | 10% |
| Mottingham and New Eltham | 36% | Crouch End | 7% |
| | | Forest Gate, Woodgrange | 5% |
| | | Bedford Park | 0% |

- The average is 75% against 17%. Without the neighbours it is 83% against 32%, and with each home on its own 73% against 16%.
- The height was tried only where the survey is here: Downham, Kidbrooke, Mottingham, Brockley, East Dulwich and Forest Gate.
- The older districts have newer houses in their gaps, so not all of their share is wrong. Nobody has counted those.
- It gives `semi` to about 25,900 of the 284,500 mapped homes in the whole map, before the height.

A detached house gets `semi` only among semis from the same time, when all of these are true:

- Of the 20 nearest joined homes, at least 14 are `semi`, and all 20 are within 200 m. Use the types after the rule for whole pairs.
- Its shorter side is at most 11.5 m, and its roof at most 9.5 m high, measured as above.
- It is `house` by the other rules, and outside a stucco area.

It draws a look as one home, with one door and one bay window. An outline with a front longer than 10.9 m holds more than one home, as above. By outlines alone, the rule takes 10% of the low detached houses between the wars and 2% of the older ones. It changes no house in central and 276 in the East. All other detached houses stay `house`, because no rule told new from old well enough. The best of those found 68% between the wars, but also 30% in the older districts.

#### Houses of the 1980s

`late` in `building_types.json` names areas that were built mostly in the 1980s, each as west, south, east and north. In them, `semi` always takes its last look: plain brick, a gabled roof and no bay window. They are Beckton and the old Surrey Docks in Rotherhithe, going by general knowledge. OSM has a date for only 8 of these houses in the whole map, so dates do not help. The Isle of Dogs is not in the list, because streets from the 1920s stand between the newer ones.

How they are drawn:

- One pair or row draws one look, with the same colours. Only the colour of the door differs.
- The roof covers the whole pair or row. A hipped roof on each half would make two pyramids.
- The number of houses is the number of homes that were joined, and not a share of the front. Homes are 5 to 9.5 m wide, so a pair can have a front of 18.6 m. Only one outline that holds several homes is divided by 6.8 m.
- The front door is at one end of each house and the bay window at the other. Houses mirror each other two by two: door, bay, bay, door. The third house of a row is like the first.
- Each house has its own window bays, whatever `bay` says: its width divided by 3.4 m and rounded, but at least 2. A house of 9.3 m has three: door, window, bay window. A row of four houses of 5.2 m then has eight windows on each floor, and not six. A window is at most 0.68 of its bay wide, and at most as wide as the look says.
- The side walls have the material of the upper floor, because the gap beside a pair shows them from the street.
- With `material` in its `base`, the ground floor is brick below render. The viewer paints a ground floor in another colour only for `rusticated`, so the base has that type. Its joints hardly show on brick.

The looks come from general knowledge, not from photos. Test houses with these numbers were drawn on the lawn of Greenwich Park, in a copy of finished tiles.

#### Their bay windows

A bay is one more row in `rows`, so the tile format and the viewer stay as they are. The test houses have such bays. This is the smallest version that reads as a bay from the street:

| Part | Size |
| --- | --- |
| Place | Centred on the window that it covers, at the end of the house away from the door |
| Outline | 2.84 m wide at the wall, 1.54 m wide in front, and 0.75 m deep, with slanted sides |
| Into the wall | It starts 0.3 m behind the wall. The slanted sides start 6 cm behind it, or a thin line of light shows. |
| Height | From the bottom of the house to 12 cm below its eaves, over both floors |
| Roof | Flat, in the colour of the house's roof. No parapet. |
| `sides` | `f` for the front and the two slanted walls, `p` for the rest |
| Style | As the house, but with a bay of 1.25 m, panes of 2x2 and a `cap` of 12 cm |
| Facade | As the house, with windows 99 m wide, which fill each wall. They are 0.56 of the ground floor and 0.52 of the upper floor high. No ledges. |

- In narrow houses, make the outline smaller by one factor, so that it is at most 0.82 of a window bay wide at the wall. A house of 5.2 m gets one of 2.13 m by 0.56 m. Leave it out below a factor of 0.7, which is a house of 4.85 m.
- Give the bay no door, chimney or plant, and leave it out of the far file.
- Leave it out where the front is within 1.5 m of a pavement or road, or where the outline already has a bay.
- A square bay needs only the same outline without the slant. It looked like a box, so all looks use the slanted one.

### Material

Only 5,797 buildings have `building:material`. For a terrace, use the first of these that gives an answer:

1. Its own tag.
2. The most common tag among the buildings joined to it, up to 4 houses along the row.
3. The most common tag of the 3 nearest tagged houses within 60 m.
4. The stucco area it stands in.
5. Brick.

Steps 1 to 3 find a material for only 16% of terraces. The stucco areas are marked by hand, and step 4 uses them.

### Stucco areas

`overrides/rules/districts.geojson` holds seven hand-drawn areas: Belgravia, Pimlico, Bayswater, Notting Hill, South Kensington, Little Venice and Regent's Park. Each has `map:wall=stucco` in its `tags`, and only reviewed ones count. They are drawn round named OSM streets. A building is in an area when the centre of its outline is.

- A terrace or Victorian house in an area, with no material from steps 1 to 3, becomes `stucco`.
- Some whole blocks of houses are mapped as one outline, and the rules above call them `period`, `office`, `flats`, `mansion` or `estate`. In an area, such a block also becomes `stucco` when it is tagged only `yes` or `residential`, has no name, material or date, and is 7.6 to 24 m tall. Its front is split into houses of 6.5 m.
- Other types in an area stay as they are, but use a stucco look where they have one.

About 3,200 buildings turn to stucco this way. The review page said 4,500, from before the rules for homes and mews changed. The file must reach `main` together with the code that reads it, because an older build stops on a layer that it does not know.

### Choosing a look

A type has one or more `looks`, each with a `weight`. Pick the look, and every colour and optional part, from the building's seed, so that neighbours differ and rebuilds stay the same. A mapped colour or material wins over the look's, and prefers a look with that material. A look with `like` copies the first look of another type and changes only the listed settings.

A building draws a number and takes it modulo the sum of the weights. To give a type more looks without changing buildings that are fine, make the new sum a multiple of the old one and repeat the old looks in the same places. `hotel`, `period`, `office` and `estate` do this, so some of their looks are in the list twice.

| Setting | Meaning |
| --- | --- |
| `wall` | Material, and the colours to pick from. Sunlight in the viewer makes brick and concrete brighter, and brick more orange, so their colours are set darker than they look. Multiply the red, green and blue that you want by 0.84, 0.87 and 0.92 for brick, and all three by 0.84 for concrete. |
| `floors` | For the `ground`, `first`, `middle` and `top` floors: share of height, window width in metres, window height as a share of the floor, and head. Two floors use `ground` and `top`. One floor uses `ground`. |
| `bay` | Target bay width in metres |
| `panes`, `frame` | Glazing bars as columns by rows, and the frame colour |
| `surround`, `first_surround` | Window surround, and the one for the floor above the ground |
| `base` | Ground floor type, with colours and height. `pubfront` is a painted wooden front with arched windows. With `material`, the ground floor is another wall, such as brick below render. |
| `shop` | Frame and sign colours, share with an awning, and stall height |
| `door` | Type, colours, steps and porch |
| `ledges` | As `map:ledges`. A negative floor counts from the top, so `-1` is below the top floor. |
| `top` | Type, depth and height |
| `roof` | Shape, finish and dormer type. `colours` replaces the usual colour of the finish. |
| `bay_windows`, `balcony`, `pilasters`, `gables` | As the tags below. `share` is the part of buildings that have them, and `every` is the bays between them. |
| `chimneys`, `corner_door`, `loading_bay` | On when `true`. A corner door goes on the corner of two fronts. A loading bay is a column of doors, one per floor. |
| `canopy` | Depth and colours. `board` adds a blank board on top. |
| `bands` | Colour of thin stone bands across the wall |
| `panels` | Colours of panels under the windows, one per building |
| `strips` | Windows run in unbroken bands |
| `garage` | Share of buildings with a garage door beside the front door. Each has one at most. |
| `reveal` | Depth of the window in the wall, in metres |
| `set_back_top` | The top floor is glazed and set back 1.2 m, inside the measured height. Generator writes it as a second row. |
| `wall_piers`, `buttresses` | Flat strips up the wall at each bay |

A type never changes the outline, the measured height or a mapped tower. Set-back floors, gables and chimneys are the only parts that go above the wall.

## Tags

### 1. Different sides

Generator sorts each wall into one of three kinds:

| Kind | Rule | Look |
| --- | --- | --- |
| Front | Faces a named street within 25 m, or a mapped public path or pedestrian square within 12 m, with nothing in the way | The full style |
| Back | Any other open wall | Plain wall, smaller windows, no base, no cornice |
| Party | Within 0.5 m of a neighbour, and less than 1.5 m taller than it, so no window fits above | Blank |

Another building is in the way of a front when it is at least half as tall as the wall. A part of the same building is in the way only when it is as tall as the wall. An open wall under 2.5 m long beside a front is part of that front. When a building has no front at all, every open wall becomes one.

| Key | Values | Default |
| --- | --- | --- |
| `map:sides` | `auto`, or `all` to use the front on every open wall | `auto` |
| `map:front` | Compass points separated by `;`, such as `N;W`. Open walls facing within 45° of one are fronts. | Worked out from the streets |
| `map:back:colour`, `map:back:material` | As `building:colour` and `building:material` | Plain stock brick in the `back` colour of `building_types.json` for brick, stone and stucco fronts, the front's material for the rest |
| `map:back:window:ratio` | 0 to 1 | Half of the front's |

Churches and monuments use `all`. If no wall of a building is a front, all its open walls are. Neighbouring walls in a curve always get the same kind.

### 2. Floor-by-floor windows

`map:floors` lists the floors from the ground up, separated by `;`. Each floor is `height/window height/window width/head`. Everything after the height is optional.

```json
"map:floors": "6/3.6/2/arch;4.6/2.9/1.5;4.2/2.4/1.5;3.2/1.6/1.4"
```

- The last entry repeats until `building:levels` is reached.
- Heights are proportions. Generator scales them to fit the wall below the cornice.
- `head` is `square`, `arch`, `segment` for a shallow arch, `point` or `circle`.
- A window size left out comes from the building's own `window:width` and `window:height`.
- A list longer than `building:levels` stops the check.

### 3. Doors, steps and porches

| Key | Values | Default |
| --- | --- | --- |
| `map:door` | `no`, `single`, `double`, `arch` | The type's |
| `map:door:bay` | Bay number, counted from the left as seen from the street | A mapped entrance on that wall. Otherwise the middle bay of the longest front. |
| `map:door:colour` | A colour | The type's |
| `map:door:width`, `map:door:height` | 0.7 to 5 m, 1.8 to 6 m | By door type |
| `map:door:steps` | 0 to 6 | The type's |
| `map:door:porch` | `none`, `hood`, `columns` | The type's |

One main door per building is enough. Other mapped entrances get a plain door. Generator places doors on the whole building, then gives each to the piece it falls on.

A building tagged `garage`, `garages` or `carport` gets a garage door in every bay of its longest front, and no other door. Other outbuildings get a plain door only. A mews house gets a garage door beside its front door in 60% of cases. In open photos of 16 mews streets in central London, 43 of the 68 houses that show their ground floor have a garage or coach door. They were counted by eye, and some of those doors no longer open.

### 4. Shopfronts and ground floors

| Key | Values | Default |
| --- | --- | --- |
| `map:base:colour`, `map:base:material` | As for the building | The building's own |
| `map:base:opening` | `square`, `arch` | The type's |
| `map:shop:sign:colour` | A colour. Signs are blank, with no names or logos. | The type's |
| `map:shop:frame:colour` | A colour | The type's |
| `map:shop:awning` | `no` or a colour | The type's |
| `map:shop:stall` | Height of the wall under the shop window, 0 to 1.2 m | The type's |

The `map:shop:` keys need `map:base:type=shopfront`. The type sets it for `shop`, `cafe` and `corner_shop`. `map:base:type` also accepts `pubfront`.

### 5. Cornices and ledges

| Key | Values | Default |
| --- | --- | --- |
| `map:top:depth` | How far the cornice sticks out, 0 to 1.5 m | The type's |
| `map:top:brackets` | `yes`, `no` | `no` |
| `map:ledges` | Floor and depth pairs separated by `;`, such as `1:0.3;4:0.2`. Each ledge sits at the top of that floor. | The type's |

Cornices and ledges follow the front walls only. They meet neatly at a corner between two fronts and end flat elsewhere.

### 6. Window surrounds

| Key | Values | Default |
| --- | --- | --- |
| `map:window:surround` | `none`, `flat`, `hood`, `pediment`, `segment`, `mixed` | The type's |
| `map:window:surround:floors` | Floors with the surround, separated by `;`. The others get `flat`. | The first floor above the ground |
| `map:window:surround:colour` | A colour | Pale stone |

`hood` is a small ledge on brackets. `mixed` alternates `pediment` and `segment` along the row, as at 39 Cornhill.

### 7. Pilasters and columns

| Key | Values | Default |
| --- | --- | --- |
| `map:pilaster` | `none`, `flat`, `half` for a half-round column | The type's |
| `map:pilaster:floors` | First and last floor, such as `2;4` | From the first floor to the cornice |
| `map:pilaster:every` | Bays between them, 1 to 6 | 1 |
| `map:pilaster:width` | 0.2 to 2 m | 0.6 |
| `map:pilaster:colour` | A colour | The wall's |

Real columns that stand clear of the wall need a 3D model.

### 8. Mansard roofs and dormers

| Key | Values | Default |
| --- | --- | --- |
| `roof:shape=mansard` with `roof:height` | A steep slope behind the parapet on every open wall, then a flat top. It now draws as `hipped`. | As mapped |
| `map:dormer` | `none`, `gable`, `arc`, `flat` | The type's, on a mansard only |
| `map:dormer:every` | Bays between them, 1 to 6 | 1 |

Generator fits small planes of 3 by 3 m to the LiDAR of each roof. Use the first rule that fits:

1. A mapped `roof:shape` wins.
2. A roof is pitched, whatever its type says, when more than 20% of it is a clean slope and that is more than its clean flat part. It is `hipped` where the type's roof is hipped, and `gabled` for the rest. Its height and the direction of its ridge come from the LiDAR.
3. A steep step behind the wall gives the type's `mansard`, if it has one.
4. Everything else is flat behind its parapet. Many London terraces look flat from the street, because their low roofs hide behind it.

About 14% of the Georgian terraces get a mansard this way. Generator tested the rules on roofs that OSM maps in central London:

| Mapped roof | Tested | Drawn as |
| --- | --- | --- |
| Gabled | 1,477 | 33% pitched |
| Hipped | 228 | 22% pitched |
| Mansard or gambrel | 311 | 9% mansard |
| Flat | 858 | 2% pitched, 3% mansard |

This is the whole rule, which also looks at the row, the outline and the height. So most pitched roofs and mansards are missed, but few flat roofs are drawn wrong.

A building too narrow for the inset outline gets a `hipped` roof instead, or a flat one if its outline does not allow that.

### 9. Bay windows, balconies and canopies

| Key | Values | Default |
| --- | --- | --- |
| `map:baywindow` | `none`, `canted`, `square` | The type's |
| `map:baywindow:floors` | First and last floor, such as `1;2`. A negative number counts from the top. | The type's |
| `map:balcony` | `none`, `iron` for a thin rail along the front, `slab` for a balcony per flat, `deck` for a walkway along the block | The type's |
| `map:balcony:floors` | As for bay windows | The type's |
| `map:canopy` | `no`, or its depth from 0.5 to 4 m | The type's |

- A bay window sticks out 0.6 m. Leave it out where the wall is within 1.5 m of a pavement or road, or where the outline already has the bay.
- Balconies stick out 0.4 m for `iron` and 1.2 m for `slab` and `deck`. They start above the ground floor and never hang over a road.
- A canopy is at least 2.6 m above the ground.

### 10. Gables and chimneys

| Key | Values | Default |
| --- | --- | --- |
| `map:gable:every` | Bays between gables along the top, 0 to 12. 0 means none. | The type's |
| `map:chimneys` | `yes`, `no` | The type's |

In a terrace, each house has one chimney stack on a party wall. A chimney that is mapped or already found in LiDAR replaces it.


## Glass types

`map:glass` picks the look of a `glass` building. Lengths are in metres. The rest are 0 to 1.

| Type | Tint | Mirror | See in | Pane width | Frame | Depth | Floor band | Blinds | Lit | Fins | Print |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `silver` | #a9b6bc | 0.75 | 0.3 | 1.5 | 0.05, #c9ced0 | 0.05 | 0.35, #c9d0d2 | 0.1 | 0.05 | 0 | 0 |
| `mirror` | #7fa0b4 | 0.95 | 0.05 | 1.5 | 0.02, #7f97a5 | 0 | 0 | 0 | 0.02 | 0 | 0 |
| `clear` | #627f8b | 0.4 | 0.8 | 1.5 | 0.08, #8b9396 | 0.1 | 0.6, #cfd3d0 | 0.35 | 0.25 | 0 | 0 |
| `fins` | #4d5f6b | 0.45 | 0.4 | 1.4 | 0.12, #d9dcdb | 0.1 | 0.9, #5a666d | 0.15 | 0.12 | 0.3 | 0 |
| `bronze` | #4a3f36 | 0.55 | 0.25 | 1.5 | 0.12, #3a322b | 0.1 | 1.0, #3a322b | 0.2 | 0.1 | 0 | 0 |
| `grid` | #5a7480 | 0.45 | 0.5 | 3.0 | 0.4, #cfc8ba | 0.3 | 0.5, #cfc8ba | 0.25 | 0.15 | 0 | 0 |
| `dotted` | #8fa3a6 | 0.45 | 0.35 | 1.5 | 0.06, #aab2b3 | 0.05 | 0.8, #c5ccca | 0.1 | 0.1 | 0 | 0.45 |

- Mirror is how much it reflects, and see in is how far you see into the room.
- Depth is how far the glass sits behind the frame. Fins are how far upright fins stick out, up to 0.3.
- Blinds and lit are the share of panes. Print is the strength of pale lines on the glass.
- Examples: `silver` is 22 Bishopsgate, 100 Bishopsgate; `mirror` is The Scalpel; `clear` is Broadgate Tower, Heron Tower; `fins` is 99 Bishopsgate, Tower 42; `bronze` is 140 London Wall; `grid` is America Square, 8 Bishopsgate; `dotted` is 20 Fenchurch Street.

The look of each comes from open photos of these buildings. The numbers are a first guess, to tune once Engine can show them. Deeper fins and diagonal frames need a 3D model.

| Key | Values | Default |
| --- | --- | --- |
| `map:glass` | A type from the table | See below |
| `window:colour`, `window:frame:colour` | A colour, to adjust the type | The type's |

Use the first rule that fits. Where a rule lists several, pick from the seed.

1. `building:material` is `stone`, `concrete` or `metal`: `grid`.
2. Built before 1970: `grid`. From 1970 to 1994: `bronze` or `fins`.
3. 120 m or taller: `silver`, `mirror`, `fins` or `dotted`.
4. Anything else: `clear`, `silver`, `grid` or `dotted`.

Few towers have a date in OSM, so rules 3 and 4 decide most of them.

## Tall buildings

The maintainer agreed to the six styles on 2026-12-28. Engine has drawn all six in a trial at Canary Wharf, and they cost at most 0.17 ms a frame. The [entries for the 63 towers and River Park Tower](../places/tower-styles/buildings.geojson) wait for the maintainer's approval. No finished map has the styles yet.

Batches 6 to 11 of [the list of towers](TOWERS.md) hold 63 towers without a model. About two thirds are flats. The whole map of 2026-12-27 has about 590 buildings without a model that reach 60 m, these 63 among them. About 210 reach 80 m and 100 reach 100 m. OSM alone gives fewer, because many have a height only from the survey. The count goes by the top, so a few with a spire or a chimney are in it. Today they are plain boxes with small windows or blue glass, and people see them from everywhere. Six styles do more for the skyline than 63 single models.

| Key | Values | For |
| --- | --- | --- |
| `map:tower` | A style from the table below | Picks the style of a building of 60 m or more. Without it, the rules below pick. |
| `map:tower:colour` | A colour | What stands out: the balcony edges, the solid panels, the fins or the thin lines. For `frame` it is the colour of the wall. |
| `map:tower:every` | Whole number, 0 to 12 | `stacks`: a column of balconies every so many bays. `panels`: 1 if the panels change places at every floor, 0 if not. |
| `map:tower:share` | 0 to 1 | `panels`: the share of solid panels |

`building:colour` gives the wall and `window:colour` the glass. The page shows a colour brighter than it is in the file, so take one a little darker and greyer than in the photo. A style goes for all floors above the ground floor and for all sides. None of the 63 needs two styles above each other. Five look different from side to side: 10 George Street, The Heron, Vega, The Stratford and Gladwin Tower. They get the style that most people see.

The height is the one that half of the footprint stays below, so that a spire does not decide. A mapped part that gets [a look of its own](#picking-the-type) is judged by its own height. Otherwise a tower on a wide podium would count as low.

| Style | What people see from afar | Made from |
| --- | --- | --- |
| `bands` | A pale line at every floor, with a dark gap below it. Balconies run round the whole tower. | Slab balconies on every bay |
| `stacks` | Upright dark columns of balconies between flat walls | Slab balconies on some bays |
| `frame` | A deep grid of brick, stone or concrete with large windows | The look of `flats` with a deeper `reveal` and piers |
| `panels` | Glass and solid panels that change places from floor to floor | New |
| `fins` | Upright lines on glass | The glass type `fins` |
| `sheet` | Smooth glass with thin lines | The glass types `silver`, `mirror` and `clear` |

### Rules

Use the first rule that fits. Where a rule lists several, pick from the seed.

1. A model replaces the building: none.
2. An estate, or built before 1990: `tower_flats` as today.
3. `building:material` is `brick`, `stone` or `concrete`: `frame`, or `stacks` for homes.
4. Homes: `bands`, `stacks`, `frame` or `panels`.
5. The rest: `sheet`, `fins`, or `grid` from the glass types.

Rule 2 is weak, and that is known. Few towers have a date in OSM, so the tag for an estate decides nearly alone. A block of the 1960s without either tag gets a modern style, until somebody gives it `map:tower` or a date.

Few have a material either. Of the 63, three have a date and six have a material. So Modeller tagged the 63 by hand with `map:tower` and colours. 44 are from one or two open photos each. For the other 19 no open photo shows the tower clearly, so they are guesses, and their entries say so. The rules are for the other towers.

### Near and far

The wall shader reaches about 950 m from the camera on High, 750 m on Medium and 550 m on Low. Beyond that, up to 5 km, a building is a plain block from the far file, with one colour at each corner and one share of glass. So the skyline needs a step of its own.

- From afar, `bands` and `sheet` need only the right values. The far shader already draws level bands on a wall with more than 45% glass. Generator writes a pale colour and the right share of glass.
- `stacks`, `panels` and `fins` have no sign in the far file. They could use a few reserved values of the share of glass. Generator and Engine agree on that last, once everybody sees what colour and glass alone give.

### What is new for the wall shader

Everything else is already part of steps 4 and 5 of [the build order](#order-to-build).

- Painted balconies. The plan draws a balcony only near the camera. On a tower the wall shader paints it too: a pale strip and a shadow at the foot of the floor. Real balconies near the camera come as planned.
- A facade of a tower gets a ninth value after `extras`, `tower`: `[style, colour, every, share]`. The style is 1 for `bands`, 2 `stacks`, 3 `frame`, 4 `panels`, 5 `fins` and 6 `sheet`. `every` and `share` are 0 where a style does not use them.
- A script can write `tower` and the colours into a finished map, without a new build. It also has to paint the blocks in the far file again, or a tower changes its colour as you come closer.

### Limits

- The outline and the height stay as they are. A twist, a slope or a round corner that OSM does not have still needs a model.
- A painted balcony is flat. It has no depth when you look along the wall.

### Order

1. The far colours and shares of glass of all six styles, because people see those from everywhere.
2. Glass types, as planned. This gives `fins` and `sheet`.
3. `frame`, which needs only a look in `building_types.json`.
4. Balconies in the wall shader, for `bands` and `stacks`.
5. `panels`.
6. Signs in the far file for `stacks`, `panels` and `fins`, if they are still missed.

Check steps 1 and 6 on Canary Wharf from Greenwich Park, about 2 km away. Check the others from less than 900 m. Look by day and at dusk.

## Example

39 Cornhill, a stucco front with an arched ground floor:

```json
"tags": {
  "building:levels": "3",
  "building:material": "plaster",
  "building:colour": "#b5a09a",
  "map:floors": "6.5/4/2/arch;5/3/1.5;4.2/2.4/1.5",
  "map:door": "double",
  "map:door:bay": "5",
  "map:door:colour": "#5a3a28",
  "map:base:opening": "arch",
  "map:top:type": "cornice",
  "map:top:depth": "0.8",
  "map:ledges": "1:0.5;2:0.3"
}
```

## Tile format

`buildings.js` now holds `[styles, rows, plant]`. It becomes:

```js
[styles, rows, plant, facades, doors, glass]
```

`plant` does not change. `styles` gains one value at the end, an index into `glass`, or `-1` for none. Engine puts `glass` and `facades` in a lookup table for the wall shader. `glass` holds the used rows of the glass table as numbers, in its column order, with the frame and band colours after their widths and `-1` for no band colour.

### Rows

Four values go in after `seed`, before the optional roof values. `inset` goes at the end:

```js
[rings, bottom, top, base, count, style, seed, facade, sides, tall, paint, shape, rise, angle, glazed, inset]
```

| Value | Meaning |
| --- | --- |
| `facade` | Index into `facades`, or `-1` to draw the wall as it is drawn today |
| `sides` | One letter per wall, `f`, `b` or `p`, with all rings joined in order. Wall `i` runs from point `i` to the next point of its ring. An empty string means every wall is a front. |
| `tall` | Height in metres of the whole front above `base`. Floors are shares of it, so a part that starts higher up still lines up. |
| `paint` | `[frame, sign, awning, panel]` as colour numbers, with `-1` for none, or `0` when it has none of them. `frame` is always `-1`, because the colour of a shop's frame is in `ground`. |
| `inset` | Rings of the flat top of a mansard, in the same form as `rings`. Left out for every other shape. |

`mansard` becomes a value of `shape`, with `rise` as the height of the slope. Generator works out `inset`, so Engine only joins the two outlines.

- `inset` is always the last value. Write `0` for any optional value before it that a row does not use, such as `glazed`.
- `inset` has the same rings as `rings`, with the same number of points in each, all in the same order.
- It may touch `rings`, and its points may coincide.
- It must not cross itself.
- When the inset fails, because the building is too narrow, the roof splits or a ring would cross itself, write a `hipped` roof where the outline allows it. Otherwise write a flat roof.

A set-back top floor is a second row. Its `rings` are the inset outline and its `bottom` is the top of the floor below. The main row stops there, so the total height does not change. When a 3D model replaces the building, its `rows` in `models.js` include this row too.

### Facades

A facade holds shares and floor numbers instead of heights in metres. This is a change from the first draft. Buildings of the same look and floor count then share one record, whatever their height.

```js
[backStyle, floors, ground, ledges, surrounds, pilasters, dormers, extras, tower, fronts]
```

| Value | Meaning |
| --- | --- |
| `backStyle` | Index into `styles` for back walls. Party walls use its colour and material without windows. |
| `floors` | One `[share, windowWidth, windowHeight, sill, head]` per floor. `share` is of `tall`, and all add up to 1. `windowWidth` is in metres. `windowHeight` and `sill` are shares of the floor. Engine draws only the floors between a row's bottom and top. `head` is 0 for square, 1 arch, 2 circle, 3 segment and 4 point. |
| `ground` | `[kind, colour, scan, arch, stall]`, or `0` for none. `kind` is the base type's number. `colour` is the frame colour of a shop. `scan` uses the same wall texture numbers as `styles`. |
| `ledges` | `[floor, depth, thickness, brackets]` for each ledge and the cornice. A ledge sits at the top of its floor. The number of floors is the top of the wall. |
| `surrounds` | One `[kind, colour]` per floor, or an empty list. `kind` is 0 for none, 1 flat, 2 hood, 3 pediment, 4 segment and 5 mixed. |
| `pilasters` | `[firstFloor, lastFloor, width, depth, every, colour, round]`, or `0` for none |
| `dormers` | `[kind, every, width, height]`, or `0` for none. `kind` is 1 for gable, 2 arc and 3 flat. |
| `extras` | A list of `[kind, firstFloor, lastFloor, every, depth, colour]`. `kind` is 1 for a canted bay window, 2 square bay window, 3 iron balcony, 4 slab balcony, 5 deck, 6 gable, 7 chimneys, 8 canopy, 9 canopy with a board, 10 stone bands, 11 panels, 12 window strips, 14 loading doors and 15 piers. |
| `tower` | `[style, colour, every, share]` of a tall building, or `0` |
| `fronts` | Where the windows of a real house stand, see [PIECES.md](../../generator/PIECES.md#near-file-of-a-cell). Left out for all others. |

### Doors

`doors` uses row numbers as keys, like `plant`. Each value is a list, because a building can have several:

```js
{ "1204": [[wall, along, width, height, type, colour, steps, porch, foot]] }
```

`wall` counts like `sides`. `along` is the distance in metres from the wall's first point to the middle of the door. `type` is 0 for single, 1 for double, 2 for arch and 3 for a garage door. `porch` is 0 for none, 1 for a hood and 2 for columns. `foot` is the height of the pavement at the door above the row's `base`, in metres, and is below 0 where the ground falls away. A corner door sits at the end of a wall, with `along` as 0.

### Size

Generator expects the central `buildings.js` to grow from 12.5 MB to between 18 and 20 MB. `sides` is the largest addition, at about one character per wall. Facades stay few, because each look has only a handful of floor counts and options.

## Drawing and collisions

- Nothing here moves a wall, so the car hits the same walls as today, with two exceptions. Bay windows on the ground floor and porches are solid.
- Steps, awnings, balconies and canopies are not solid. Steps stay within 1 m of the wall.
- Chimneys, gables and mansards are always drawn, in a plain form. They shape the skyline.
- Chimney pots, dormers, ledges, doors, surrounds, pilasters and the other extras are drawn only near the camera. Bay windows appear at about 120 m.
- Walls are not cut into floors. The wall shader reads the facade and draws windows, colour, bands and panels at any distance.
- Fins are real shapes near the camera and painted lines far away.
- Close detail costs about 0.5 ms a frame or less, for 360 triangles per house within 120 m. Engine measured this with plain boxes. The extra cost of the wall shader is not measured yet.
- Brackets are off unless a tag turns them on.
- A 3D model that replaces a building hides all of these too.

## Order to build

1. The types and their rules, with today's drawing. This changes only colours, materials, bays and window sizes, so it can merge alone. Roof shapes wait for step 3.
2. Sides, floors, doors and shopfronts.
3. Ledges, surrounds, mansards, dormers and chimneys.
4. Glass types.
5. Bay windows, balconies, gables, canopies and pilasters.

## Checks

`overrides.py` stops on an unknown key, a value outside its range, a `map:floors` list that does not parse or is longer than `building:levels`, and a `map:shop:` key without a shopfront. Generator checks `map:door:bay` when it writes the building, because only then are the bays known. It also stops if `building_types.json` has an unknown setting or a type is missing.

## Later

- The Historic England list, after a check of its licence. OSM marks only 661 listed buildings in the central area, so rule 19 misses most of them. 463 City buildings match the list by position.
