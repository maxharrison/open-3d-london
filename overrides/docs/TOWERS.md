# Tall buildings and stations

Two lists of 2026-12-27, and the batches to model them in. Everything is from the OSM extract, the LiDAR survey and the finished map. No ranking from another site is used.

## The batches

Best effect first. Photos come from Wikimedia Commons, and the maintainer has allowed them for these two lists. Each place needs one or two photos from every side that is free, one from afar or from above, and one close to the ground floor.

| Batch | What | Models | Photos to look for first |
| --- | --- | --- | --- |
| 1 | The City cluster and four train sheds: 22 Bishopsgate, the Leadenhall Building, 20 Fenchurch Street, the Scalpel, Heron Tower, Tower 42, King's Cross, St Pancras, Paddington, Liverpool Street | 10 | The roofs of the sheds from above and from inside, the crown of 22 Bishopsgate |
| 2 | Canary Wharf and single towers: 8 and 25 Canada Square, One Park Drive, Landmark Pinnacle, 1 Churchill Place, BT Tower, St George Wharf Tower, One Blackfriars | 8 | The tops, and One Park Drive from two sides |
| 3 | Waterloo, Victoria, Euston, Charing Cross, London Bridge, Cannon Street, Marylebone, Fenchurch Street, Blackfriars, Stratford | 10 | Fronts, and the roofs from above |
| 4 | The rest of the City cluster | 9 | The towers that are newer than the survey |
| 5 | Towers that people know by their shape: Strata, the three Barbican towers, Centre Point, Euston Tower, Millbank Tower, Shell Centre, Baltimore Tower, South Bank Tower | 10 | One side is enough for most |
| 6 | Vauxhall, Nine Elms and Elephant and Castle | 10 | |
| 7 | The flats south of Canary Wharf | 10 | |
| 8 | The offices of Canary Wharf and Wood Wharf | 10 | |
| 9 | The edge of the City, the Barbican and Guy's Hospital | 10 | |
| 10 | West London and Stratford | 10 | |
| 11 | East and south-east London | 14 | |
| 12 | Smaller stations: Clapham Junction, Stratford International, Farringdon, Ealing Broadway, Finsbury Park, Vauxhall, Whitechapel, Willesden Junction, Lewisham | 9 | |

Batches 6 to 11 are mostly flats and offices that already have the right size. There a good set of facade styles for towers can do more than one model for each. Decide that after batch 5.

## Tall buildings

The 100 tallest in the map. "Height" is in metres above the ground, the higher of OSM and the survey. The survey takes the point that 99% of the roof is below, so masts are often missing. Where a building has neither, it is the number of floors times 3.1 m, which is a guess.

Left out: the London Eye, the Crystal Palace transmitter, the arch of Wembley Stadium, the Orbit, church towers, chimneys and the towers of Parliament, because they are not buildings with floors and stand in the [list of landmarks](LANDMARKS.md). St Helen's at 1 Undershaft (way/166431068, 119 m) is marked as demolished. Shell Centre (way/46250966, 107 m) and 99 Bishopsgate (way/309206766, 108 m) just miss the list, but are in the batches.

What is wrong today, in general:

- From afar the outline of nearly all is right, because OSM or the survey gives the height. The City and Canary Wharf still look alike, because every office tower is the same flat blue and every tower of flats is the same grey.
- From close by, the glass has no lines, the ground floor has no entrance, and there are no crowns, frames, fins or balconies.
- About half have no parts in OSM and are one plain box.

| # | Building | OSM | Height | From | Piece | Today | What is wrong | Batch |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | The Shard | way/31110737 | 310 | OSM | 2-1 | full model | Good |  |
| 2 | 22 Bishopsgate | way/717332347 | 280 | OSM and survey | 2-1 | generated | Outline right. The 23 slim facets and the crown are missing, the glass has no lines | 1 |
| 3 | One Canada Square | way/5986754 | 235 | OSM and survey | 3-1 | full model | Good |  |
| 4 | Landmark Pinnacle | way/365809822 | 235 | survey | 3-1 | generated | Plain grey box. The bands of balconies are missing | 2 |
| 5 | Heron Tower (110 Bishopsgate) | way/96937598 | 230 | OSM and survey | 2-1 | generated | Steps right. The braced frame and the mast are missing | 1 |
| 6 | The Leadenhall Building | way/309413981 | 224 | OSM and survey | 2-1 | generated | Wedge is there. The outside steel frame, the yellow core and the open base are missing | 1 |
| 7 | Newfoundland | way/532616070 | 220 | survey | 3-1 | full model | Good |  |
| 8 | Hampton Tower | way/362219033 | 215 | survey | 3-1 | generated | Plain grey box | 7 |
| 9 | HSBC, 8 Canada Square | way/5986805 | 209 | OSM and survey | 3-1 | generated | Plain box, right size | 2 |
| 10 | One Park Drive | way/534219763 | 207 | OSM and survey | 3-1 | generated | Stone cylinder. The real one has three kinds of curved bays. Wrong from everywhere | 2 |
| 11 | 8 Bishopsgate | way/1136851840 | 205 | OSM | 2-1 | generated | Stepped blocks, right outline. Newer than the survey | 4 |
| 12 | Citi, 25 Canada Square | way/190714752 | 200 | OSM and survey | 3-1 | generated | Plain box, right size | 2 |
| 13 | The Scalpel | way/498820075 | 190 | OSM and survey | 2-1 | generated | Fold and slope roughly right. No steel lines on the edges | 1 |
| 14 | Tower 42 | way/166431059 | 189 | OSM and survey | 2-1 | generated | Three leaves in plan are there. It is blue glass, and the real one has steel ribs and dark bands | 1 |
| 15 | BT Tower | way/5022282 | 188 | OSM and survey | 2-1 | generated | One blue cylinder. The open decks, the narrow neck and the dishes are missing. Wrong from everywhere | 2 |
| 16 | Bagshaw Building (Wardian East) | way/499615259 | 184 | survey | 3-1 | generated | Plain box of the right height | 7 |
| 17 | St George Wharf Tower | way/184057015 | 181 | OSM and survey | 2-2 | generated | Cylinder with a flat top. The fins and the wind turbine on top are missing | 2 |
| 18 | 30 St Mary Axe | way/4959489 | 180 | OSM | 2-1 | full model | Good |  |
| 19 | Amory Tower | way/373827544 | 180 | survey | 3-1 | generated | Plain box of the right height | 7 |
| 20 | 100 Bishopsgate | way/665615923 | 176 | OSM and survey | 2-1 | generated | Stepped blocks, right outline | 4 |
| 21 | DAMAC Tower | way/1184563649 | 174 | survey | 2-2 | generated | Stepped top is there. The jewelled facets are missing | 6 |
| 22 | Harcourt Tower | way/381545886 | 174 | floors x 3.1 | 3-1 | generated | Plain box of the right height | 7 |
| 23 | Hobart Building (Wardian West) | way/499615258 | 168 | survey | 3-1 | generated | Plain box of the right height | 7 |
| 24 | Broadgate Tower | way/455277718 | 165 | OSM and survey | 2-1 | add-on | Has a model of its steel frame. The slopes and the glass behind are plain | 4 |
| 25 | Principal Tower | way/679575406 | 165 | OSM and survey | 2-1 | generated | Round corners missing, no lines | 4 |
| 26 | 40 Charter Street | way/791658610 | 164 | floors x 3.1 | 3-1 | generated | Plain box of the right height | 8 |
| 27 | One Blackfriars Tower | way/389881291 | 164 | OSM and survey | 2-1 | generated | 28 stepped parts. The smooth belly is missing | 2 |
| 28 | Opus | way/964724670 | 163 | OSM | 2-1 | generated | Still marked as construction in OSM. Newer than the survey | 9 |
| 29 | 20 Fenchurch Street | way/201247295 | 160 | OSM and survey | 2-1 | generated | Shape good, from 214 parts. The fins on the sides and the glass of the sky garden are missing | 1 |
| 30 | One Leadenhall | way/143113934 | 159 | OSM | 2-1 | generated | 31 parts, outline good. Newer than the survey | 4 |
| 31 | Barclays, 1 Churchill Place | way/5986929 | 157 | OSM and survey | 3-1 | generated | Plain box, right size | 2 |
| 32 | Park Hyatt, One Nine Elms | way/1052491830 | 157 | survey | 2-2 | generated | Blocks of the right height from parts, plain fronts | 6 |
| 33 | 5 Churchill Place | way/31106556 | 157 | OSM and survey | 3-1 | generated | Plain box of the right height | 8 |
| 34 | 40 Bank Street | way/140129371 | 156 | OSM and survey | 3-1 | generated | Plain box of the right height | 8 |
| 35 | Unnamed, E533341 N181064 (Leadenhall Street) | way/1247252815 | 156 | OSM | 2-1 | generated | 26 parts, outline probably good. OSM has no name | 4 |
| 36 | 2 Finsbury Avenue | way/1577708847 | 156 | OSM | 2-1 | generated | Blocks of the right height from parts, plain fronts | 4 |
| 37 | South Bank Tower | way/28815418 | 155 | OSM and survey | 2-1 | generated | Blue box with stepped top | 5 |
| 38 | 50-60 Charter Street | way/792032030 | 155 | floors x 3.1 | 3-1 | generated | Blocks of the right height from parts, plain fronts | 8 |
| 39 | JP Morgan, 25 Bank Street | way/140144145 | 154 | OSM and survey | 3-1 | generated | Plain box of the right height | 8 |
| 40 | Carrara Tower | way/534611893 | 152 | OSM and survey | 2-1 | generated | Plain box of the right height | 9 |
| 41 | 10 Upper Bank Street | way/183241875 | 152 | OSM and survey | 3-1 | generated | Blocks of the right height from parts, plain fronts | 8 |
| 42 | Baltimore Tower | way/272698776 | 150 | OSM and survey | 3-1 | generated | Round tower without the twisting balconies | 5 |
| 43 | 10 Park Drive | way/534219765 | 149 | survey | 3-1 | generated | Blocks of the right height from parts, plain fronts | 8 |
| 44 | Guy's Hospital, Tower Wing | way/952004363 | 149 | OSM and survey | 2-1 | generated | Plain box. The overhanging lecture room on top is missing | 9 |
| 45 | Strata | way/37726480 | 148 | OSM and survey | 2-2 | generated | Plain box. The three wind turbines in the sloping top are missing. Wrong from everywhere | 5 |
| 46 | UNCLE Elephant & Castle | way/527051892 | 148 | survey | 2-2 | generated | Blocks of the right height from parts, plain fronts | 6 |
| 47 | Pan Peninsula | way/189241330 | 147 | OSM and survey | 3-1 | generated | Two boxes. The survey reads 121 m for the higher one, OSM says 147 m | 7 |
| 48 | 1-5 Bank Street | way/532616071 | 144 | survey | 3-1 | generated | Plain box of the right height | 8 |
| 49 | Vega | relation/16275714 | 143 | survey | 2-2 | generated | Blocks of the right height from parts, plain fronts | 6 |
| 50 | The Stratford | way/548832209 | 143 | OSM and survey | 3-0 | generated | The two notches with the gardens are there as steps | 10 |
| 51 | One Thames Quay | way/190297834 | 143 | floors x 3.1 | 3-1 | generated | Plain box of the right height | 7 |
| 52 | Landmark East Tower | way/140235072 | 141 | OSM and survey | 3-1 | generated | Plain box of the right height | 7 |
| 53 | Maine Tower | way/489800176 | 141 | survey | 3-1 | generated | Plain box of the right height | 7 |
| 54 | 2 Trafalgar Way | way/1592277627 | 140 | floors x 3.1 | 3-1 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 55 | CityPoint | way/499964223 | 139 | OSM and survey | 2-1 | generated | The curved glass blade on top is a block | 4 |
| 56 | Willis Towers Watson | way/150335048 | 138 | OSM and survey | 2-1 | generated | Blocks of the right height from parts, plain fronts | 4 |
| 57 | 150 Bishopsgate | way/556687378 | 137 | OSM and survey | 2-1 | generated | Blocks of the right height from parts, plain fronts | 4 |
| 58 | Charrington Tower | way/448738030 | 137 | survey | 3-1 | generated | Plain box of the right height | 11 |
| 59 | Atlas Building | way/705417791 | 136 | OSM and survey | 2-1 | generated | Plain box of the right height | 9 |
| 60 | Halo | way/179864973 | 133 | OSM and survey | 3-1 | generated | Plain box of the right height | 10 |
| 61 | Icon Tower | way/1021878979 | 133 | survey | 0-1 | generated | Blocks of the right height from parts, plain fronts | 10 |
| 62 | Paddington Square | way/1317516706 | 131 | survey | 1-1 | generated | Plain box of the right height | 10 |
| 63 | 25-30 Churchill Place | way/183241873 | 130 | OSM and survey | 3-1 | generated | Plain box of the right height | 8 |
| 64 | Shakespeare Tower | way/34038683 | 129 | OSM and survey | 2-1 | generated | Box with small windows. The curved concrete balconies are missing | 5 |
| 65 | Keybridge Tower | way/1175607965 | 129 | survey | 2-2 | generated | Plain box of the right height | 6 |
| 66 | Two Fifty One | way/511760789 | 129 | OSM and survey | 2-2 | generated | Blocks of the right height from parts, plain fronts | 6 |
| 67 | Vertus - 10 George Street | way/534219762 | 128 | survey | 3-1 | generated | Plain box of the right height | 8 |
| 68 | Valencia Tower | way/1187839962 | 128 | OSM | 2-1 | generated | Blocks of the right height from parts, plain fronts | 9 |
| 69 | The Stage | way/1388504212 | 126 | OSM and survey | 2-1 | generated | Blocks of the right height from parts, plain fronts | 9 |
| 70 | Euston Tower | way/746156596 | 125 | OSM and survey | 2-1 | generated | Blue box. Four wings in plan are there. It is being rebuilt, so check its look first | 5 |
| 71 | Cromwell Tower | way/34038684 | 125 | OSM and survey | 2-1 | generated | Box with small windows. The curved concrete balconies are missing | 5 |
| 72 | One Crown Place | way/1580114520 | 125 | OSM and survey | 2-1 | generated | Blocks of the right height from parts, plain fronts | 9 |
| 73 | Exchange Point | way/690915336 | 125 | survey | 3-2 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 74 | Novotel London Canary Wharf | way/365809829 | 125 | survey | 3-1 | generated | Plain box of the right height | 11 |
| 75 | Gladwin Tower | way/492847912 | 125 | survey | 2-2 | generated | Plain box of the right height | 6 |
| 76 | Lauderdale Tower | way/34038685 | 124 | OSM and survey | 2-1 | generated | Box with small windows. The curved concrete balconies are missing | 5 |
| 77 | Hightail Point | way/934758665 | 124 | survey | 3-0 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 78 | One The Elephant | way/531655892 | 124 | OSM and survey | 2-2 | generated | Plain box of the right height | 6 |
| 79 | Legacy Point | way/1021878981 | 124 | survey | 0-1 | generated | Blocks of the right height from parts, plain fronts | 10 |
| 80 | One Casson Square | way/535308531 | 123 | OSM and survey | 2-1 | generated | Plain box of the right height | 6 |
| 81 | Sirocco Tower | way/489800175 | 122 | survey | 3-1 | generated | Plain box of the right height | 7 |
| 82 | Chelsea Waterfront - Tower West | way/532315465 | 122 | survey | 1-2 | generated | Plain box of the right height | 10 |
| 83 | Sky Gardens | way/498824923 | 120 | survey | 2-2 | generated | Plain box of the right height | 6 |
| 84 | 88 Wood Lane | way/653108299 | 120 | survey | 1-1 | generated | Plain box of the right height | 10 |
| 85 | Millbank Tower | way/24553530 | 119 | OSM and survey | 2-2 | generated | Blue box. The curved sides are missing | 5 |
| 86 | Empress State Building | way/350999343 | 117 | OSM and survey | 1-2 | generated | Curved plan is there, fronts too plain | 10 |
| 87 | Centre Point Tower | way/41117907 | 117 | OSM and survey | 2-1 | generated | Blue box. The zigzag concrete front is missing | 5 |
| 88 | Stratosphere Tower | way/444749544 | 116 | survey | 3-0 | generated | Plain box of the right height | 10 |
| 89 | Chronicle Tower | way/480848873 | 116 | survey | 2-1 | generated | Plain box of the right height | 9 |
| 90 | The Heron | way/160277268 | 115 | OSM and survey | 2-1 | generated | Plain box of the right height | 9 |
| 91 | Insignia Point | way/743690450 | 113 | survey | 3-0 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 92 | Redwood Tower | way/1266074127 | 112 | floors x 3.1 | 4-1 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 93 | 2 Farthingale Walk, Stratford | way/1302094390 | 112 | floors x 3.1 | 3-0 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 94 | Skylark Point | way/934758664 | 112 | survey | 3-0 | generated | Blocks of the right height from parts, plain fronts | 11 |
| 95 | 1 West India Quay | way/309188472 | 111 | OSM and survey | 3-1 | generated | Plain box of the right height | 11 |
| 96 | Sky View Tower | way/389377043 | 111 | survey | 3-1 | generated | Plain box of the right height | 11 |
| 97 | Dollar Bay | way/366741338 | 110 | survey | 3-1 | generated | Box. The folded glass front is missing | 11 |
| 98 | Cassini | way/997427875 | 108 | floors x 3.1 | 1-1 | generated | Plain box of the right height | 10 |
| 99 | Bale House | way/1247826614 | 108 | floors x 3.1 | 3-2 | generated | Plain box of the right height | 11 |
| 100 | The Founding | way/1330247335 | 108 | floors x 3.1 | 3-1 | generated | Plain box of the right height | 11 |

### Newer than the survey, or missing in it

The height comes from OSM or from the floors, so check it against photos before modelling.

| Building | OSM | OSM height | Floors | Year in OSM | Survey |
| --- | --- | --- | --- | --- | --- |
| 8 Bishopsgate | way/1136851840 | 205 | 51 | not given | missing |
| Harcourt Tower | way/381545886 | none | 56 | not given | missing |
| 40 Charter Street | way/791658610 | none | 53 | not given, construction | missing |
| Opus | way/964724670 | 163 | 51 | not given, construction | missing |
| One Leadenhall | way/143113934 | 159 | 38 | not given | missing |
| Unnamed, E533341 N181064 (Leadenhall Street) | way/1247252815 | 156 | 39 | not given | missing |
| 2 Finsbury Avenue | way/1577708847 | 156 | 38 | not given, construction | missing |
| 50-60 Charter Street | way/792032030 | none | 50 | not given | missing |
| One Thames Quay | way/190297834 | none | 46 | not given | missing |
| 2 Trafalgar Way | way/1592277627 | none | 45 | not given | missing |
| Valencia Tower | way/1187839962 | 128 | 36 | not given | missing |
| The Stage | way/1388504212 | 122 | 37 | not given, construction | 126 |
| Redwood Tower | way/1266074127 | none | 36 | not given | missing |
| 2 Farthingale Walk, Stratford | way/1302094390 | none | 36 | 2026 | missing |
| Cassini | way/997427875 | none | 35 | not given | missing |
| Bale House | way/1247826614 | none | 35 | not given | missing |
| The Founding | way/1330247335 | none | 35 | not given | missing |

Pan Peninsula (way/189241330) has two towers. The survey reads 121 m and OSM says 147 m. Heron Tower is 202 m without its mast.

## Stations

Today every large station is one block with rows of office windows and a flat roof. This is the worst fault that somebody sees who knows London. OSM has the outline of nearly all, but no shape of the roofs.

| Station | OSM | Today | What makes it recognisable | Batch |
| --- | --- | --- | --- | --- |
| King's Cross | way/260720558 | Flat block, the west hall is a flat part | Two brick arches with the clock tower between them, two long barrel roofs, the half-round hall with its white steel tree | 1 |
| St Pancras | way/4256246 and the hotel beside it | Red block with a flat roof, 30 m high | The brick hotel with spires and clock tower, the single wide arch of the shed, the flat glass deck to the north | 1 |
| Paddington | way/947381552 | Brown block | Four parallel arched roofs of glass and iron, crossed by two transepts, the hotel in front | 1 |
| Liverpool Street | way/4959629 | Flat block between offices | Glass and iron sheds with pointed gables, two brick towers at the entrances | 1 |
| Waterloo | way/4245075 | Dark block with windows | The curved stone front with the Victory Arch, rows of glass ridges, the long blue curve of the former international platforms | 3 |
| Victoria | relation/6036811, relation/6039362 | Red blocks round an empty yard | Two stone fronts side by side, the glass canopy, two arched roofs behind | 3 |
| Euston | way/4960746 | Dark block beside empty ground | Long low black front with a colonnade, flat deck. It is being rebuilt, so check what stands there now | 3 |
| Charing Cross | way/27038418 and Embankment Place | Block, with a round part of 50 m | The French-style hotel with the Eleanor Cross, the great arches of Embankment Place on the river | 3 |
| London Bridge | way/140152277 | The best one today: OSM gives it waves of roof | The waving silver canopies, the brick arches along Tooley Street | 3 |
| Cannon Street | way/140208745 | Offices, the two river towers are modelled | The two brick towers, the garden roof behind them | 3 |
| Marylebone | way/193375859, way/193375864 | Low block | Small red brick front, iron and glass canopy to the hotel | 3 |
| Fenchurch Street | way/22650557 | Block with offices above | Grey brick front with round windows and a curved gable | 3 |
| Blackfriars | way/147969007 | The bridge is modelled, the north hall is a block | Solar roof across the river, glass hall in Queen Victoria Street | 3 |
| Stratford | way/147221111 | Block | Curved glass hall with a sweeping roof | 3 |
| Clapham Junction | way/100708412, ten roofs | Small blocks | Brick entrance on the hill, sixteen platforms, a long covered bridge | 12 |
| Stratford International | way/108399432 | Low block | Long glass box over the cutting | 12 |
| Farringdon, Whitechapel, Ealing Broadway, Finsbury Park, Vauxhall, Willesden Junction, Lewisham | way/142321396, way/289193423, way/315184347, way/44288552, way/251633261, relation/5479804, way/469104417 | Small blocks and roofs | One front or roof each | 12 |

Not worth a model of their own: City Thameslink and Moorgate lie under offices. City Thameslink has no outline in OSM.

What Generator has to do, or the stations stand in nothing:

1. Tracks: ballast, sleepers and rails on open ground, on viaducts and in cuttings, from `railway=rail`. The map has only the ground there now.
2. Platforms, from `railway=platform`: about 0.9 m above the rails, with a pale edge.
3. A shed is open at the end where the trains come in, and people walk in at the other. The ground under it has to be the level of the platforms, and the station's building must not close the opening.
4. The roofs over platforms (`building=roof`) as thin roofs on posts, not as blocks.

The models of batch 1 come with their own floor, platforms and rails inside the shed, so that they do not have to wait. Their outer end stops at the outline in OSM.

## How the models go in

- A tower replaces its generated building and has a simple file for afar, because its outline changes. Its limit is that of a landmark.
- `scripts/patch.sh` puts models into the finished map without a build of the piece, as long as the ground does not change. That fits all towers.
- The four stations of batch 1 stand on several OSM buildings and touch the ground at the tracks. King's Cross, St Pancras, Paddington and Liverpool Street need a build of the piece if Generator changes the ground or the tracks there. Without that, the patch is enough.
