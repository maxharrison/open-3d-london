# Charing Cross Underground

The origin is E530000 N180600 at 11.80 m OD. Surface levels use the EA 1 m
DTM on the surrounding pavements. I estimated the railway concourse height
from the adjacent Strand entrances because the survey sees through parts
of the building. The cuts in models.geojson give exact BNG corners and OD.
The first three serve Trafalgar Square, then exits 1, 2, 5, 6, 3 and 4.

| Access | OSM node and version | Threshold E, N | OD | Width |
| --- | --- | --- | --- | --- |
| Trafalgar Square | 1274040750 v11 | 530060.12 180427.52 | 9.30 | 2.92 |
| Subway | 9344480910 v3 | 530082.42 180448.38 | 10.10 | 2.60 |
| Subway | 1979188146 v5 | 530088.47 180444.97 | 9.90 | 2.64 |
| 1 | 1274040746 v11 | 530227.60 180533.57 | 12.40 | 2.92 |
| 2 | 826724221 v6 | 530244.70 180518.75 | 11.90 | 2.92 |
| 5 | 452514295 v10 | 530171.89 180479.93 | 12.40 | 2.92 |
| 6 | 1274040743 v6 | 530152.41 180511.48 | 12.50 | 2.92 |
| 3 | 12292507855 v2 | 530219.60 180494.97 | 11.80 | 2.92 |
| 4 | 12754166553 v2 | 530216.39 180454.92 | 11.80 | 4.50 |

Exits 3 and 4 are inside railway way 27038418 v40. Both rooms extend
through the thresholds. Keep 2.70 m clear under the fascia and 5.60 m
for the arch surrounds. A separate railway model needs to honour the cuts.
The two ticket halls are estimated at 5.80 and 6.60 m OD. The long
interchange rises 0.80 m from Trafalgar Square to the Strand. The lower
landing on the Bakerloo side is at -5.40 m. The real stairs turn and
divide more often. The escalators are static. No closed Jubilee platforms,
staff spaces, murals, adverts or lettering.

## Rail geometry

OSM station 3660442172 v19. The two Bakerloo platform ways 111971167 v7
and 111971169 v12 run beside 111971168 v15 and 167854375 v15. Northern
166707825 v11 and 166707824 v11 follow 139389296 v20 and 230065330 v23.
The track curves are fitted to OSM with room between the platforms for
the links. Numbers and sides are inferred from layout and travel direction.
The stop is at the estimated centre rather than the front of the train.
Both northbound and southbound trains open on the right in this model.

The [TfL table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv)
less 100 m puts platforms 1 and 2 at -11.80 m OD (-23.60 relative) and
5 and 6 at -8.40 m OD (-20.20 relative). Rails are estimated at -12.78
and -9.38 m OD. The [TfL drawing via IanVisits](https://www.ianvisits.co.uk/articles/wp-content/uploads/sites/2/2015/07/charing-cross.jpg)
informs connections only. OSM stair references include 111972509 v7,
112448576 v6, 112448577 v6, 1376788624 v1, 1384964130 v2 and 1391137812 v1.

Each tracks.json endpoint centres the removable cap in plan. The plane
is normal to the end chord. From 0.37 m below rail the sides rise at
±1.91 m to rail +1.46 m, then a semicircle of radius 1.91 m closes the roof.
There are no crossings within 150 m of the caps. The closest plan distance
is 5.86 m. The Northern joins to Embankment rise 3.0 m in 69.9 m northbound
and fall 2.8 m in 66.9 m southbound. Towards Leicester Square both grades
are below 0.75%. Bakerloo to Embankment needs about 1.6%.

For the onward Bakerloo connection from Embankment to Waterloo, the OSM
approach lines converge. On the southbound line rise from -15.88 m to
-11.43 m in the first 225 m from the Embankment cap, then hold that level.
The northbound stays at -15.88 m. This gives 4.45 m separation throughout
the close section (238 to 421 m), including E530724.61 N180075.80.
Interpolating over the full 485 m would put the tunnels through each other.
The connecting tunnels are outside these models.

## View comparisons

- Northern retains the black overhead band and suspended lights. The wall panels are plain in place of the historic images.
- Bakerloo has a paler vault and simpler orange-brown lower lining than the photo.
- Railway entrance has paired louvred arches. The railway hall around it belongs to the host.
- The subway has square tiles and dark treads. The stair is straightened and the centre handrail is omitted.

## Wikimedia Commons references

[Charing Cross Northern line platform - geograph.org.uk - 7424080.jpg](https://commons.wikimedia.org/wiki/File:Charing_Cross_Northern_line_platform_-_geograph.org.uk_-_7424080.jpg) by Bryn Holmes, 2018-08-08, CC BY-SA 2.0.

[Charing Cross station Bakerloo line Platform 1 Northbound - August 2024.jpg](https://commons.wikimedia.org/wiki/File:Charing_Cross_station_Bakerloo_line_Platform_1_Northbound_-_August_2024.jpg) by Captain Galaxy, 2024-08-30, CC BY 4.0.

[Charing Cross main line stn tube station entrance.JPG](https://commons.wikimedia.org/wiki/File:Charing_Cross_main_line_stn_tube_station_entrance.JPG) by Sunil060902, 2009-06-21, CC BY-SA 3.0.

[Charing Cross tube stn subway entrance.JPG](https://commons.wikimedia.org/wiki/File:Charing_Cross_tube_stn_subway_entrance.JPG) by Sunil060902, 2009-06-21, CC BY-SA 3.0.

[Charing Cross Subway Entrance (52149745990).jpg](https://commons.wikimedia.org/wiki/File:Charing_Cross_Subway_Entrance_(52149745990).jpg) by Chad Davis from Minneapolis, United States, 2019-04-30, CC BY 2.0.
