# Liverpool Street station

| Model | Contents |
| --- | --- |
| `liverpool-street` | The roof, the walls, the towers, the glass porches, the columns, the floor of the hall, platforms 1 to 10 with their tracks, the floor behind the entrances |
| `liverpool-street-inside` | The walkways at street level with their shops, the stairs and escalators, the gates, the departure board, the shops in the hall, platforms 11 to 17 with the hall that leads to them, the street above them, the piers and masts in Liverpool Street |

`liverpool-street-inside.py` reads the axes and the heights from `liverpool-street.py`. The simple files of both together are the solid shape. Both need the cut below. Without it, the ground of the map covers a part of the hall.

## The cut in the ground

`opens` in the entry of `local:model-liverpool-street` cuts the ground. The third number is the height of the street above sea level, from the ground of the map. At the north end the ground stays as it is. That needs a second area in `opens`, 8 m deep and without heights. Inside an area with a height the build lifts all of the ground, and it made spikes where the tracks come in. `OPENS` in `liverpool-street-inside.py` has the same corners along the station, and the street above the platforms follows them. Change both together. The build needs the code of `generator-tube`.

| Part of the cut | Floor above sea level |
| --- | --- |
| The hall, up to the ends of the tracks, about 38 m from its south side | 10.2 |
| Platforms, from the ends of the tracks to the north end | 10.2 to 9.6 |
| Track beds | 9.1 to 8.5 |
| The lowest foot of a wall | 6.0 |

The street above the hall in Bishopsgate and above platforms 11 to 17 is part of `liverpool-street-inside`. It is plain grey, because the map draws no paving inside the cut. Its underside is a ceiling at 14.4 m.

The tracks end in dark mouths in a closed wall at the north end. Nothing of the way between N181840 and N182080 is modelled.

## Closed ways to the Underground and the Elizabeth line

Each is a plain dark gate 3.2 m high, with its floor at 10.2 m above sea level. The place is the middle of the opening, in British National Grid, and comes from OSM. The direction is the way a person walks in, in degrees clockwise from north.

| Leads to | Middle | Direction | Width |
| --- | --- | --- | --- |
| Way down beside platform 1, way/145309253 | E533142.0 N181639.7 | 17 | 3.5 |
| Way down beside platform 11, way/109730953 | E533232.4 N181612.4 | 14 | 3.5 |
| Ticket hall of the Underground, way/109746158 | E533151.1 N181615.0 | 197 | 5.1 |

The Octagon Arcade to Broadgate, way/369553301, leaves the hall in the west. Its glass doors are closed, because it belongs to the building beside the station. Their middle is E533133.4 N181634.5, 13.3 m wide.

## What is left out

- The passage from the hall to the east side of Bishopsgate, way/377956236. It lies below the street, outside the cut.
- Platform 18, which has no track any more.

## What is guessed

The height of the ceilings, the columns between platforms 11 and 17, the piers and masts in Liverpool Street, the benches, signs, machines and the desk for information, and the goods in the shops.
