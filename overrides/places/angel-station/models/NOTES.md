# Angel

One entrance on Islington High Street, gates, three long escalators to a turn at the intermediate concourse, then a shorter bank to the west end of the former island. Four level links serve the separate northbound bore. The disused lifts, service rooms and original entrance are outside the passenger model.

## Survey and estimates

OpenStreetMap contributors (ODbL), London extract transformed with OSTN15 to EPSG:27700. Station node 1670707904 v41, door 1623696416 v9 and station way 1092651671 v3. Replace the single storey station footprint only. The stone surround and blue fascia are an insert. The adjoining Angel Square buildings 1244221140 and 1244221139 and former station 44130944 stay. The threshold is centred at E531474.57 N183244.62, 7.60 m wide and 3.19 m high. The upper entry clears 3.20 m above the 34.53 m OD floor through w1244221140 v3 over the escalator. Its room continues across the replaced station footprint w1092651671 to the full 7.60 m doorway and beyond the pavement face. It does not cut w1244221139 or the former station.

Origin E531557.53 N183088.41. Street and hall 0 local, +34.53 m OD from the Environment Agency 1 m composite DTM. Intermediate landing −27.50 local, +7.03 OD. Both platform edges −36.13 local, −1.60 OD. The [TfL depth table](https://foi.tfl.gov.uk/FOI-0493-2223/Copy%20of%20Station%20depths.csv) gives 98.4 above LU datum for both. Subtract 100 for OD. Rail heads estimated 0.98 m below the edge, −37.11 local or −2.58 OD.

[TfL layout via IanVisits](https://www.ianvisits.co.uk/articles/3d-maps-of-every-underground-station-ab-14630/) for connections only. [Station history](https://en.wikipedia.org/wiki/Angel_tube_station) describes the filled track and long escalators. [TfL work notice](https://www.wired-gov.net/wg/news.nsf/articles/Angel%2BTube%2Bstation%2Bto%2Bbe%2Bexit%2Bonly%2Bat%2Bweekends%2Bfrom%2Bearly%2B2027%2B28102026112000?open=) describes the upper bank. Modelled incline 60.97 m with 27.50 m fall. The lower pair runs 17 m horizontally and drops 8.63 m. The intermediate route, lower bank, arch profiles, gate layout, link positions, service wing and finishes are estimates. Southbound clear deck spans 8.20 m before furniture, northbound 3.75 m. The static steps rise at most 0.174 m. Simple files use continuous slopes.

[TfL departures](https://tfl.gov.uk/tube/stop/940GZZLUAGL/) give P1 southbound and P2 northbound. Track positions follow ways 711992759 v11 and 15719008 v33 with small straightening. Stop nodes 7792628213 and 12292769347, both v2, stand in for train centres. Doors open right in travel order on both tracks, inferred from the platform sides.

## Interfaces

Ground cut clockwise from the upper landing, in metres E,N. Close the ring to its first point.

    531469.899 183234.022
    531469.457 183232.433
    531468.561 183232.682
    531466.913 183226.757
    531473.425 183224.945
    531475.074 183230.870
    531474.178 183231.119
    531474.620 183232.709

The first and last points in tracks.json give each mouth in travel order. Vertical sections run parallel to (17.62, 63.34) in plan. Each has a semicircle of radius 1.91 m above vertical sides 1.83 m high, flat invert −2.95 m OD and crown +0.79 m OD. Spring centres at −1.12 m OD follow below. Remove tube.tunnel_caps to continue the 25 m stubs.

| Platform | From E,N | To E,N |
|---|---|---|
| 1 | 531473.149, 183143.109 | 531653.326, 183078.133 |
| 2 | 531649.536, 183062.816 | 531465.271, 183113.095 |

## Approaches for Generator

Checked against King's Cross Tube e3c2216 and Old Street 07a07a9 tracks.json. Connect by direction, blending each cap into OSM over 40 m. The following grades are mean estimates from Angel outwards.

- King's Cross P8 to Angel P1 and Angel P2 to King's Cross P7. Rails −12.08 OD at King's Cross, edges −11.10. Runs 1180 and 1181 m, about −0.805%. Include way 185011094 on the P8 side. Minimum plan separation 5.569 m, leaving 1.749 m between 3.82 m profiles.
- Angel P1 to Old Street P2 and Old Street P1 to Angel P2. Rails −8.98 OD at Old Street. Runs 1259 and 1247 m, −0.508% and −0.513%. Old Street P2 is 6.65 m from the raw line, so retain the blend.
- Near E532046 N182912 the raw Old Street pair comes within 2.830 m. At equal depth that overlaps by 0.990 m. In a trial, sample each path at intervals up to 4 m. Where the nearest point on the original opposite path is less than 4.60 m away, move away along that normal by half the deficit. Maximum displacements 0.885 and 0.872 m. Result 4.586 m minimum, 0.766 m clear, with all caps fixed. Apply in the connecting tunnel builder. No external tunnel is included here.

## Wikimedia Commons references

Photos used for appearance only. No images are embedded.

- Sunil060902, 24 July 2008, CC BY-SA 3.0. [Entrance](https://commons.wikimedia.org/?curid=4439703), [northbound](https://commons.wikimedia.org/?curid=4439733), [southbound](https://commons.wikimedia.org/?curid=4439756).
- Oxyman, 28 December 2007, CC BY-SA 2.0. [Ticket barrier](https://commons.wikimedia.org/?curid=13221620).
- Thryduulf, 24 October 2005, CC BY-SA 4.0. [Descending](https://commons.wikimedia.org/?curid=423948).
- Alexhowarth, 20 December 2007, public domain. [Centre escalator](https://commons.wikimedia.org/?curid=3363776).
- Matt Brown, 24 February 2016, CC BY 2.0. [Former island](https://commons.wikimedia.org/?curid=132667487).
- Amanda Slater, 26 September 2024, CC BY-SA 2.0. [Long bank](https://commons.wikimedia.org/?curid=153248701).

### Southbound curve

A natural cubic spline through the southbound control points replaces the sharp joins. The tightest fitted radius is 173 m. The edge, vault and track use chords within 35 mm of that fit. The train takes samples every 1.99 m. The approach test follows the two bends for 155 m at each end instead of projecting the end tangents.
