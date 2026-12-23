# Facade options

**Draft for Generator and Engine to check. Nothing here is built yet.** The user chose these five options in [CITY.md](CITY.md) and agreed to one change to `buildings.js` for all of them.

Generator works out a sensible default for every building. The tags below are only for correcting it from a photo. Every key follows the rules in the [README](README.md#building-appearance): strings, metres without units, and `null` to remove a value.

## What Cornhill showed

I modelled 25 buildings on Cornhill with today's options and noted what could not be drawn.

| Missing | Buildings | Covered here |
| --- | --- | --- |
| Arched openings on the ground floor | 8 | Yes, option 4 |
| A ground floor in another material or colour | 5 | Yes, option 4 |
| Pilasters or giant columns | 7 | No |
| Dormers in the roof | 4 | No |

No building shows a door, and every building has the same front on all sides. Pilasters came up more often than I expected when I ranked them ninth, so they are the best candidate for the next change.

## Tags

### 1. Different sides

Generator sorts each wall into one of three kinds:

| Kind | Rule | Look |
| --- | --- | --- |
| Front | Faces a named street within 25 m, with no other building in between | The full style |
| Back | Any other open wall | Plain wall, smaller windows, no base, no cornice |
| Party | Within 0.5 m of a neighbour | Blank |

| Key | Values | Default |
| --- | --- | --- |
| `map:sides` | `auto`, or `all` to use the front on every open wall | `auto` |
| `map:front` | Compass points separated by `;`, such as `N;W`. Open walls facing within 45° of one are fronts. | Worked out from the streets |
| `map:back:colour`, `map:back:material` | As `building:colour` and `building:material` | Stock brick for traditional classes, the front's material for the rest |
| `map:back:window:ratio` | 0 to 1 | Half of the front's |

Buildings on their own, such as churches and monuments, use `all`.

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

One main door per building is enough. Other mapped entrances get a plain door.

### 4. Shopfronts and ground floors

| Key | Values | Default |
| --- | --- | --- |
| `map:base:colour`, `map:base:material` | As for the building | The building's own |
| `map:base:opening` | `square`, `arch` | `square` |
| `map:shop:sign:colour` | A colour. Signs are blank, with no names or logos. | Dark |
| `map:shop:frame:colour` | A colour | The window frame colour |
| `map:shop:awning` | `no` or a colour | `no` |
| `map:shop:stall` | Height of the wall under the shop window, 0 to 1.2 m | 0.5 |

The `map:shop:` keys need `map:base:type=shopfront`. Generator uses that type by default when OSM has a shop, bank, pub, café or restaurant inside the building.

### 5. Cornices and ledges

| Key | Values | Default |
| --- | --- | --- |
| `map:top:depth` | How far the cornice sticks out, 0 to 1.5 m | 0.6 for `cornice`, 0.15 for `fascia` and `cap`, 0 for `parapet` |
| `map:top:brackets` | `yes`, `no` | `no` |
| `map:ledges` | Floor and depth pairs separated by `;`, such as `1:0.3;4:0.2`. Each ledge sits at the top of that floor. | One ledge of 0.2 m above the ground floor for `stone` and `brick` |

Cornices and ledges follow the front walls only.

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

`styles` and `plant` do not change.

### Rows

Two values go in after `seed`, before the optional roof values:

```js
[rings, bottom, top, base, count, style, seed, facade, sides, shape, rise, angle, glazed]
```

| Value | Meaning |
| --- | --- |
| `facade` | Index into `facades`, or `-1` to draw the wall as it is drawn today |
| `sides` | One letter per wall, `f`, `b` or `p`, with all rings joined in order. Wall `i` runs from point `i` to the next point of its ring. An empty string means every wall is a front. |

### Facades

Rows with the same look share one record:

```js
[backStyle, floors, ground, ledges]
```

| Value | Meaning |
| --- | --- |
| `backStyle` | Index into `styles` for back walls. Party walls use its colour and material without windows. |
| `floors` | One `[top, windowWidth, windowHeight, sill, head]` per floor, in metres. `top` is above `base`, and `sill` is above that floor's bottom. An empty list keeps the even spacing. |
| `ground` | `[colour, scan, arch, sign, frame, awning, stall]`, or `0` for none. Colours are numbers, with `-1` for no awning. `scan` uses the same wall texture numbers as `styles`. |
| `ledges` | `[height, depth, thickness, brackets]` for each ledge and the cornice, with `height` above `base` |

Generator does all the scaling, so Engine draws the numbers as they are.

### Doors

`doors` uses row numbers as keys, like `plant`. Each value is a list, because a building can have several:

```js
{ "1204": [[wall, along, width, height, type, colour, steps, porch]] }
```

`wall` counts like `sides`. `along` is the distance in metres from the wall's first point to the middle of the door. `type` is 0 for single, 1 for double and 2 for arch. `porch` is 0 for none, 1 for a hood and 2 for columns.

### Size

The City has 4,873 rows and 47,186 walls, and its `buildings.js` is 945 KB. I estimate about 110 KB more: 47 KB for `sides`, and about 60 KB for facades and doors on 1,550 street-facing buildings. This is before compression, and it is not measured.

## Drawing and collisions

- Nothing here moves a wall, so the car hits the same walls as today.
- Steps, porches and awnings are not solid. Keep steps and porches within 1 m of the wall, so the car clips little.
- Ledges, doors and awnings are small. Engine can leave them out beyond a distance it picks.
- A 3D model that replaces a building hides its doors and ledges too.

## Checks

`overrides.py` stops on an unknown key, a value outside its range, a `map:floors` list that does not parse or is longer than `building:levels`, a `map:door:bay` beyond the last bay, and a `map:shop:` key without a shopfront.

## Questions

For Generator:

1. Is "a named street within 25 m with nothing in between" cheap enough to test for every wall in central London?
2. A building passage splits one building into several rows. Can `sides`, `floors` and the door stay right on each piece?
3. An upper part that steps back from the street still faces it. Should it count as a front? I think so.

For Engine:

1. Different floor heights could be drawn as one wall quad per floor, with no change to the window shader. Is that affordable when only front walls with a `floors` list are split?
2. Can ledges and doors share the mesh that draws parapets and rooftop units?
3. Is it acceptable that steps and porches are not solid?
