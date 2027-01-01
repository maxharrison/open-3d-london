# All the trains of London

The list of trains, the tracks they use, and the plan to get them running. The stations come later. [TRACKS.md](TRACKS.md) has the tracks themselves, and [PIECES.md](PIECES.md#linesjs) the file that the page reads today.

## The trains

These run on the map. Measures are in metres: cars, length of the train, width, height. The number after a stock links to its source below. Trains an hour are for one direction, outside the peak, over all routes together.

| Service | Stock | Cars | Length | Width | Height | Power | Trains an hour |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- |
| Bakerloo | 1972 [1] | 7 | 113.6 | 2.64 | 2.88 | 4 rails | 16 |
| Central | 1992 [2] | 8 | about 130 | 2.62 | 2.87 | 4 rails | 24 |
| Waterloo & City | 1992 [2] | 4 | about 65 | 2.62 | 2.87 | 4 rails | 12 |
| Jubilee | 1996 [3] | 7 | 126.5 | 2.63 | 2.88 | 4 rails | 24 |
| Northern | 1995 [4] | 6 | 108.5 | 2.63 | 2.88 | 4 rails | 20 to 22 on each branch |
| Piccadilly | 1973 [5], later 2024 [6] | 6, 9 | 106.8, 113.6 | 2.63, 2.67 | 2.89, 2.84 | 4 rails | 21 |
| Victoria | 2009 [7] | 8 | 133.3 | 2.68 | 2.88 | 4 rails | ? |
| Circle, District, Hammersmith & City | S7 [8] | 7 | 117.4 | 2.92 | ? | 4 rails | 6, 24, 6 |
| Metropolitan | S8 [8] | 8 | 133.7 | 2.92 | ? | 4 rails | 16 |
| DLR | B07 [9], B23 [10], older B92 | 3 units of 2, or 5 | 84 to 86.7 | 2.65 | 3.51 | third rail, from below | 6 to 24 |
| Elizabeth line | 345 [11] | 9 | 204.7 | 2.77 | 3.76 | wire | ? |
| Mildmay, Windrush, Lioness | 378 [12], 710 [13] | 5 | 101.4, 102.9 | 2.80, 2.77 | 3.77, 3.76 | wire or third rail | 8, 16, 4? |
| Weaver, Suffragette | 710 [13] | 4 or 8, 4 | 82.9 each | 2.77 | 3.76 | wire | 8?, 4 |
| Thameslink | 700 [14] | 8 or 12 | 162, 242.6 | 2.80 | ? | wire or third rail | 14 or more |
| Great Northern | 717 [15], 387 [16] | 6, 4 to 12 | 121.7, 81.6 a unit | 2.80 | 3.77 | wire, third rail to Moorgate | ? |
| Southern, Gatwick Express | 377 [17], 387 [16], 171 [18] | 3 to 12 | 20.4 a car | 2.80 | 3.78 | third rail, diesel for 171 | many, 4 |
| Southeastern | 375 [19], 376 [20], 465 [21], 707 [22] | 4 to 12 | 20 to 21 a car | 2.80 | 3.78 | third rail | many |
| Southeastern High Speed | 395 [23] | 6 or 12 | 122 | 2.81 | 3.82 | wire | 4 |
| South Western | 450 [24], 444 [25], 458 [26], 701 [27], 159 [28] | 5 to 12 | 81.6, 119 a unit | 2.80, 2.70 | 3.77 | third rail, diesel for 159 | 26 in 2021 |
| Great Western | 800 and 802 [29], 387 [16], 165 [30] | 5 to 10 | 129.7, 233.7 | 2.70 | ? | wire, diesel | ? |
| Heathrow Express | 387 [16] | 8 | 163 | 2.80 | 3.77 | wire | 4 |
| Chiltern | 168 [31], 165 [30] | 2 to 8 | 23.6 a car | 2.69, 2.81 | 3.77 | diesel | ? |
| Avanti West Coast | 390 [32], 805 [33] | 9 or 11, 5 | 217.5, 265.3 | 2.73 | 3.56 | wire | ? |
| London Northwestern | 350 [34], 730 [35] | 4 to 12 | 81.4 a unit | 2.80 | ? | wire | ? |
| Caledonian Sleeper | 92 [36] and Mark 5 [37] | 16 | 22.2 a coach | 2.75 | ? | wire | a few each night |
| East Midlands | 222 [38], 360 [39], 810 [40] | 4 to 12 | 22.8 to 24 a car | 2.73, 2.80 | 3.95 for 360 | diesel, wire | ? |
| LNER, Lumo, Hull Trains | 800 and 801 [29], 803, 222 | 5 to 10 | 129.7, 233.7 | 2.70 | ? | wire, diesel | 4 to 5, and a few a day |
| Grand Central | 180 [41] | 5 or 10 | 116.5 | 2.73 | ? | diesel | 10 a day |
| Greater Anglia | 720 [42], 745 [43], 755 | 5 or 10, 12 | 122, 236.6 | 2.77, 2.72 | 3.92 for 745 | wire | 13 or more |
| c2c | 357 [44], 720 [42] | 4 to 12 | 81 a unit | 2.80 | 3.78 | wire | 8 |
| Eurostar | 374 [45], 373 | 16, 18 | 400, 394 | 2.81 for 373 | ? | wire | ? |

- The trams and the Liberty line lie outside the map.
- OSM has no route for Hull Trains. They use the track of LNER.
- Doors: one or two double doors a side on each car of most trains, and three on the Elizabeth line and the S stock. Long-distance trains have single doors at the ends of a car. Look at photos before you model one.
- The sources are the boxes on the English Wikipedia, read on 2027-01-01. They are not the fact sheets of the makers. The Northern line alone has its [fact sheet of TfL](../viewer/README.md#measures-of-the-train).

Not confirmed: every `?`, all colours, the lengths of the 1992 stock (8 cars of 16.25 m), B92 and 720 with its car length, and which stock each operator uses on which day. Some frequencies of the Tube date from 2012 to 2021, as their pages say.

Sources: `https://en.wikipedia.org/wiki/` and then
1 London_Underground_1972_Stock, 2 …1992_Stock, 3 …1996_Stock, 4 …1995_Stock, 5 …1973_Stock, 6 …2024_Stock, 7 …2009_Stock, 8 …S7_and_S8_Stock, 9 Docklands_Light_Railway_B07_Stock, 10 …B23_Stock, and British_Rail_Class_ with 11 345, 12 378, 13 710, 14 700, 15 717, 16 387, 17 377, 18 171, 19 375, 20 376, 21 465, 22 707, 23 395, 24 450, 25 444, 26 458, 27 701, 28 159, 29 800, 801 and 802, 30 165, 31 168, 32 390, 33 805, 34 350, 35 730, 36 92, 38 222, 39 360, 40 810, 41 180, 42 720, 43 745, 44 357, 45 373 and 374. 37 is British_Rail_Mark_5_(CAF). Trains an hour are on the page of each line or operator.

## The tracks

`uv run --locked generator/src/services.py` prints the tables and lists the stations of each service. It draws `data/services.svg`, with a colour for each service. It takes 20 seconds.

| Service | Routes | Stations | Track, km | Tunnel | Cutting | Ground | Bank | Bridge | Breaks | Not drawn, km | Bad heights |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Bakerloo | 4 | 22 | 40 | 57% | 15% | 23% | 4% | 0% | 0 | 0.0 | 0 |
| Central | 15 | 28 | 77 | 63% | 18% | 14% | 5% | 1% | 3 | 0.1 | 0 |
| Circle | 2 | 35 | 54 | 70% | 7% | 11% | 1% | 10% | 0 | 1.7 | 0 |
| District | 10 | 51 | 102 | 36% | 18% | 26% | 9% | 10% | 0 | 1.2 | 0 |
| Hammersmith & City | 2 | 29 | 51 | 42% | 13% | 26% | 4% | 15% | 0 | 0.6 | 0 |
| Jubilee | 9 | 23 | 66 | 59% | 8% | 28% | 4% | 2% | 0 | 0.0 | 0 |
| Metropolitan | 8 | 12 | 44 | 39% | 11% | 42% | 5% | 3% | 0 | 0.8 | 0 |
| Northern | 20 | 38 | 84 | 93% | 1% | 1% | 1% | 3% | 0 | 0.0 | 0 |
| Piccadilly | 10 | 26 | 58 | 54% | 16% | 10% | 10% | 9% | 0 | 0.0 | 2 |
| Victoria | 4 | 12 | 34 | 100% | 0% | 0% | 0% | 0% | 0 | 0.0 | 0 |
| Waterloo & City | 2 | 2 | 4 | 100% | 0% | 0% | 0% | 0% | 0 | 0.0 | 0 |
| DLR | 12 | 45 | 74 | 17% | 10% | 26% | 5% | 42% | 0 | 0.2 | 1 |
| Elizabeth line | 24 | 18 | 97 | 48% | 19% | 23% | 6% | 5% | 0 | 0.0 | 0 |
| Lioness | 2 | 10 | 30 | 15% | 29% | 49% | 6% | 1% | 0 | 0.0 | 0 |
| Mildmay | 4 | 28 | 76 | 6% | 25% | 33% | 24% | 13% | 0 | 0.0 | 1 |
| Windrush | 24 | 25 | 63 | 14% | 28% | 23% | 14% | 22% | 0 | 0.3 | 1 |
| Weaver | 6 | 9 | 30 | 10% | 22% | 7% | 19% | 42% | 0 | 0.0 | 0 |
| Suffragette | 2 | 9 | 29 | 2% | 27% | 17% | 16% | 38% | 2 | 0.0 | 0 |
| Thameslink | 26 | 30 | 161 | 13% | 22% | 30% | 9% | 26% | 2 | 0.2 | 0 |
| Great Northern | 14 | 8 | 32 | 35% | 18% | 32% | 12% | 2% | 0 | 0.0 | 0 |
| Gatwick Express | 6 | 1 | 20 | 4% | 25% | 27% | 27% | 18% | 0 | 0.0 | 0 |
| Southern | 53 | 26 | 153 | 5% | 26% | 33% | 21% | 16% | 3 | 0.1 | 0 |
| Southeastern High Speed | 8 | 2 | 31 | 87% | 6% | 2% | 4% | 1% | 0 | 0.0 | 0 |
| Southeastern | 40 | 29 | 207 | 20% | 17% | 22% | 18% | 22% | 0 | 0.1 | 0 |
| South Western | 53 | 14 | 105 | 1% | 16% | 36% | 30% | 17% | 5 | 0.0 | 0 |
| Great Western | 25 | 1 | 36 | 5% | 31% | 63% | 0% | 0% | 2 | 0.0 | 0 |
| Heathrow Express | 2 | 1 | 19 | 4% | 27% | 69% | 0% | 0% | 0 | 0.0 | 0 |
| Chiltern | 19 | 2 | 34 | 14% | 17% | 55% | 9% | 5% | 0 | 0.1 | 0 |
| Avanti West Coast | 20 | 1 | 31 | 11% | 20% | 56% | 12% | 1% | 0 | 0.0 | 0 |
| London Northwestern | 10 | 1 | 58 | 12% | 20% | 57% | 10% | 1% | 0 | 0.0 | 0 |
| Caledonian Sleeper | 10 | 1 | 31 | 12% | 20% | 55% | 12% | 1% | 0 | 0.0 | 0 |
| East Midlands | 6 | 1 | 22 | 19% | 24% | 50% | 5% | 3% | 0 | 0.1 | 0 |
| LNER | 20 | 1 | 12 | 19% | 25% | 40% | 13% | 3% | 0 | 0.0 | 0 |
| Lumo | 10 | 2 | 39 | 13% | 21% | 51% | 13% | 1% | 0 | 0.0 | 0 |
| Grand Central | 2 | 1 | 12 | 19% | 25% | 40% | 13% | 3% | 0 | 0.0 | 0 |
| Greater Anglia | 28 | 4 | 53 | 7% | 25% | 39% | 12% | 17% | 7 | 0.0 | 1 |
| c2c | 20 | 4 | 28 | 1% | 15% | 34% | 4% | 46% | 0 | 0.0 | 0 |
| Eurostar | 12 | 1 | 32 | 85% | 6% | 3% | 5% | 1% | 0 | 0.0 | 0 |

- "Not drawn" is open track without rails in the tiles. Bank and cutting mean 2 m or more above or below the ground 25 m to both sides.
- The routes are nearly whole. The real breaks are in the Suffragette, Great Western, Southern and Thameslink routes, over 1 to 4 km, where a route in OSM misses ways. Both directions or another route have them, so trains can use those.
- A tunnel in OSM has no height. Only the 24 Tube stations with a model know theirs.
- 10 places have bad heights, and 6 of them lie on a service. The worst is a climb of 7.1 m at E533301 N181794, outside Liverpool Street. At E529659 N184128 the Mildmay line has steps of 1.5 to 2.2 m.

## The four deep lines

Central, Victoria and Piccadilly were in pieces because `lines.py` joined two stations only up to 2.2 km apart. The gaps are 2.5 to 7.1 km long. The limit is 8 km now, and a track may not pass a station with a model of its own line, or the Northern line would take short cuts. Jubilee was whole already.

| Line | Runs now | Passes without a stop |
| --- | --- | --- |
| Central | Bank to Tottenham Court Road | St. Paul's, Chancery Lane, Holborn |
| Victoria | Stockwell to King's Cross | Vauxhall, Pimlico, Victoria, Green Park, Oxford Circus |
| Piccadilly | Leicester Square to King's Cross | Covent Garden, Holborn, Russell Square |
| Jubilee | Waterloo to London Bridge | Southwark |

Between two stations the height runs evenly from one to the other, not as in reality. Pimlico lies about 16 m below the sea [in the press](https://citymonitor.ai/transport/which-london-s-deepest-tube-station-2938), and here the rails are at -8 m. TfL has published the depth of all its platforms (FOI-0493-2223). Put those into the track before a station between two others gets its model.

All deep lines still show the train of the Northern line with its six cars.

## The trial above ground

The DLR from Tower Gateway to Beckton, with 16 stops. `surface.py` writes `out/tiles/surface.js`, a file of its own in the format of `lines.js` with the seconds between two trains at the end. `viewer/src/surface.js` runs the trains at all times, by the clock alone. Nobody can board them, the doors stay shut, they make no sound, and nobody bumps into them.

```sh
uv run --locked generator/src/surface.py "DLR: Beckton" "DLR: Tower Gateway"
```

A frame takes this many milliseconds, as the median of four rounds on an M5, against the live page on the same tiles. The Mac was busy, and the rounds of one page differ by 1 to 4 ms, so there is no clear cost. At the median it is 1 ms or less.

| View | Medium, live | Medium, trial | Low, live | Low, trial |
| --- | ---: | ---: | ---: | ---: |
| Walk on Cable Street, a train above | 9.8 | 10.8 | 7.5 | 7.9 |
| Fly along the line | 12.0 | 12.7 | 8.2 | 8.7 |
| Whole map | 8.0 | 7.5 | 6.5 | 6.8 |

Here a train leaves every 5 minutes, and in reality every 10.

The page draws nothing while all rests. A train in view ends that rest, so a laptop or a phone uses more power there. Within 400 m the page draws every frame, and from 2 km away ten a second.

Six short tunnels below roads on this line have no walls. The train goes into the ground there.

## The plan

1. The DLR, whole: the two branches with tunnels need a tunnel of their own, wider than that of the Tube.
2. The Overground, the Elizabeth line outside its tunnel, and c2c. They are on viaducts that many people see, and need three trains: 378, 710 and 345.
3. Thameslink and the lines south of the river: 700, 377, 465 and 450. These four trains cover most of the track in the map.
4. The Tube in the open, with the S stock, and the real trains for the four deep lines.
5. The fast trains: 390, 800, 395 and 374. Then the rest, each as a nearby train in other colours.
6. At the last station a train goes on below ground to where the line leaves the map or comes into the open. Today it ends 170 m behind the station. This needs the depths of TfL.

About 14 shapes do for 40 stocks, if the same shape gets other colours.

What it needs:

- One file for all trains in the open, with the stock, the seconds between trains, and each stretch of track only once. Two directions of 12 km take 13 kB packed. All 1,150 km take roughly 0.6 MB, or 2 MB if each route repeats its track.
- Cells of this file, like the tracks, if it is more than about 1 MB.
- A timetable that lets trains share a track without running into each other. Each route starts by its own clock now, so two routes can lie in one another.
- A train that turns round at the end of its line. Today it disappears at the platform.

I expect 300 to 400 trains on the whole map at once, and at most 20 in one view. This is a rough sum from the length of the track.

Mend first, in this order: the climb outside Liverpool Street, the steps on the Mildmay line, the 9% and 7% ramps of the DLR at E538698 N180820 and E538274 N180629, and Poplar station, which is a block of bricks across the tracks.

## For the maintainer

- Does the trial look right, and do we go on with the DLR?
- Is a new file for trains in the open fine, and may it say which train runs on it?
- May trains keep the page drawing? On Low it could draw them less often.
- Do people have to be able to board trains in the open, or is it enough to see them?
