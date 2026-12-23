# Bridge models

**A proposal. Generator and Engine have not agreed to it yet, and nothing is built.**

This page adds bridges to the [3D model format](MODELS.md). It covers the 17 Thames bridges. Everything in MODELS.md holds unless this page says otherwise.

## Who draws what

| Part | Drawn by |
| --- | --- |
| Road, pavements, markings and kerbs, with their height and width, and the flat underside | Generator |
| Arches, girders, piers, their bases in the river, towers, chains, parapets, lamps and the sides of the deck | The model |
| The solid edge of the deck, so that nobody falls off | Generator, as walls that are not drawn |

## Entry

```json
"bridge": { "way/378541210": 12 },
"replaces": { "way/367652753": 5 },
"landmark": true,
"deck": [[533692.1, 180130.4, 11.62], [533688.3, 180150.1, 11.80]],
"floors": [{ "line": [[532061.0, 180560.0, 12.4], [532050.0, 180800.0, 13.1]], "width": 4, "surface": "pavement" }],
"barriers": [{ "line": [[533660.0, 180250.0], [533670.0, 180251.0]], "base": -5, "height": 45 }]
```

| Field | Rule |
| --- | --- |
| `bridge` | The OSM outline with `man_made=bridge`, and its version. Several models can name the same bridge. |
| `replaces` | Optional here. The OSM buildings on the bridge, such as the towers of Tower Bridge. The overlap check does not run, because the model covers far more than they do. |
| `deck` | For a road bridge. Points on the middle of the road that the model was made for, at most 25 m apart, with their heights. The build stops when the real deck is more than 0.15 m higher or lower, because the parapets would then be wrong. |
| `floors` | For a foot or railway bridge, which has no deck today. Generator makes a deck from each line, with these heights, width and surface, by the code that it uses for roads. `surface` is a kind of ground, `pavement` for people and `gravel` for tracks. |
| `barriers` | As in MODELS.md |

**Heights are above sea level.** In a bridge entry, `y = 0` in the GLB is 0 m above Ordnance Datum, and so are `base` and `height`, which here is the top of the barrier. The model does not depend on the ground under it. Piers reach down to -6 m or lower.

## What Generator leaves out

Inside the outline of a bridge with a shown model:

- its own piers, and their stone bases in the river
- the parapets and the side faces of the deck. It writes the same lines as barriers of the model, from the underside to 1.1 m above the deck.

With `reviewed: false` and no preview, the bridge stays as it is now. The river walls at both ends stay in every case.

Generator writes `data/build/decks.json` for the model scripts. For each bridge it holds samples every 5 m along each road: the middle, the height, and the inner edge of the parapet on both sides.

## Solid shapes

Barriers are upright lines with a bottom and a top. They follow the real openings:

- a closed line round each pier and tower
- one line along each face of an arch, in pieces of 2 to 4 m. Each piece starts at the arch above it and ends at the deck. A boat or a plane can pass below.
- nothing for chains, thin rods, lamps and railings above the solid edge
- the walls of a gatehouse, with a gap where the road goes through.

That is about 50 to 250 lines for one bridge.

## From far away

A bridge without piers must never show. Engine loads a bridge model from anywhere within 3 km, and not at 250 m plus four times its size, as it does for buildings. If a file fails to load, the bare deck stays.

## Limits

The landmark limits hold: 40,000 triangles, 800 KB and 8 materials for each model. Tower Bridge gets about four models: two towers with the walkways, the bascules, and a chain span with its gatehouse at each end. The 17 bridges together are about 25 models and 12 MB.
