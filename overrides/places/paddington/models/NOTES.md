# Paddington station

| Model | Contents |
| --- | --- |
| `paddington` | The four roofs, the platforms, the tracks, the footbridge, the raised floor beside the taxi road and its canopy, the outside of the hall by the canal |
| `paddington-inside` | The gates, shops, boards, clock and statues, the Lawn with its two galleries, the stair up to the taxi road |
| `paddington-front` | The long building in Eastbourne Terrace with four ways through it, the glass canopy of the Elizabeth line, the taxi road, the glass box and the inside of the hall by the canal |

`station.py` has the axes, the shapes and the doors that all three share. The simple files of all three together are the solid shape.

## Closed ways down to the Underground

Each is a dark, closed gate in a steel frame, with a plain blue band above. The place is the middle of the opening, in British National Grid. The direction is the way a person walks through it, in degrees clockwise from north. Heights are in metres above sea level.

| Leads to | File | Easting | Northing | Direction | Floor | Width | Height |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Bakerloo, Circle and District lines, from the hall. Stairs and escalators. Behind the gate, a railing 9 m long stands round the hole, which is drawn as a flat dark field. | `paddington-inside.py`, `TUBE` | 526610.9 | 181276.1 | 137 | 25.26 | 6.7 | 2.4 |
| Circle and Hammersmith & City lines, from the hall by the canal | `paddington-front.py`, `canal_hall` | 526482.8 | 181522.1 | 213 | 28.24 | 6.5 | 2.7 |
| Elizabeth line, south end of the pit. Escalators. | `paddington-front.py`, `elizabeth` | 526548.2 | 181266.2 | 317 | 25.2 | 7.8 | 3.2 |
| Elizabeth line, north end of the pit. Escalators. | `paddington-front.py`, `elizabeth` | 526496.9 | 181320.9 | 137 | 24.8 | 7.8 | 3.6 |

The two gates of the Elizabeth line stand on the ground of the map, which slopes there. Their opening ends at 28.44 m. Two lifts stand in the pit between them, at E526523.8 N181292.7 and E526521.7 N181294.9.

## What lies below the street and is left out

- The pit of the Elizabeth line, and the steps from Eastbourne Terrace down to its square. The ground of the map slopes down there instead.
- The passage from the escalators of the taxi road into the shed. A stair along the wall of the raised road takes its place. It does not exist.
- Platforms 12, 14, 15 and 16. Platform 11 has no edge of its own.
