# Waterloo Underground

Load the matching detailed or solid files together. They use E531000 N180000 at 4 m ODN, with axes east, up and south. Tube GLBs have the underground flag. The Casson Square tower is a separate full building. Only lights use lamp. No artwork, text, logos or photographs are embedded.

## Sources and estimates

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Positions and bearings are estimates from the London extract, transformed to British National Grid. Local x follows the Northern line northwest from E530966 N179987. Local y runs southwest.

- York Road node 6735162515 v2, approach 692852873 v5 and escalator 692852874 v3 lead into Four Casson Square, way 535308535 v5. [TfL announced the rebuilt entrance in 2019](https://tfl-newsroom.prgloo.com/news/tfl-press-release-south-bank-entrance-reopens-at-waterloo-underground-station). The June 2024 photograph and the London extract support the new frontage. The canopy is solid and the hall, turn and three escalator lanes are estimates.
- Waterloo Road node 4275242334 v5, covered way 693173501 v2 and escalator 428424717 v2 locate the lower ticket hall by Cab Road 184842977 v8. Its steel front, blue strip, brick recesses, girders and splayed columns use estimated dimensions. The railway outline 4245075 v73 stops short of the covered approach. Roof relation 13907886 v2 covers the entrance and part of the hall.
- Ways 436223287 v3, 437850645 v2 and 437850650 v2 guide the three banks under the railway. Footways 437089181 v3, 437850662 v3 and 437850663 v4 guide the intermediate passages. The connections are simplified into parallel galleries and cross passages with static escalators. The [TfL diagrams via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-tuvw-14744/) informed connectivity only. No drawing is traced or distributed.
- Northern platforms 437089184 v12 and 437089183 v10, tracks 110364162 v27 and 329109628 v16, cross passages 437089186 v3, 437850655 v3, 437850657 v3 and 437850658 v3. The four landings are aligned across the pair and the tracks straightened and spread for the linked stairs. Paving and trim are simplified.

The [TfL station depths table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 4 m outside and 82.8 for both Northern platforms. Subtracting 100 gives −17.2 m ODN. The model uses that for the platform and takes the rails 0.98 m lower. Street floors use 4 m ODN. The connecting galleries at −11.6 m ODN are estimates.

## Interfaces

Opening and clear volume dimensions follow. Positions are BNG at 4 m ODN except the Waterloo Road threshold at 3.78 m. A short slope climbs to the hall at 4 m. Distances run inward from the centre of each opening, then left when facing in. Only the railway opening needs work in another model.

- Four Casson Square 535308535 at E530912.426 N180021.983, inward (−0.872512, 0.488592). Allow 7.2 m wide by 2.82 m high between the piers. The canopy spans 9.8 m and projects 2.61 m. Clear 0 to 17 m inward, −5 to 15 m left, height 3.2 m. The escalators begin 11 m inside and 10.5 m left of the door and return under the pavement. The 47 m run is an estimate to keep the roof below pavement level.
- Railway 4245075, roof relation 13907886 and Cab Road 184842977 at E531156 N179962, inward (−0.329994, 0.943983). Allow 7.2 m wide by 3.18 m high in the 20 m wide steel front. Clear 0 to 16 m inward, 10 m either side, height 5.1 m. Continue the central opening from 16 to 46 m inward, 2.65 m each side, from 0.5 m below the sloping floor to 3.4 m above it. The floor falls 0.52 m per metre from 4 m ODN at 16 m.

The three closed gates below the main-line concourse are at the following centres. All face along local x, with 4.6 m clear between posts and 2.53 m clear height above 4 m ODN. The railway modeller owns the onward connections to the higher concourse.

| Gate | East | North |
|---|---:|---:|
| Main | 531015.80 | 179937.07 |
| Lower concourse east | 530987.28 | 179904.78 |
| Lower concourse west | 530981.03 | 179901.63 |

Tracks in tracks.json run in travel order. Coordinates are BNG and rail top ODN. Each stop lies halfway along a 134 m stopping length, or 70 m for Waterloo & City. The platform edge is 1.55 m from the centre. On the 134 m platforms the extra 7 m of vault is at one end. Beyond it the running tunnels continue 25 m. Remove the black end faces from tube.tunnel_caps when connecting a tunnel. The mouth has a 1.91 m semicircle centred 1.46 m above the rail with vertical sides to 0.37 m below it.

## Wikimedia Commons references

- [Entrance](https://commons.wikimedia.org/?curid=4487387), Sunil060902, 2008-01-19, CC BY-SA 3.0.
- [Escalators](https://commons.wikimedia.org/?curid=119558017), Robin Sones, 2013-07-14, CC BY-SA 2.0.
- [Northern platform](https://commons.wikimedia.org/?curid=150112015), PEPSI697, 2024-07-07, CC BY-SA 4.0.
- [York Road](https://commons.wikimedia.org/?curid=175997362), N Chadwick, 2024-06-09, CC BY-SA 2.0.
- [Ticket hall](https://commons.wikimedia.org/?curid=150112013), PEPSI697, 2024-07-07, CC BY-SA 4.0.
- [Girders](https://commons.wikimedia.org/?curid=119558056), Robin Sones, 2013-07-14, CC BY-SA 2.0.

## Bakerloo

OSM platforms 960752018 v8 and 437850636 v11 lie almost directly above one another. Ways 1465425008 v2 and 1465425031 v2 give the approaches. The TfL table gives 85.1 northbound and 88.2 southbound, so platforms 3 and 4 are at −14.9 and −11.8 m ODN. The model raises platform 4 by 1.35 m to −10.45 m ODN. The rail tops are at −15.88 and −11.43 m ODN.

The 3.1 m level difference cannot accommodate two overlapping full-height vaults. The model shifts the tracks apart to 18 m between centres on the straight. Eleven shallow bends approximate the approaches. Both platforms are on the driver's left. The two crossing passages at −8.8 m ODN, the width of the stairs and the exact landings are estimates based on the connections of ways 437850646 v1, 437850659 v3, 437850656 v2, 437850660 v1 and 437850654 v1. The crossings run above platform 3. Each has flights down to both platforms. A third stair links the two inner landings directly.

The [Bakerloo platform photo](https://commons.wikimedia.org/?curid=173834083) by Matt Brown, 2025-08-27, CC BY 4.0, informed the offset cream paving bands, running bond tiles and dark bands. The real platforms bend more sharply.

## Jubilee

[Waterloo arrivals](https://tfl.gov.uk/tube/stop/940GZZLUWLO/waterloo-underground-station?lineId=jubilee) identify 5 as westbound and 6 as eastbound. Both use the right side. The TfL table gives 74.0 for both, or −26 m ODN, with estimated rail tops at −26.98 m. OSM ways 436223282 v15 and 961586468 v8 give the platform alignment. The model straightens and extends them to the common length, with 17 m between tracks for the two lower banks.

Ways 428424717 v2, 436223281 v5, 436223283 v7, 436223284 v6, 436223288 v3 and 436223289 v3 guide the banks and link to the older lines. The intermediate gallery, bends, landings and three cross passages are estimates. The lower shafts have 5.3 m outside width within a 6.16 m gap between the back walls. The long transfer passes above platform 6. Its two belts and the escalators are static. The glass screens have a regular estimated spacing and stay closed. The panel joints, leaning rails and concrete vaults are simplified. There are no lifts or shops.

- [Moving walkway](https://commons.wikimedia.org/?curid=107542066), Rod Allday, 2011-03-19, CC BY-SA 2.0.
- [Jubilee platform](https://commons.wikimedia.org/?curid=3624407), Badudoy, 2008-02-15, CC BY 3.0.
- [Eastbound screens](https://commons.wikimedia.org/?curid=4838109), Sunil060902, 2008-09-19, CC BY-SA 3.0.

## Checks

Run casson.py and station.py with PYTHONPATH=overrides/tools, refresh the model hashes and run check.py. The walk samples 1.2 m strips on the exported solids. A vectorised check of 221,109 samples gave a maximum rise of 76 mm and minimum clearance of 2.82 m. With the street openings masked, 2,181 views × 1,024 rays found no escapes in either mesh set. The Northern vault has 1.03 m to the gallery floor. The lower Bakerloo vault has 1.53 m to the crossing floor. Sampling a 12 m bogie span every 0.1 m left at least 82 mm at the body and 17 mm at the door sill to the platform edge. These are geometric checks without a moving train.

The 540 m generator-tracks build with the engine-train viewer loaded the station models in Chrome with a clean console after the track tiles finished. A continuous walk from 2 m outside Waterloo Road, 0.825 m right of centre looking in, passed the gates and reached −1.77 m ODN on the descending bank. Existing map geometry cuts through the left side of the ticket hall and one escalator lane. Four Casson Square now replaces the generated wall. The walk and ray counts cover the station meshes alone. The railway concourse model was absent from this build.

## Four Casson Square

Way 535308535 v5 gives the quadrilateral outline and 105 m height. The building uses the same plan origin as the Tube and the generated ground level (4.17 m ODN in the test build). The lower solid leaves the whole ticket hall clear. The June 2024 York Road view above guides the stone grid and dark window boxes. Bay spacing, 31 upper rows, rear elevations, roof and the ground-floor subdivision are estimates. The replacement scored 0.931 footprint overlap in the 540 m build. The right-hand lane of the Waterloo Road entry remains the route to use until the railway opening is clear.
Chrome walked continuously from 2 m outside to 10 m inside the hall at 4 m ODN with a clean console.

## Waterloo & City

OSM ways 437268570 v12 and 434684280 v16 locate platforms 25 and 26. Ways 1568837671 v1 and 1568837670 v1 give the track direction. Both rows in the TfL table are 98.2, giving −1.8 m ODN for the platforms and an estimated −2.78 m ODN for rail tops. The two 70 m faces are straightened. The 5.5 m track spacing leaves room for the central masonry wall. The model assigns departures to 25 and arrivals to 26 as a simplification. The straight 62 m depot stubs use the common caps. In the north-west the tracks bend 12.5 degrees to the north behind the platforms, with a radius of about 60 m, and end after 13 m. The line turns north there in OSM. The bend is an estimate that leaves room for the rest of the curve. The track projections cross the Northern line with 15.4 m between rail levels. The depot fan and crossovers are omitted.

Stairs 437268574 v1 and 434684278 v2 and way 437266058 v3 guide the paths up to the lower railway concourse. The shared hall, side link to the existing main gate, landing positions and 18 m flights are estimates. The closed gate facing along the platform axis (−0.854, 0.520) is at E531006.73 N179923.00 with 4.58 m between posts and 2.55 m clear above 4 m ODN.

The flat ceiling, red beams and seats, yellow edge, cable runs and blind niches use the [2008 platform view](https://commons.wikimedia.org/?curid=4428208), Sunil060902, 2008-07-22, CC BY-SA 3.0, and the [2023 view](https://commons.wikimedia.org/?curid=141581078), Matt Brown, 2023-11-23, CC BY 2.0. The masonry is cleaner and more regular than in the photographs.

The shallow platform model has a deep roof beam above the tracks. A thinner roof left the whole station outside the viewer’s underground visibility threshold. In the rebuilt Chrome page both platforms were visible with the player standing at −1.8 m ODN and the console was clean.

## Approach clearance

At 1 m intervals out to 50 m beyond each cap, blend the cap tangent back to the corresponding OSM course, keeping the rail height constant. Continue the Waterloo & City depot stubs straight for this test. This estimates the page extension. At the Bakerloo convergence the adjusted rail levels leave 4.45 m vertically. Other crossings leave at least 8.8 m. The closest level pair is 5.50 m apart. After raising platform 4 the walk test covered 221,109 samples with 108 mm maximum rise and 2.82 m clearance. Both ray checks passed from 2,181 points with 1,024 directions each.

## Ground openings

The colonnade carries its own sloping base for the first 8 m of the flight
inside its cut. The adjoining stairs supply the finished surface. The York
Road stair base overlaps the landing edges to avoid gaps after GLB rounding.
For the 150 m projection keep the Waterloo & City depot ends straight.
The running end follows the mean route with 2.75 m offsets. Minimum pair
spacing is 5.50 m. The Bakerloo lines retain 4.45 m height separation.
