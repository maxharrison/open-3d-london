# Embankment

The survey gives 5.2 m OD on Villiers Street and 4.6 m towards the river.
Both doors share a 5.0 m datum. The model replaces way 205407099 v18.
Nodes 1925480736 v8 and 1925480735 v6 are the two ends of way 4336996 v13.
The single connected opens polygon in models.geojson gives the exact cut
under both doors, the hall and the three descending flights.

| Platforms | Platform OD | Relative to hall | Rail OD | OSM platforms and tracks |
| --- | --- | --- | --- | --- |
| District and Circle 1, 2 | -0.40 | -5.40 | -1.38 | 1534955991 v3, 1534955982 v1, 110637929 v25, 160478994 v20 |
| Northern 3 | -11.40 | -16.40 | -12.38 | 166709046 v17, 110364159 v17 |
| Northern 4 | -11.20 | -16.20 | -12.18 | 166709047 v15, 329109628 v16 |
| Bakerloo 5, 6 | -14.90 | -19.90 | -15.88 | 166421664 v14, 166421663 v14, 1465425029 v2, 167853601 v18 |

Positions use OSM and OSTN15. Platform heights use the [TfL table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) less 100 m.
The [hall](https://www.ianvisits.co.uk/articles/wp-content/uploads/sites/2/2015/07/embankment-tickethall.jpg),
[District](https://www.ianvisits.co.uk/articles/wp-content/uploads/sites/2/2015/07/embankment-districtline.jpg)
and [deep lines](https://www.ianvisits.co.uk/articles/wp-content/uploads/sites/2/2015/07/embankment-northern-bakerloo-lines.jpg)
TfL diagrams inform connections only. The corridors simplify the junctions and
combine parallel escalators, including OSM 1534955974 v1 and 1534955976 v1,
1534955977 and 1534955978 v2. Passage levels, façade dimensions, rail offset,
stop centres, door sides and chord fits are estimates. Both levels use the
same geometry for the rolling stock clearance. No staff rooms or retail interiors.

Each tracks.json endpoint is a cap centre in plan. Take the line perpendicular
to the end chord. The invert is 0.37 m below rail, sides at ±1.91 m up to
rail +1.46 m and a semicircle of radius 1.91 m above that. Omit cap to join.
The nearest crossing rails differ by 10.8 m within 150 m of the ends.
The two shallow tracks run together. Near E530360 N180136 the OSM centres
close to 3.12 m. Use a shared box there or spread the lines before drawing
separate bores. That section lies outside the GLBs.

## Daylight and interior comparisons

- Villiers Street has deeper shop reveals and more carved stonework.
- The river frontage has a short real step up to the common threshold.
- The shallow platforms have more signs and fewer visible floor joints.
- Northern has brighter curved panels and more overhead equipment.
- Bakerloo has a more elaborate end partition and a darker seat recess.
- The real interchange ceiling reflects the illuminated frames.

## Commons references

[Embankment tube stn north entrance.JPG](https://commons.wikimedia.org/wiki/File:Embankment_tube_stn_north_entrance.JPG) by Sunil060902, 2012-07-03, CC BY-SA 3.0.

[Embankment south entrance 2020.jpg](https://commons.wikimedia.org/wiki/File:Embankment_south_entrance_2020.jpg) by TheFrog001, 2020-07-05, CC0.

[Embankment station District Circle line look east.JPG](https://commons.wikimedia.org/wiki/File:Embankment_station_District_Circle_line_look_east.JPG) by Sunil060902, 2008-08-22, CC BY-SA 3.0.

[Embankment tube station, Northern Line platform 8 June 2013.jpg](https://commons.wikimedia.org/wiki/File:Embankment_tube_station,_Northern_Line_platform_8_June_2013.jpg) by Chris Sampson, 2013-06-08, CC BY 2.0.

[Embankment Southbound Bakerloo platform.jpg](https://commons.wikimedia.org/wiki/File:Embankment_Southbound_Bakerloo_platform.jpg) by TheFrog001, 2020-07-20, CC0.

[Embankment tube station connecting passage, 8 June 2013.jpg](https://commons.wikimedia.org/wiki/File:Embankment_tube_station_connecting_passage,_8_June_2013.jpg) by Chris Sampson, 2013-06-08, CC BY 2.0.
