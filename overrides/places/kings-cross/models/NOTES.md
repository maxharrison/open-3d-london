# King's Cross station

| Model | Contents |
| --- | --- |
| `kings-cross` | The front with its tower, the two sheds, the offices on both sides, the roof and the floor of the western concourse, the shed of platforms 9 to 11, all platforms and tracks but platform 0 |
| `kings-cross-inside` | The shops and the balcony of the concourse, the escalators and lifts, the gates, the boards, the stair to the pub, the footbridge, platform 0, what stands on the platforms, the masts and benches on the square |

`kings-cross-inside.py` reads the axes and the heights from `kings-cross.py`. The simple files of both together are the solid shape. The hall lies at 17.2 m above sea level, the balcony at 21.4 m and the footbridge at 22.5 m.

## Closed ways down to the Underground

The places come from the notes of `kings-cross-tube`, in British National Grid. The direction is the way a person walks in, in degrees clockwise from north. Each gate is plain and dark, 2.8 m wide and 2.6 m high, with its floor at 17.0 m.

| Middle | Direction | OSM entrance | Where it is |
| --- | --- | --- | --- |
| E530215.60 N183104.70 | 180 | node/3951416907 | In the hall, below the northern departure board. A railing 9 m long stands round the hole behind it, which is drawn as a dark field with steps. |
| E530183.00 N183085.30 | 90 | node/3951416904 | In the passage between the shops from the hall to Pancras Road. It stands before the back of a shop. |
| E530169.80 N183114.00 | 127 | node/3951416908 | Outside, on the pavement in Pancras Road, before the glass wall. It lies outside the hall, but below its roof. |

The floor of the hall lies .2 m above the floor of the first two gates. To join the Tube model, take out `underground`, and let the floor of the hall, `concourse` in `kings-cross.py`, slope down to them.

The gate at E530155.50 N183249.40 lies in a building of its own and is left out.

## What is simplified or left out

- Platform 0 stands on the platform and the track that the map draws there.
- The rooms of the old offices, of the pub and of the shops. Their doors are closed.
- All lifts are closed glass shafts.

## What is guessed

The places of benches, tables, signs, machines and the desk for information, the masts and benches on the square, the goods in the shops, the two sections of the long departure board, and the arches between platforms 0 and 1.
