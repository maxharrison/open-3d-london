# Read house fronts from flat pictures

This is the brief for an agent that reads plain houses. Give it this file, the folder of the block and the keys of its fronts, and nothing else. About 20 fronts in one session are cheap, because the start of a session costs the most.

You get pictures of house fronts, laid flat. For each front, write down what is there, in metres. A program builds the house from your answer.

## What you have

- `pictures/<key>.jpg` is the front to read, and `pictures/<key>-2.jpg` the same front from another place, if there is one. The ruler at the left shows metres above the pavement, the ruler below shows metres to the right. 50 pixels are 1 metre, and the picture starts 34 pixels from the left edge of the file.
- `facts.md` says for each front: its street, how wide and how high the map and the height survey have the house, how many floors above the ground floor are likely, the names that OpenStreetMap has for it and for its neighbours, and at which height the upper edge of the picture lies.

The house to read should begin at 2 m on the lower ruler and be as wide as `facts.md` says. About 2 m of its neighbours show on each side.

## First: is it the right house?

A program placed the picture, and it can be wrong by part of a house or by a whole one. Look at the names, the house numbers on doors, and the ends of the front: a drainpipe, a change of brick, the end of a shopfront. Then write `place`:

- `"right"` when the house begins and ends within about 0.7 m of where it should. Read it where you see it.
- `"shifted"` when you are sure which house it is, but it stands further to the left or right. Read it where you see it.
- `"several"` when this front is more than one building, with other colours, heights or rows of windows, or when its upper floors have another colour than the lower ones. Say in `unsure` what you see, and read nothing. Somebody models it by hand.
- `"wrong house"` when it is another house, or when you cannot tell. Say why in `unsure`, name the house that you think it is, and read nothing.

## The answer

One JSON file, a list with one entry for each front, at the path in your task. All rectangles are metres on the rulers: `[left, right, bottom, top]`, with two decimals. Colours are `#rrggbb`. Take them from the photo without direct sun, which is often `-2`. Evening sun turns brick orange and white paint yellow.

```json
{
  "key": "07a",
  "place": "right",
  "wall": [2.1, 7.9],
  "base": 0.1,
  "top": 12.4,
  "material": "brick",
  "colour": "#a08050",
  "floors": [
    {"windows": [[2.9, 3.9, 4.6, 6.5], [5.4, 6.4, 4.6, 6.5]], "head": "square", "panes": [3, 4], "frame": "#ffffff", "trim": "none", "trim_colour": null, "recess": null, "keystone": null}
  ],
  "bands": [[11.2, 11.5, "#e8e4da"]],
  "ground": {
    "colour": "#204030",
    "windows": [[3.0, 5.6, 0.8, 2.7]],
    "doors": [[5.8, 6.5, 0.1, 2.3, "#204030", "shop"], [6.8, 7.6, 0.1, 2.3, "#101010", "house"]],
    "sign": {"box": [2.3, 7.7, 3.0, 3.6], "colour": "#204030", "name": "Name on the board", "letters": "#ffffff", "map": "same"},
    "awning": null
  },
  "railings": false,
  "unsure": ["what you could not see well"]
}
```

- `wall` is the left and right end of this house. `base` is where the front meets the pavement, and `top` is the top edge of its wall, without chimneys and without a roof above the wall.
- `material` is `brick`, `stone` or `render`, for the upper floors.
- `floors` lists the floors above the ground floor, from the lowest to the highest. Compare their number with the likely number in `facts.md`. If yours is lower, look again for a floor behind leaves or above the picture.
- A window is its whole opening: frame and glass, without sill, hood, brick arch or flower box. Windows of one row are at one height. If leaves or a pole hide a window that must be there, give it where its row and column say, and name it in `unsure`.
- `head` is `square`, `segment` for a shallow arch, or `arch`. `panes` is the number of panes across and up. `frame` is the colour of the bars, which can be dark.
- `trim` is what stands round the window: `none`, `brick` for brick in another colour, `flat` for a flat painted frame, or `hood` for a small roof on brackets. `recess` is the height of the top of a blind arch round the window, and `keystone` the colour of a wedge in the middle above it.
- `bands` are long level strips across the wall, such as a cornice: bottom, top, colour. A cornice at the top counts.
- List every door on the ground floor: `shop` for the door of the shop, `house` for a door to the flats or of a plain house, `passage` for a way through. A shop has a door nearly always. If you cannot find it, look beside and between the windows, and say so in `unsure`. A door never lies under a window.
- `ground.colour` is the main colour of the shopfront or of the ground floor wall.
- `sign` is the board over the shop with the name only: no slogan, no logo. Write what the board says and not what the map says. Never guess: when you cannot read it, take `hidden`. `letters` has to stand out from `colour`. `map` is `same` when it shows the name of the map or a short form of it, `other` when it shows another name, and `hidden` when you cannot read it. Then take the name of the map. `sign` is `null` when there is no board, and a list when one front holds several shops.
- `awning` is `null`, or `[left, right, bottom, top, colour, second colour or null]`.
- Write "mansard" in `unsure` when a steep roof with windows stands above the wall. It does not belong to `floors`.

Use only the files that you were given, and no web. You may cut out and enlarge parts of the pictures with a program of your own. Start no agents. Then run the check that your task names, and correct what it says once. When the file is valid, answer with one line: `done`, and the keys of the fronts that are not `right`.
