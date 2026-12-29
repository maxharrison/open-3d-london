# St Pancras station

| Model | Contents |
| --- | --- |
| `st-pancras-station` | The arched shed with its walls and the clock, the long flat roof in the north, the platforms with their openings, the tracks, the glass halls on Midland Road and Pancras Road |
| `st-pancras-hotel` | The hotel with its towers, the ramp, the way through the hotel to the trains, and the brick arch of the Underground at the corner of Pancras Road |
| `st-pancras-inside` | The arcade and all other ways on the level of the street, the shops, stairs, escalators and lifts, the glass walls and gates, the two statues, the long bar, and what stands on the platforms |

`st-pancras-inside.py` reads the axes and the heights from `st-pancras-station.py`. The simple files of all three together are the solid shape. The arcade lies at 17.44 m above sea level and the platforms at 24.04 m. The station and its inside stand at 16.99 m, the hotel at 17.97 m.

## Entrances

People walk from each of these to the arcade, the upper level and platforms 1 to 4, 11 and 12.

| Entrance | Middle |
| --- | --- |
| Midland Road, the glass hall | E529999.9 N183089.1 |
| Midland Road, two brick arches | E530039.6 N182971.2 and E530033.6 N182987.4 |
| Pancras Road, the glass hall, south and east side | E530092.0 N183125.7 and E530095.4 N183137.6 |
| Pancras Road, two brick arches | E530138.3 N183020.0 and E530136.3 N183024.0 |
| Pancras Road, the door in the north, opposite the Gridiron | E530073.9 N183180.4 |
| The coach road below the platforms, with the north door in its side | E529943.5 N183198.4 and E530039.9 N183247.9, door E529976.5 N183210.4 |
| Euston Road, up the ramp and through the arch of the hotel | E530167.2 N182903.8 |

## Closed ways down

The direction is the way a person walks in, in degrees clockwise from north. All gates are plain and dark.

| Middle | Direction | Floor | What it is |
| --- | --- | --- | --- |
| E530098.60 N183130.40 | 117 | 17.0 m | The Tube, from the notes of `kings-cross-tube`. It stands at the corner of the hall on Pancras Road, 2.8 m wide and 2.6 m high. |
| E530077.70 N183155.00 | 150 | 17.0 m | The Tube, from the same notes. It stands between the southeastern escalators, 2.8 m wide and 2.6 m high. |
| E530199.90 N182910.90 | 242 | 17.0 m | The brick arch of node/4281073750 in the hotel, 5.2 m wide and 3.94 m high. Its gate is .7 m behind the face. |
| E530014.8 N183110.7 and E530008.6 N183107.6 | 333 | 17.44 m | The escalators and the stair to the Thameslink trains. Their platforms lie deep below and are left out. |
| E530125.8 N182904.7 | 153 | 17.44 m | The south end of the arcade, the way to the western ticket hall and Euston Road. |

The floor lies .44 m above the floor of the first two gates. To join the Tube model, take out `underground` and let the floor slope down to them. Behind the second gate the floor of the model lies over the Tube's stair. `TUBE_OPEN = True` in `st-pancras-inside.py` cuts a hole of 3.3 by 7 m there and leaves out the gate. Its corners are E530076.27 N183154.19, E530079.13 N183155.81, E530082.59 N183149.73 and E530079.72 N183148.10.

The numbers for the arch of node/4281073750 put it 1.8 m before the corner of the hotel in OSM. The model has a block of brick for it, the end of the forecourt, which the survey shows and OSM has only as walls. The second arch in those notes, node/3951413141 at E530166.70 N182868.30, lies in the front of the ramp on Euston Road, 26 m before the hotel. It is not in this model.

The gate at E530155.50 N183249.40 lies in the Gridiron, 65 m outside the outline of the station.

## Tracks

The entry's `tracks` is as before: area, ends and rails did not move. One thing changed inside: the third pair of tracks, for platforms 3 and 4, now ends at the same line as its neighbours, 252 m north of the hotel. It used to run on through the shed, over the places where the openings above the arcade are. OSM and the photos show these trains ending there too.

The model has 11 tracks and 12 numbers. OSM has 13 tracks: two more for the continent in the shed, and a third for the southeastern trains.

## What is simplified or left out

- The stair in the hall on Midland Road is from the first model. The one in the hall on Pancras Road is gone. Two pairs of escalators north of the hall take its place, as in OSM. The eastern one stands 2 m further east, to leave room for the gate of the Tube.
- The stair from the western ticket hall up through the hotel, OSM way/483759596.
- The steps in the arch of the hotel. The platforms of the model lie 1.8 m above the forecourt, so 12 steps join them. The first ones also bridge the parapet of the map's ramp.
- The halls for departures and arrivals of the trains to the continent. Closed gates and doors stand before them.
- The pink writing in lights below the clock, and all other words.
- All lifts are closed glass shafts.

## What is guessed

The depth and the goods of the shops, the brick arches before the western shops, the exact line of the columns, and the places of benches, tables, signs, boards, lamps and machines.
