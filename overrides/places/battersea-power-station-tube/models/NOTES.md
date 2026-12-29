# Battersea Power Station Underground

Origin E529043 N177255. Local x follows (0.764, 0.645) towards Nine Elms. OSM projected with OSTN15 gives the east pavilion way/925859532 v9 and node/9110399663 v2. The west doors follow the south-west face of the office way/1289648053 v5 near way/1464005054. Keep the office. The rooms in models.geojson clear its ground floor and the stair head. The power station model and riverside square are further north, separate from these entrances.

The EA terrain records construction here, down to -1 m at the east end. I used the adjacent pavement and road at +4.2 to +4.8 m to estimate a common threshold of +4.60 m OD. The western approach rises towards the road. Check the finished plaza when a later survey is available. The intermediate hall at -7.70 m is estimated from the escalator runs. [TfL station depths](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) less 100 m give the island at -13.50 m OD, 18.10 m below the door. Estimated rail level is -14.48 m.

OSM ways 985461120, 985461121 and 985461125 v2 and 1464005048, 1464005050 and 1464005051 v1 locate the two upper banks. Ways 985461116 v3 and 985461119 v5 give the concourse junction. Ways 985461100 to 985461103 v2 descend to the island. Lifts are represented by closed doors. The two platform ways 985461097 and 985461098 v7 and tracks 985771371 v5, 984133666 v10 and 984133664 v8 give the alignment. I straightened the box and centred the stops between nodes 9113091954 v5 and 9113091955 v3. The line ends at the western caps. The 25 m tails extend beyond the mapped buffers. Numbering and use of one road in each direction are assumptions for through running. Real terminating trains can reverse.

## Commons references

The east pavilion omits the distant chimneys and plaza works. The concourse has simplified panel joints and blank fascias. The island omits hanging signs. The lower bank has a plain parapet. The west view shows the insert without the surrounding office.

[Battersea Power Station stn building and namesake.jpg](https://commons.wikimedia.org/wiki/File:Battersea_Power_Station_stn_building_and_namesake.jpg) by Sunil060902, 2021-09-21, CC BY-SA 4.0.

[Battersea Power Station concourse look east 2025.jpg](https://commons.wikimedia.org/wiki/File:Battersea_Power_Station_concourse_look_east_2025.jpg) by Sunil060902, 2025-10-07, CC BY-SA 4.0.

[Battersea Power Station platform1 look east.jpg](https://commons.wikimedia.org/wiki/File:Battersea_Power_Station_platform1_look_east.jpg) by Sunil060902, 2021-09-21, CC BY-SA 4.0.

[Battersea Power Station escalators west.jpg](https://commons.wikimedia.org/wiki/File:Battersea_Power_Station_escalators_west.jpg) by Sunil060902, 2021-09-21, CC BY-SA 4.0.

[Battersea Power Station west entrance 2025 01.jpg](https://commons.wikimedia.org/wiki/File:Battersea_Power_Station_west_entrance_2025_01.jpg) by Sunil060902, 2025-10-07, CC BY-SA 4.0.

## Through tunnels in the test area

Run approaches.py with generator-tube's generator/src on PYTHONPATH, the area's centre.osm.pbf and Vauxhall's models/tracks.json. Capture stdout as the test area's lines.js only. This is a local test for the four Northern services between the terminus, Kennington and Oval. It omits the reversing loop and other lines from the output. The Victoria pair from Stockwell to Vauxhall participates in the clearance calculation. The ordinary build still needs Generator to support the junction at Kennington. Do not replace a city build's lines.js.

With a 4.60 m target, the four Victoria crossings at E530593 to 530617 have 4.532, 4.593, 4.692 and 4.701 m rail separation. The Oval pair at E531154 and E531169 have 7.669 and 4.594 m. The 4.35 m default gave only 4.354 m at the second Oval crossing in the isolated Northern test. These are model results, not surveyed tunnel depths.
