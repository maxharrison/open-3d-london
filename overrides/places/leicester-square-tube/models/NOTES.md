# Leicester Square

Run station.py and check.py with overrides/tools on PYTHONPATH. Origin
530000, 180800 on the British National Grid at 20 m ODN.

The four street doors follow OpenStreetMap nodes 1567761340, 1567842127,
1567842141 and 1568611250. Entrances 3 and 4 share way 139810507 v12.
The west and south fronts use ways 349340734 v4 and 139810508 v6. The
rings are simplified. Roof estimates are from the Environment Agency surface
survey. The two narrower stairs are centred on their wall openings. At the
south stair the first 9 m take the whole drop to clear the next building.

The Northern line follows stop positions on 139389296 and 230065330.
Piccadilly follows 1160780909 and 1160780910. The platform numbers use the
NaPTAN ordering for Piccadilly (3 and 4), not the conflicting OSM ref tags.
The two banks simplify 569860599 to 569860602 and 569860628 to 569860630.
The floor levels of -6.5 and -13.2 m ODN come from the [TfL depths
table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv)
less 100. The 13.7 m hall, the turns and lengths of the passages, platform
widths and stair runs are estimates. Escalators are static. The platforms
are straight. The model omits shop interiors, artwork and the curve of the
Northern platform. Blue and white checks run along both sides under a plain vault. The upper windows and arches are simplified.

All four keyboard walks reached 13.70 m on the real page. Chrome reported
no errors. Route strips covered 100,338 samples with 3.16 m minimum clearance.
Both sets intercepted 1,024 rays from 985 positions with the four doorways
masked. Projecting 150 m from each cap along the OSM tracks at half-metre
intervals, blending from the tangent to the mean course, with offsets of
9 m either side, gives 18 m minimum paired spacing and 6.7 m vertical at
crossings. These are proposed continuations outside the model.

## References

OpenStreetMap contributors. Commons photos used only for comparison.
Paired views are in data/lei/comparisons. The front views differ in camera
distance and the east façade is seen more squarely than in the photograph.

- [Sunil060902](https://commons.wikimedia.org/?curid=6306370), 2009-01-22, CC BY-SA 3.0
- [Sunil060902](https://commons.wikimedia.org/?curid=6306449), 2009-01-22, CC BY-SA 3.0
- [Sunil060902](https://commons.wikimedia.org/?curid=6306498), 2009-01-22, CC BY-SA 3.0
- [Rossographer](https://commons.wikimedia.org/?curid=143532399), 2019-02-19, CC BY-SA 2.0
- [Sunil060902](https://commons.wikimedia.org/?curid=4588091), 2008-08-18, CC BY-SA 3.0
- [Sunil060902](https://commons.wikimedia.org/?curid=4588112), 2008-08-18, CC BY-SA 3.0

## Platform comparisons

- Northern, looking along the platform with the bench on the left. The real track curves and the model runs straight, with larger checks and simplified seating.
- Piccadilly, looking towards the portal with the rails on the right. The entrance tile borders and suspended fittings are simpler and the poster fields have no pictures.
