# Covering the City

Two parts: options to add to the overrides, and the order for working through the City. The user chose from both on 2026-12-23.

The City has about 1,880 buildings over 40 m². About 1,550 of them face a named street, and those are the ones that matter for driving. More than half of the 1,550 are drawn in the `plain` style, because OSM says little about how they look.

Counts come from the December 2026 OSM extract and the Historic England list. "Traditional" means listed, built before 1945, or drawn as brick, stone or church. The real number is higher, because OSM often lacks the date and material.

## 1. Options to add

Ranked by how much each would improve the whole City.

| Rank | Option | What it adds | Buildings on streets that would use it | Work for |
| --- | --- | --- | --- | --- |
| 1 | Different sides | The good front only where a building faces a street. Plain brick and fewer windows at the back, and blank walls against neighbours. | Nearly all 1,550 | Both |
| 2 | Floor-by-floor windows | Each floor can have its own height and window size, such as a tall first floor and a low attic. Now all floors above the ground floor look the same. | At least 620 traditional buildings | Both |
| 3 | Doors, steps and porches | A front door in the right place, with steps or a porch. Now no building has a door. | All 1,550. OSM maps an entrance on 371. | Both |
| 4 | Better shopfronts | Shop windows, a sign band, a door and an awning. The option exists now but is a flat pattern. | 390 with a mapped shop, bank, pub or café | Both |
| 5 | Cornices and ledges with depth | Mouldings that stick out and cast a shadow. Now they are a painted band. | At least 620 | Mostly Engine |
| 6 | Window surrounds | Frames, sills and small pediments around windows. | About 435 listed or stone buildings | Both |
| 7 | Wall panels and joints | Panel lines on metal, stone and concrete cladding, and solid bands between floors of glass. | About 250 modern buildings | Mostly Engine |
| 8 | Mansard roofs and dormers | Steep roofs with windows in them, common on older City buildings. | Not known. OSM tags only 4 mansard roofs. | Both |
| 9 | Pilasters and columns | Flat or round columns between windows. | Part of the 435 | Mostly Engine |
| 10 | Front walls, railings and balustrades | The low wall or railing in front of a building or along its roof. | Not known, probably few | Both |
| 11 | Balconies | Rows of balconies on flats. | Few, mostly the Barbican | Both |
| 12 | Steel bracing | Diagonal frames. | Very few. 23 street-facing buildings are 60 m or taller. | Do not add |

**Decision:** build options 1 to 5 together, with one change to the tile format. They cover the most buildings, and driving shows them most. The rest stay on the list, except bracing, which suits small 3D models.

### Gains without any overrides

These suit Generator, because they work everywhere:

- Read the [Historic England list](https://historicengland.org.uk/listing/the-list/), which is open data. It finds 378 listed buildings on City streets, and 190 of them are drawn as `plain` today. A listing alone does not say what a wall is made of, so it can only give a better guess.
- Give a building a shopfront when OSM has a shop, bank, pub or café inside it.
- Report every out-of-date override in one run. The check now stops at the first one, which will be slow after an OSM update once there are hundreds.

## 2. Order

**Decision:** the user agreed this order.

Each building is counted once, in the first area that reaches it.

| Order | Area | Main streets | Buildings | Listed | Grade I | Drawn as plain |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank and Cornhill | Cornhill, Threadneedle Street, Lombard Street, King William Street, Old Broad Street | 134 | 62 | 11 | 77 |
| 2 | Fleet Street and Ludgate | Fleet Street, Ludgate Hill, New Bridge Street, Farringdon Street | 148 | 49 | 6 | 82 |
| 3 | Cheapside and St Paul's | Cheapside, Cannon Street, Queen Victoria Street, Gresham Street | 171 | 39 | 9 | 76 |
| 4 | Monument and Tower | Eastcheap, Upper and Lower Thames Street, Great Tower Street | 117 | 35 | 11 | 81 |
| 5 | Leadenhall and Aldgate | Leadenhall Street, Gracechurch Street, Fenchurch Street | 116 | 27 | 2 | 65 |
| 6 | Smithfield and Barbican | West Smithfield, Long Lane, Aldersgate Street, Holborn Viaduct | 155 | 29 | 4 | 72 |
| 7 | Moorgate and Finsbury | Moorgate, London Wall, Coleman Street | 101 | 25 | 1 | 68 |
| 8 | Bishopsgate and Houndsditch | Bishopsgate, Houndsditch, Minories, Middlesex Street | 141 | 16 | 1 | 73 |
| 9 | Temple and Chancery Lane | Chancery Lane, Fetter Lane, Middle Temple Lane | 63 | 16 | 7 | 42 |
| 10 | Side streets | Everything else that faces a street | 405 | 86 | 13 | Not counted |

Why this order:

- Bank comes first. It has the most listed buildings, on only 3.2 km of street. Most of it also builds as a small test area in under 25 seconds.
- Fleet Street comes next because it is one long drive with many fronts.
- Areas with many listed buildings on main roads come before areas of modern offices, where the generator already does better.
- The Temple is late because few cars can go there.

### What each building gets

| Level | Which buildings | What I do |
| --- | --- | --- |
| Full | Listed, named or on a main street corner | Floors, bays, window shape, ground floor, top, colour, material and parts, from at least two photos |
| Basic | The rest that face a street | Height, floors, material, colour and ground floor, from one photo |
| 3D model | Landmarks and very ornate fronts, a few per area | A separate list for the user to pick from |

### Evidence

Openly licensed photos look plentiful. I sampled 39 street-facing buildings, and each had at least 7 files on Wikimedia Commons within 50 m, with a median of 68. Some of those will show something else. A building with no usable photo keeps the generated look.

### Size of the work

Each area is one batch of 60 to 170 entries. I could draft two or three areas side by side with subagents, one per area, each in its own worktree. I would check their work and send one batch at a time.

**Decision:** the user approves a street at a time, from one page that shows each building's photo beside its new look. That approves every building on the page except the ones they name. The user sets the `reviewed` flags with one command per street.

### Cornhill first

**Decision:** try Cornhill now with today's options. It has 26 buildings, 15 of them listed. It shows the real time per building, whether the review page works and which options are missing most. The fronts will need a second pass once options 1 to 5 exist.
