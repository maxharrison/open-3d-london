# Model houses from flat pictures

This is the brief for an agent that models houses with a shop sign, houses on a corner, and fronts with character. Give it this file, a folder of its own with the facts and pictures, and the keys of its houses. About twelve houses in one session are a good size.

Write one Python script for each house, `<key>.py`, in your folder. It writes `<key>.glb` beside itself. The map is for people who walk and drive through the streets.

## What you have

- `facts.md`: for each house its fronts with their street, width and height, the likely number of floors, the names that OpenStreetMap has for it and its neighbours, and doubts about the pictures.
- `<key>.json`: the plan in British National Grid, `origin`, the left and right end of each front as one sees it from the street, the height of the pavement there, and roofs and chimneys from the height survey, in metres above the pavement. `from_front` is the distance behind the first front. `open` lists walls that touch no neighbour and are on no photo.
- `pictures/<key>a.jpg` and so on: each front laid flat. The rulers show metres, 50 pixels are 1 m. The house should begin at 2 m on the lower ruler. `-2` is the same front from another place.
- `common.py` and `block.py`, the helpers. Read both first. Use `House` for one front and `Block` for a corner, or for several buildings in one outline. `sample.py` and `sample_corner.py` are finished houses. They show how much is wanted, and not how your house looks. `kit.py` has more shapes, and `letters.py` draws plain capitals.
- `./look.sh <key>` runs your script, checks the file and shows the house beside its photos.

The plan is right about the width of a house and the survey about its height. The ruler of a picture can be up to a fifth wrong, so scale what you read to fit them.

## First: is it the right house?

A program placed the pictures. Look at the names, the house numbers on doors, and the ends of the front. If a picture is shifted by part of a house, model the house that you see. If it shows another house, do not model it. Say so at the end, with your reason.

## What the house needs

- Every floor and window in its place. Pictures are often tilted. Give all windows of a floor one height, and keep cornices level. Compare the number of floors with `facts.md`, and look again if yours is lower.
- Every door: the door of the shop, the door to the flats, and any passage, each with its frame, panels or glass, and the light above it. Look for the shop door when you have not found it.
- A lit shop: a room about 2 m deep behind the window, with light walls, and shelves, tables or plain goods like those that the photo shows. Use the material `clear` for the shop window. A flat dark pane looks worse than the houses that the map invents.
- What gives the front its character: blind arches, cornices, keystones, hoods, bay windows, pilasters, the stall riser under the shop window, railings, an awning.
- The name of the shop on its board, in plain letters made of shapes, at least 0.18 m high. It has to be legible from across the street: light on dark or dark on light, on a board of its own colour and never on bare brick, and not behind an awning or a lamp. Write what the board says. No logos or emblems, also not as a plain ring or square, no slogans, no adverts, no posters, no people, no number plates. When you cannot read the board, leave it blank.

## The rules

- `(0, 0, 0)` is the point `origin`, at the height `pavement` of the first front. `+X` is east, `+Y` is up and `+Z` is south. The helpers do this.
- The model is the whole house: fronts, sides, back and roof. It fills its plan, and its walls go at least 1.5 m below the pavement. Nothing stands out more than 0.15 m from the plan below 6 m, except an awning.
- At most 3,000 triangles and 12 materials. `brick`, `stone` or `stucco` give a wall a grain, `glass` is a mirror-like pane, and `clear` is glass to look through. `brick:red` is a second material with the finish of brick.
- One outline can hold several buildings. Give each part its own height, colour, windows and ground floor, with `parts()` in `block.py`. A house can also change its colour between floors.
- Take colours from the photo without direct sun, which is often `-2`. Evening sun turns brick orange and white paint yellow.
- What a hoarding, a van or leaves hide stays plain. Do not invent a shop there. But where you see piers and dark openings between them above a van, carry those down, so that no long blank wall is left, and say so.
- Write a sign that stands out from the wall on both of its sides, each to be read from its own side.
- Arches and patterns in the brick need a darker or lighter brick than the wall, or nobody sees them.
- Leave out a passage that goes through the house to a yard. Another program cuts it, where the map has it.
- The sun in the map makes brick more orange and brighter than its colour. Take red brick about a seventh darker than in the photo, and mix in some grey. A program lightens all brick again later, so do not correct it yourself.
- A roof keeps the colour of slate or lead. When you have too many materials, give up another one. A chimney stands on the roof and does not float over it.
- No textures, and no photo in the model. Backs and walls without a photo stay plain, and a program gives them windows.

## How to work

1. Look at the pictures and read `common.py`, `block.py` and the samples. Write all scripts.
2. Run `./look.sh` for each house, look at the picture, and correct the script, at most three times for each house.
3. Stop when `./look.sh` says "the file is fine".

Work alone, start no agents, use no web, and change nothing outside your folder. At the end, say in at most three lines for each house what differs from the photos and what is guessed.
