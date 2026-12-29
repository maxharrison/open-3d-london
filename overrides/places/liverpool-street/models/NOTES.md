# Liverpool Street station

| Model | Contents |
| --- | --- |
| `liverpool-street` | The roof, the walls, the towers, the glass porches, the columns, the floor of the hall, platforms 1 to 10 with their tracks, the floor behind the entrances |
| `liverpool-street-inside` | The walkways at street level with their shops, the stairs and escalators, the gates, the departure board, the shops in the hall, platforms 11 to 17 with the hall that leads to them, the street above them, the piers and masts in Liverpool Street |

`liverpool-street-inside.py` reads the axes and the heights from `liverpool-street.py`. The simple files of both together are the solid shape. Both need the cut below. Without it, the ground of the map covers a part of the hall.

## The cut in the ground

This belongs into `properties` of `local:model-liverpool-street`, as soon as the build knows `opens`. The third number is the height of the street above sea level, from `map_ground` of the survey file. At the north end the ground stays as it is.

```json
"opens": [[
  [533128.6, 181621.8, 14.8], [533152.0, 181614.6, 14.85], [533175.5, 181607.3, 14.8],
  [533175.7, 181608.0, 14.8], [533236.7, 181589.1, 14.95], [533263.4, 181580.9, 15.05],
  [533268.0, 181595.6, 15.01], [533272.5, 181610.4, 14.95], [533280.6, 181607.9, 14.65],
  [533285.7, 181624.3, 14.55], [533290.8, 181640.8, 14.39], [533295.9, 181657.2, 15.05],
  [533301.8, 181676.3, 14.46], [533307.7, 181695.4, 14.9], [533313.6, 181714.5, 15.7],
  [533319.5, 181733.6, 15.8], [533324.7, 181750.3, 15.27], [533329.8, 181767.1, 14.92],
  [533335.0, 181783.8, 15.3], [533312.0, 181790.9, 15.84], [533288.9, 181798.0, 15.3],
  [533290.7, 181803.7, null], [533194.0, 181833.6, null], [533185.6, 181806.4, 13.9],
  [533181.2, 181792.1, 13.65], [533176.8, 181777.8, 13.4], [533170.8, 181758.7, 13.3],
  [533166.4, 181744.3, 13.5], [533161.4, 181728.1, 14.4], [533157.3, 181714.7, 14.65],
  [533152.0, 181697.5, 14.73], [533146.6, 181680.3, 14.73], [533141.3, 181663.1, 14.8],
  [533135.0, 181642.4, 14.62]
]]
```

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
