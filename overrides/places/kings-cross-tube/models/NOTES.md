# King's Cross St Pancras Underground

The models share origin E530250 N182950 at 17 m ODN. Plan coordinates in station.py are metres east and north. Render the detailed set or the corresponding collision solids together. Only the lamps use the lamp material. There are no textures, signs, maps or logos.

## Entrances and halls

Positions come from the London extract, © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. The [TfL station depths table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 17 m for the street. The four approaches sample 16.7 to 17.6 m in the [EA 1 m DTM](https://environment.data.gov.uk/dataset/13787b9a-26a4-4775-8523-806d13af58fc), © Environment Agency 2022, OGL v3. The halls use an estimated common level of 12.4 m ODN. The [TfL drawings via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-hijklm-14683/) informed connections only.

- The forecourt entrance follows node 911189370 v15 and steps 77417162 v5. It replaces the small access building 303377742 v14 to keep its stairs clear. The stair and overhead beams simplify the split between stairs, escalators and lift.
- The square entrance follows node 2670344081 v10, stair 383553352 v10 and roof 429266904 v6. The pale cladding and bollards stop at the Tube frontage. The railway canopy belongs to the railway model.
- Nodes 4281073750 v7 and 3951413141 v7 locate the St Pancras approaches. Node 14120966536 v1 duplicates the first. Ways 428980918 v8 and 391879666 v6 describe the ground-level connections. The striped arch treatment uses the hotel entrance photograph. Both have simplified direct stairs in place of internal turns, lifts and lobbies. The hotel supplies the first surround. The second entrance is in the forecourt retaining wall.
- Indoor areas 391879659 v21, 429052445 v10 and 428889543 v13 guide the main, western and northern ticket halls. The long link follows 429189636 v7 and the western passage follows 45856733 v9 and 429052447 v5. The rooms are squared off and gate positions, finishes, stair widths and exact landings are estimates. The main hall and western hall use the northern hall as a finish reference.
- Ways 293088165 v6, 382641364 v6 and 293088166 v4 guide the passages to St Pancras and the curved light tunnel. The light panels use a fixed pastel pattern. The upper end of stair 293088163 v5 is in the Gridiron, 265720688 v9. Its doorway is cut through the north face of the host. The independent access through Belgrove House at 14212130158 v1 and the outlying Thameslink subway are outside these models.

## Handoffs

The first three railway gates stand at 17 m ODN. The two St Pancras gates (2428147211 and 3858588809) meet the arcade floor at 17.44 m ODN. The stair flights absorb the extra 0.44 m in their risers. The host gates in fb8882b are still closed at 17 m. When joining, remove those gates and clear the arcade floor over the second flight. Each needs a 2.8 m clear opening by 2.6 m high. Bearings below are unit vectors pointing into the Tube. The last row is a separate building at 19.7 m ODN with a 4.7 m wide opening by 2.6 m high. Approximate heights come from the terrain. The host models have not been edited.

| OSM entrance | East | North | Inward east, north | OSM stairs |
|---|---:|---:|---|---|
| 3951416907 v5 | 530215.60 | 183104.70 | 0, −1 | 391879676 v7 |
| 3951416904 v2 | 530183.00 | 183085.30 | 1, 0 | 391879677 v8 |
| 3951416908 v5 | 530169.80 | 183114.00 | 0.800, −0.600 | 382641363 v5 |
| 2428147211 v10 | 530098.60 | 183130.40 | 0.892, −0.451 | 293088164 v8 |
| 3858588809 v4 | 530077.70 | 183155.00 | 0.494, −0.870 | 430114795 v4 |
| 2966431610 v7 | 530153.726 | 183249.093 | −0.042, −0.999 | 293088163 v5 |

For the second stair the 17.44 m host floor extends at least 6 m over the descending centreline. A 3.30 m wide cut for the first 7 m clears the stair casing through the arcade slab. Its BNG corners are E530076.27 N183154.19, E530079.13 N183155.81, E530082.59 N183149.73, E530079.72 N183148.10. The Tube and railway gates stay closed until that work is done.

## Wikimedia Commons references

- [Forecourt](https://commons.wikimedia.org/?curid=151136460), No Swan So Fine, 2024-08-03, CC BY-SA 4.0.
- [Square](https://commons.wikimedia.org/?curid=20256008), Sunil060902, 2012-07-13, CC BY-SA 3.0.
- [Hotel](https://commons.wikimedia.org/?curid=93737935), TheFrog001, 2020-08-08, CC0.
- [Northern ticket hall](https://commons.wikimedia.org/?curid=8643292), Sunil060902, 2009-11-30, CC BY-SA 3.0.
- [Tunnel](https://commons.wikimedia.org/?curid=132127500), Robert Lamb, 2016-01-16, CC BY-SA 2.0.
- [Light panels](https://commons.wikimedia.org/?curid=163203075), Eden, Janine and Jim, 2025-03-17, CC BY 2.0.

## Checks

Run station.py then check.py with PYTHONPATH=overrides/tools from the project root. Refresh both SHA-256 hashes per model after rebuilding. The first four models passed 69,370 samples over strips 1.2 m wide. Minimum clearance was 2.83 m. A separate one-sided test masked the four street fronts and found no escapes from 586 viewpoints with 1,024 rays per point in the detailed or solid set.

The 520 m build included the King’s Cross railway model and St Pancras hotel. Chrome walked from the pavement down each of the four street stairs to 14.23, 15.64, 14.93 and 14.35 m ODN respectively. The console was clean. The street faces omit the adjoining railway canopy, adjoining shopfronts and decorative stonework beyond the arch. The coloured panels are static.

## Northern line

OSM platforms 205619919 v16 and 205619920 v16 guide the pair. TfL gives 88.9 for both. Subtracting 100 gives −11.1 m ODN, with rail top estimated at −12.08 m. The short surveyed faces are straightened and extended for the shared 134 m stopping length. Tracks in tracks.json use BNG, ordered in the direction of travel. Platform 7 runs towards Euston and platform 8 towards Angel. Both use right-hand doors. The extra 7 m of vault precedes each local axis origin. Remove the black end faces on the 25 m approach tunnels when joining them.

Ways 391879662 v5, 391879688 v4, 391879673 v8 and 429189629 v4 guide the northern descent. Intermediate landings at 5.8 and −5.1 m ODN are estimates. The lower landing crosses above platform 8 with 1.43 m from the crown to the landing floor. A final flight leads between the bores. The cross passages follow ways 429189633 v3, 391879679 v3, 429189631 v7 and 429189634 v5 with a central opening for the stairs. Spacing is adjusted to suit the descent. The older route through the Victoria line interchange is outside this stage.

The [platform photograph](https://commons.wikimedia.org/?curid=20256007), Sunil060902, 2012-07-13, CC BY-SA 3.0, guides the green floor, light tiling, blue jambs and lighting. The [escalator landing](https://commons.wikimedia.org/?curid=27860524), mattbuck, 2013-06-02, CC BY-SA 3.0, guides the rounded balustrades. The [railway escalator view](https://commons.wikimedia.org/?curid=8643329), Sunil060902, 2009-11-30, CC BY-SA 3.0, shows the glazed railway concourse beyond the handoff. Escalators are static, advertising panels are blank and the small tile patterns are omitted.

The six models passed 113,512 samples with 2.83 m minimum clearance and 73 mm maximum rise between samples. The route approaches each handrail in the middle of a lane. The one-sided ray check covered 1,022 viewpoints with 2,048 directions each and no escapes in either set. Sampling the straight track every 0.1 m left 234 mm to the reference body and 130 mm to the projecting sill at the platform edge.

Chrome reached both platforms at −11.1 m ODN and walked down each of the two banks and the final flight in separate tests. The console was clean.

## St Pancras hotel and Euston Road ramp

Only node 4281073750 needs an opening in the hotel model. The block and gate are in fb8882b. Use 17.26 m ODN at the hotel and 17.62 m at the retaining wall and spring the half ellipse at 2.82 m above it. Clear the stairwell behind the face to 3.36 m above the descending floor. The surround projects 0.17 m outside the face. The centres follow the OSM entrances. The masonry profile is estimated.

| Entrance | Centre east, north | Inward east, north | Clear width | Crown above threshold | Stair length |
|---|---|---|---:|---:|---:|
| 4281073750 | 530199.90, 182910.90 | −0.879989, −0.474994 | 5.20 m | 3.938 m | 14 m |
| 3951413141 | 530166.70, 182868.30 | −0.474994, 0.879989 | 5.10 m | 3.916 m | 11 m |

Node 3951413141 is a vertex of retaining wall 108334212 v3 and indoor area 429052445 v10. Footway 391879666 runs from it into the hall. It is about 26 m in front of the hotel. The EA surface rises from about 17.6 to 21.6 m ODN behind the wall. The model follows the OSM wall in plan. The rise along the ramp comes from the surface survey. Its 7 m depth, coping and pier spacing are estimates. The rear terrace, adjacent recesses and cast iron details are omitted.

The [northwest Euston Road entrance](https://commons.wikimedia.org/?curid=5496165), Sunil060902, 2008-12-09, CC BY-SA 3.0, shows the striped arch set into the red brick wall. The opening is wider and the stonework flatter in the model.

The light tunnel has a luminous white wall with fine bands of pink and cyan light. Groups of five black slats wrap the other wall and ceiling.

## Victoria and Piccadilly

OSM ways 205619925 v12 and 205619926 v13 locate Victoria platforms 3 and 4. Ways 205619924 v20 and 205619921 v17 locate Piccadilly 5 and 6. TfL gives −0.1 and −5.6 m ODN respectively. The straightened 134 m pairs sit roughly 10 and 14 m east of the mapped alignments to keep the bores separate. The closest crossing leaves 1.53 m. The transfer gallery, older approach and stair banks simplify ways 391879694, 391879667, 428590892, 391879672, 391879674 and 428947960. Landings and widths are estimates. Lifts and slight platform bends are omitted.

[Victoria](https://commons.wikimedia.org/?curid=20256000) and [Piccadilly](https://commons.wikimedia.org/?curid=20256004), Sunil060902, 2012-07-13, CC BY-SA 3.0. The colour panels are simplified and the empty frames replace advertising.

The walk check covered 216,167 samples with 2.83 m clearance and at most 73 mm rise. Both meshes held 1,024 rays from each of 1,999 viewpoints. Chrome found both platforms and upper landings at the expected levels with a clean console.

## Euston Road

Platforms 1 westbound and 2 eastbound carry the Metropolitan, Circle and Hammersmith & City services. Each physical track appears once in tracks.json under Metropolitan. The pair follows OSM ways 205619917 v15 and 205619916 v16, straightened to a common heading. TfL gives 109.1 for both platforms, or 9.1 m ODN. The two bridges and four stair flights simplify OSM ways 391879682, 428963120, 428963119, 391879690, 391879692 and 391879680. Bridge offsets, the approach from the western hall and the shallow ribbed roof are estimates. The model uses the shared tunnel caps and track gauge. It omits small changes in curvature, signs and suspended displays.

[Platform looking clockwise](https://commons.wikimedia.org/?curid=20256340), Sunil060902, 2012-07-13, CC BY-SA 3.0. The earlier hall photograph is a finish reference for the bridge only.

The full walk check covered 259,672 samples with at least 2.29 m clearance and at most 73 mm rise. From 2,436 viewpoints, all 1,024 rays hit both the detail and solid meshes. The nearer bridge landing leaves 0.218 m between its footprint and the older passage.

## Approach clearance

Checked all track pairs with 50 m extensions at constant height, sampling each metre and blending the tangent into the corresponding OSM course. This estimates the page continuation. The minimum vertical gap at crossings is 5.50 m. The closest level tracks are the shallow pair at 4.46 m. No height changes were needed.

## Gridiron opening

Way 265720688 v9 has a 4.7 m wide entrance at E530153.726 N183249.093. The pavement and top step are at 19.87 m ODN. The two rooms clear the 14.31 m descent and the north wall to 0.3 m outside. The ceiling cut reaches 23.20 m ODN, 6.2 m above the model datum. The door head is 2.6 m above the pavement.

## Old link at the Victoria and Piccadilly approaches

The upper flight now starts at E530285 N182964, 6 m north of its previous
position. The stair is still 2.8 m wide between wall centrelines. Its four
5.5 m sections keep the vertical bounds of the sloping triangles close to
the flight. The landing turns north to rejoin the existing lower stair.
This alignment is an estimate to clear the generated tunnels.

Generator 05e6b67 reproduced both warnings on the original model and
neither after this change. Within 12 m of E530281 N182957, the old link
clears the northbound Victoria approach by at least 1.83 m and the eastbound
Piccadilly approach by at least 2.84 m in both meshes. These conservative
bounds compare each triangle with the generated segments, allowing 2.2 m
on each side of the axis, 3.6 m above rail and 0.7 m below. The 1.2 m
walking strip through the link had 3.16 m minimum headroom over 6,104 samples.
