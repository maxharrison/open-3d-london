# Waterloo station

`waterloo.py` makes the front, the roofs, the platforms and the floor of the halls. `waterloo-inside.py` makes what stands on that floor, the hall below it and the ways to the street. `waterloo-front.py` makes the glass roof and the bridges in Waterloo Road. All three use E531025 N179851 and heights above the sea. The last two read the plan from the first, so run all three after a change to it.

## Levels

| Floor | Height | From |
| --- | ---: | --- |
| Platforms and halls | 11.7 m | Survey |
| Balcony and footbridge | 17.4 m | Photos, and 19.9 m for the top of the bridge in the survey |
| Lower hall | 6.0 m | Estimate. The highest ground of the map below it is 5.9 m. The street door is 0.9 m lower. |
| Underground gates | 4.0 m | The model of the Underground |

## Ways in from the street

| Way | East | North | Height |
| --- | ---: | ---: | ---: |
| Victory Arch, up the steps | 531005.3 | 180008 | 7.3 m |
| Door on the side road, five steps up | 531124.0 | 179977.3 | 10.5 m |
| Waterloo Road, through a brick arch and up the moving stairs | 531194 | 179932.7 | 3.3 m |
| York Road side, into the lower hall | 530962 | 179956 | 5.1 m |

The footbridge starts on the balcony at E531128.8 N179949.6. It ends with a closed door at E531179.4 N179991.2, because Waterloo East has no model.

## Gates to the Underground

Each is a closed dark grille with steel bars, 4.6 m wide and 2.53 m high above 4.0 m. The way in is the direction of a person who walks through it, in degrees from north. The floor in front lies at 4.1 to 4.4 m.

| Gate | East | North | Way in | Reached by |
| --- | ---: | ---: | ---: | --- |
| Main | 531015.80 | 179937.07 | 333 | Moving stairs from E531032.1 N179954.8 in the hall, or steps from the lower hall |
| Lower concourse east | 530987.28 | 179904.78 | 333 | The passage from the lower hall |
| Lower concourse west | 530981.03 | 179901.63 | 333 | The same passage |
| Waterloo & City | 531006.73 | 179923.00 | 121 | The same passage |
| Passage below the hall | 531124.1 | 179911.0 | 313 | Stairs in the steel box at E531130.2 N179905.4. The floor is at 8.1 m, the gate 3.6 m wide and 2.6 m high. It leads to the Jubilee line and to Waterloo Road. The model of the Underground has no gate here. |

The first four stand in `TUBE_DOORS` in `waterloo-inside.py`. To open one, leave out the sheet called `DARK` and its bars in `underground()`, in both files.

The entrance of the Underground in Waterloo Road needs a clear space 20 m wide, 16 m deep and 5.1 m high at E531156 N179962. No triangle of the three models is in it. People reach it through the second and the third brick arch, at E531171.8 N179961.5 and E531177.4 N179954.3.

## The closed base

Nobody can get onto the ground below the floors. `base()` in `waterloo-front.py` closes the simple file of the station, which has no room for it: walls stand along every track from the bed to .35 m above the platform, a floor lies just below the tracks, and another one lies round each of the four platforms in the south. A fill from the street and from the platforms, with the rules of the viewer, reached no place below the floors. `CUTS` in `waterloo.py` holds the places where the simple file bends the western platforms. Their floors, walls and panels have to share them, or slits open.

## Differences from the real station

- The tracks end 15 to 20 m before the ticket gates. In OSM they end 4 m before them. The gates have their real place, and the tracks fit the map.
- The deck of the side road reaches 9 m into the front of the map. So the moving stairs to Waterloo Road begin 5 m further inside the hall than in OSM.
- The stairs from the platforms to the subway below them are left out.
- Shelves, boards and signs show no names and no text. The shops have no inside.
