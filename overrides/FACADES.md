# Facade options

**Unfinished draft, paused by the user on 2026-12-23. Nothing here is built.**

Where it stopped:

- Generator and Engine answered the first version, and their answers are in.
- The glass types and the richer defaults are new. Nobody has checked them, and Engine is still finding out what the shader can vary. Three rows of the glass table are from memory and need a photo.
- Not started: the building types for the whole map, such as pubs, corner shops, terraces, mansion blocks, council estates, churches, schools and stations. Each needs its OSM tags, what makes it recognisable, what it falls back to and how many buildings in central London it covers.

The user chose five options in [CITY.md](CITY.md) and agreed to one change to `buildings.js` for all of them. After seeing Cornhill they asked for much more detail, so this version adds window surrounds, pilasters, dormers and glass types, and gives ordinary buildings a richer look with no override.

Generator works out a default for every building. The tags below only correct it from a photo. Every key follows the rules in the [README](README.md#building-appearance): strings, metres without units, and `null` to remove a value.

## What this is for

| Building | How it is made |
| --- | --- |
| An ordinary building | These defaults, with no override |
| A named building or one on a main street | These tags, set from a photo |
| An ornate front, a landmark or a tower known for its frame | A [3D model](MODELS.md) |

On Cornhill, 25 buildings modelled with the old options lacked these:

| Missing | Buildings | Covered by |
| --- | --- | --- |
| Arched openings on the ground floor | 8 | Option 4 |
| Pilasters or giant columns | 7 | Option 7 |
| A ground floor in another material or colour | 5 | Option 4 |
| Dormers in the roof | 4 | Option 8 |

## Tags

### 1. Different sides

Generator sorts each wall into one of three kinds:

| Kind | Rule | Look |
| --- | --- | --- |
| Front | Faces a named street within 25 m, with nothing as tall in between | The full style |
| Back | Any other open wall | Plain wall, smaller windows, no base, no cornice |
| Party | Within 0.5 m of a neighbour that is at least as tall | Blank |

| Key | Values | Default |
| --- | --- | --- |
| `map:sides` | `auto`, or `all` to use the front on every open wall | `auto` |
| `map:front` | Compass points separated by `;`, such as `N;W`. Open walls facing within 45° of one are fronts. | Worked out from the streets |
| `map:back:colour`, `map:back:material` | As `building:colour` and `building:material` | Stock brick for traditional classes, the front's material for the rest |
| `map:back:window:ratio` | 0 to 1 | Half of the front's |

Churches and monuments use `all`. If no wall of a building is a front, all its open walls are. Neighbouring walls in a curve always get the same kind.

### 2. Floor-by-floor windows

`map:floors` lists the floors from the ground up, separated by `;`. Each floor is `height/window height/window width/head`. Everything after the height is optional.

```json
"map:floors": "6/3.6/2/arch;4.6/2.9/1.5;4.2/2.4/1.5;3.2/1.6/1.4"
```

- The last entry repeats until `building:levels` is reached.
- Heights are proportions. Generator scales them to fit the wall below the cornice.
- `head` is `square`, `arch` or `circle`.
- A window size left out comes from the building's own `window:width` and `window:height`.
- A list longer than `building:levels` stops the check.

### 3. Doors, steps and porches

| Key | Values | Default |
| --- | --- | --- |
| `map:door` | `no`, `single`, `double`, `arch` | `double` for shops and offices, `single` for houses |
| `map:door:bay` | Bay number, counted from the left as seen from the street | A mapped entrance on that wall. Otherwise the middle bay of the longest front. |
| `map:door:colour` | A colour | Dark wood |
| `map:door:width`, `map:door:height` | 0.7 to 5 m, 1.8 to 6 m | By type |
| `map:door:steps` | 0 to 6 | 0 |
| `map:door:porch` | `none`, `hood`, `columns` | `none` |

One main door per building is enough. Other mapped entrances get a plain door. Generator places doors on the whole building, then gives each to the piece it falls on.

### 4. Shopfronts and ground floors

| Key | Values | Default |
| --- | --- | --- |
| `map:base:colour`, `map:base:material` | As for the building | The building's own |
| `map:base:opening` | `square`, `arch` | `square` |
| `map:shop:sign:colour` | A colour. Signs are blank, with no names or logos. | Dark |
| `map:shop:frame:colour` | A colour | The window frame colour |
| `map:shop:awning` | `no` or a colour | `no` |
| `map:shop:stall` | Height of the wall under the shop window, 0 to 1.2 m | 0.5 |

The `map:shop:` keys need `map:base:type=shopfront`. Generator uses that type by default when OSM has a shop, bank, pub, café or restaurant inside the building on the ground floor.

### 5. Cornices and ledges

| Key | Values | Default |
| --- | --- | --- |
| `map:top:depth` | How far the cornice sticks out, 0 to 1.5 m | 0.6 for `cornice`, 0.15 for `fascia` and `cap`, 0 for `parapet` |
| `map:top:brackets` | `yes`, `no` | `no` |
| `map:ledges` | Floor and depth pairs separated by `;`, such as `1:0.3;4:0.2`. Each ledge sits at the top of that floor. | One ledge of 0.2 m above the ground floor for `stone` and `brick` |

Cornices and ledges follow the front walls only. They meet neatly at a corner between two fronts and end flat elsewhere.

### 6. Window surrounds

| Key | Values | Default |
| --- | --- | --- |
| `map:window:surround` | `none`, `flat`, `hood`, `pediment`, `segment`, `mixed` | `flat` for `stone`, `hood` for `brick` built before 1914, `none` for the rest |
| `map:window:surround:floors` | Floors with the surround, separated by `;`. The others get `flat`. | The first floor above the ground |
| `map:window:surround:colour` | A colour | Pale stone |

`hood` is a small ledge on brackets. `mixed` alternates `pediment` and `segment` along the row, as at 39 Cornhill.

### 7. Pilasters and columns

| Key | Values | Default |
| --- | --- | --- |
| `map:pilaster` | `none`, `flat`, `half` for a half-round column | `none` |
| `map:pilaster:floors` | First and last floor, such as `2;4` | From the first floor to the cornice |
| `map:pilaster:every` | Bays between them, 1 to 6 | 1 |
| `map:pilaster:width` | 0.2 to 2 m | 0.6 |
| `map:pilaster:colour` | A colour | The wall's |

Real columns that stand clear of the wall need a 3D model.

### 8. Mansard roofs and dormers

| Key | Values | Default |
| --- | --- | --- |
| `roof:shape=mansard` with `roof:height` | A steep slope behind the parapet on every open wall, then a flat top. It now draws as `hipped`. | As mapped |
| `map:dormer` | `none`, `gable`, `arc`, `flat` | `gable` on a mapped mansard, `none` for the rest |
| `map:dormer:every` | Bays between them, 1 to 6 | 1 |

## Glass types

`map:glass` picks the look of a glass building. I read these from openly licensed photos. The colours are a first guess, to tune once Engine can show them.

| Type | Tint | Reflects | Frame | Between floors | Seen on |
| --- | --- | --- | --- | --- | --- |
| `silver` | Pale grey, `#a9b6bc` | Strongly | Hairline, 1.5 m apart | Thin pale line, with a dark louvred floor now and then | 22 Bishopsgate, 100 Bishopsgate |
| `mirror` | Sky blue, `#7fa0b4` | Almost a mirror | None visible | None visible | The Scalpel, the upper part of 1 Leadenhall Street |
| `clear` | Blue-green, `#627f8b` | Some | Thin steel, 1.5 m apart | Pale blind or slab, 0.6 m | Broadgate Tower, 201 Bishopsgate, the Leadenhall Building |
| `fins` | Dark, `#39434a` | Little | Bright upright fins 0.3 m deep, 1 to 1.5 m apart | Dark band | Tower 42, 20 Fenchurch Street |
| `bronze` | Brown, `#4a3f36` | Some | Dark frame, 1.5 m apart | Dark band, 1 m | Offices of the 1970s and 1980s, such as 99 Bishopsgate |
| `grid` | Blue-grey, `#5a7480` | Some | Stone or white metal, 0.4 m wide and 0.3 m deep, 3 m apart | The same frame | The lower part of 1 Leadenhall Street, 8 Bishopsgate, much of London Wall |
| `diamond` | Two tones, `#6f8790` and `#33434c` | Some | White steel in diamonds, 4 floors high | None | 30 St Mary Axe |

`diamond` is for one building, so a 3D model of the frame is better value. I list it for completeness.

I still need a photo of 20 Fenchurch Street, 99 Bishopsgate and Heron Tower close up. Their rows above are from memory.

| Key | Values | Default |
| --- | --- | --- |
| `map:glass` | A type from the table | See below |
| `window:colour`, `window:frame:colour` | A colour, to adjust the type | The type's |

**Default type**, using the first rule that fits:

1. `building:material` of `stone`, `concrete` or `metal` on the outline, with a glass class: `grid`.
2. Built before 1970: `grid`. From 1970 to 1994: `bronze`.
3. 120 m or taller and built since 2010, or with no date: `silver` or `mirror`.
4. Anything else: `clear`, `silver` or `grid`.

Where a rule offers a choice, Generator picks from the building's ID, so rebuilds stay the same and neighbours differ. Only 8 of the 23 City buildings over 90 m have a date in OSM, so rules 3 and 4 will decide most of them.

## Richer defaults

These apply to street fronts with no override. Values in a range vary with the building's ID, so a terrace does not look copied.

| | `stone` | `brick` | `terrace` | `mixed` and `plain` |
| --- | --- | --- | --- | --- |
| Floors, compared with an even split | Ground 1.3, first 1.15, top 0.8 | Ground 1.25, first 1.1, top 0.85 | Ground 1.1, first 1.2, top 0.75 | Ground 1.3, others even |
| Ground floor | Rusticated, with arches on 1 in 3 | Shop if mapped, or a painted stone base | Painted stone base | Shop if mapped, or large plain windows |
| Windows | Sashes, 2 panes wide | Sashes, 2 by 2 | Sashes, 3 by 4 | Large single panes |
| Surrounds | `flat`, and `mixed` on the first floor on 1 in 3 | `hood` in stone | None, with a flat brick arch | None |
| Ledges | Above the ground floor and below the top floor | Above the ground floor | Above the ground floor | Above the ground floor, 0.1 m |
| Top | Cornice, 0.5 to 0.8 m | Cornice, 0.3 to 0.5 m | Parapet | Parapet with a thin cap |
| Door | Double, with a hood | Single or double | Single, with 2 steps | Double, glazed |
| Roof | Flat, or the mapped shape | Mansard with dormers when LiDAR shows a steep edge | Mansard with dormers when LiDAR shows a steep edge | Flat |

Buildings with no useful tags fall into `plain`, which covers more than half of those on City streets. Better guesses there matter most:

- A building on the Historic England list that would be `plain` becomes `stone`.
- An unlisted one of up to 5 floors and under 400 m², between two neighbours, becomes `brick`.
- The rest stay `plain` with the richer look above.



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
[styles, rows, plant, facades, doors]
```

`plant` does not change. `styles` gains one value at the end, the glass type as a number, with 0 for none.

### Rows

Two values go in after `seed`, before the optional roof values:

```js
[rings, bottom, top, base, count, style, seed, facade, sides, shape, rise, angle, glazed]
```

| Value | Meaning |
| --- | --- |
| `facade` | Index into `facades`, or `-1` to draw the wall as it is drawn today |
| `sides` | One letter per wall, `f`, `b` or `p`, with all rings joined in order. Wall `i` runs from point `i` to the next point of its ring. An empty string means every wall is a front. |

`mansard` becomes a value of `shape`, with `rise` as the height of the slope.

### Facades

Rows with the same look share one record:

```js
[backStyle, floors, ground, ledges, surrounds, pilasters, dormers]
```

| Value | Meaning |
| --- | --- |
| `backStyle` | Index into `styles` for back walls. Party walls use its colour and material without windows. |
| `floors` | One `[top, windowWidth, windowHeight, sill, head]` per floor, in metres. `top` is above the shared `base`, and `sill` is above that floor's bottom. Engine draws only the floors between a row's bottom and top. An empty list keeps the even spacing. |
| `ground` | `[colour, scan, arch, sign, frame, awning, stall]`, or `0` for none. Colours are numbers, with `-1` for no awning. `scan` uses the same wall texture numbers as `styles`. |
| `ledges` | `[height, depth, thickness, brackets]` for each ledge and the cornice. `height` is above `base`. A negative one is below the top of the wall, so buildings of different heights can share a record. |
| `surrounds` | One `[kind, colour]` per floor, or an empty list. `kind` is 0 for none, 1 flat, 2 hood, 3 pediment, 4 segment and 5 mixed. |
| `pilasters` | `[bottom, top, width, depth, every, colour, round]`, or `0` for none. A negative `top` is below the top of the wall. |
| `dormers` | `[kind, every, width, height]`, or `0` for none. `kind` is 1 for gable, 2 arc and 3 flat. |

Generator does all the scaling, so Engine draws the numbers as they are.

### Doors

`doors` uses row numbers as keys, like `plant`. Each value is a list, because a building can have several:

```js
{ "1204": [[wall, along, width, height, type, colour, steps, porch]] }
```

`wall` counts like `sides`. `along` is the distance in metres from the wall's first point to the middle of the door. `type` is 0 for single, 1 for double and 2 for arch. `porch` is 0 for none, 1 for a hood and 2 for columns.

### Size

The City has 4,873 rows and 47,186 walls, and its `buildings.js` is 945 KB. I estimate about 130 KB more: 47 KB for `sides`, and the rest for facades and doors on 1,550 street-facing buildings. This is before compression, and it is not measured.

## Drawing and collisions

- Nothing here moves a wall, so the car hits the same walls as today.
- Ledges, doors, surrounds, pilasters and dormers go in a separate mesh for each cell, drawn only near the camera. From afar the wall still shows windows and colour.
- Each front floor with its own height is one more piece of wall.
- Porches are solid. Steps and awnings are not. Steps stay within 1 m of the wall.
- Brackets are off unless a tag turns them on.
- A 3D model that replaces a building hides all of these too.

## Checks

`overrides.py` stops on an unknown key, a value outside its range, a `map:floors` list that does not parse or is longer than `building:levels`, and a `map:shop:` key without a shopfront. Generator checks `map:door:bay` when it writes the building, because only then are the bays known.

## Questions

For Generator:

1. Can LiDAR tell a mansard from a flat roof with a set-back floor? Both rise within 1 to 3 m of the wall. On Cornhill, a mansard rises over 2 to 3 m and a set-back jumps in 1 m.
2. Is the Historic England list something you would add to the download? It is open data, and I matched 463 City buildings to it by position.

For Engine:

1. Which parts of a glass type can the shader vary cheaply? I listed tint, reflection, frame spacing, frame width and depth, and the band between floors.
2. Are fins better as real shapes near the camera, like pilasters, and painted lines far away?
