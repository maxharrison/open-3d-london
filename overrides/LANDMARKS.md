# Bridges and landmarks worth modelling

The Thames bridges and the palace area are modelled. The user paused the rest on 2026-12-23. The order is a proposal: the best known and most visible first, then those the generator gets most wrong.

| Need | Meaning |
| --- | --- |
| Deck | The generated deck, piers and parapets are enough. No model. |
| Add-on | The generated deck or building stays, and a model adds the parts people know it by. |
| Full model | A model replaces the generated building. |

| Size | Meaning |
| --- | --- |
| Small | Well inside one file |
| Medium | About one full file of 15,000 triangles and 300 KB |
| Large | Several files, or a higher limit |

The sizes are estimates, judged from the Cornhill, City of London Club and Broadgate models.

## Bridges

Every bridge keeps its generated deck, because that is what cars drive on. The add-ons wait for two things: Generator's new bridge decks, and a field for the deck level in [the model format](MODELS.md).

| # | Bridge | Length | Need | What to model | Size |
| --- | --- | --- | --- | --- | --- |
| 1 | Tower Bridge | 321 m | Add-on | Two stone towers, high walkways, side chains, end towers, river piers | Large |
| 2 | Westminster Bridge | 249 m | Add-on | Iron arches, green parapets, lamps | Medium |
| 3 | Albert Bridge | 240 m | Add-on | Four pairs of iron towers, stays and cables, toll booths | Medium |
| 4 | Millennium Bridge | 327 m | Add-on | Y-shaped piers, low side cables, slim deck edge | Small |
| 5 | Hungerford and Golden Jubilee Bridges | 347 m | Add-on | Railway trusses, white leaning masts and stays on both footbridges | Medium |
| 6 | Blackfriars Bridge | 295 m | Add-on | Iron arches, red granite columns on the piers | Medium |
| 7 | Holborn Viaduct | 134 m | Add-on | Iron arches over Farringdon Street, statues, corner pavilions | Medium |
| 8 | Lambeth Bridge | 238 m | Add-on | Steel arches, red parapets, obelisks at the ends | Small |
| 9 | Vauxhall Bridge | 266 m | Add-on | Steel arches, bronze statues on the piers | Small |
| 10 | Southwark Bridge | 245 m | Add-on | Steel arches, stone pier turrets | Small |
| 11 | Chelsea Bridge | 232 m | Add-on | Four steel towers, main cables, hangers | Small |
| 12 | Battersea Bridge | 240 m | Add-on | Iron arches, decorated parapets | Small |
| 13 | Blackfriars Railway Bridge | 299 m | Add-on | Arches, the station roof, the old red columns beside it | Medium |
| 14 | Waterloo Bridge | 435 m | Add-on | Shallow curved undersides. The deck and parapets need nothing. | Small |
| 15 | Serpentine Bridge | 106 m | Add-on | Stone arches and balustrades | Small |
| 16 | Cannon Street Railway Bridge | 236 m | Add-on | Thick round piers. The two station towers are a separate building model. | Small |
| 17 | London Bridge | not measured | Deck | Plain concrete beams | None |
| 18 | Grosvenor Bridge | 253 m | Deck | Railway only. Arches later if wanted. | None |
| 19 | Westway, Marylebone Flyover and Bricklayers Arms Flyover | not measured | Deck | Plain concrete | None |
| 20 | Barbican highwalks, canal, park, dock and railway bridges | not measured | Deck | Judge each one after the decks are in | None |

The OSM structure tags are wrong for some of these. Westminster and Chelsea bridges are tagged `beam`, but one has arches and the other hangs from cables. Generator needs to know this if its new code reads `bridge:structure`.

## Landmarks

"Parts" is the number of `building:part` shapes in OSM inside the outline. With none, the generator can only draw a plain block, so a model gains the most there.

| # | Landmark | Parts | Need | What to model | Size |
| --- | --- | --- | --- | --- | --- |
| 1 | Elizabeth Tower (Big Ben) | 82 | Full model | Clock faces, belfry, spire | Medium |
| 2 | Palace of Westminster | 365 | Full model | River front, Victoria Tower, pinnacles | Large |
| 3 | St Paul's Cathedral | 111 | Full model | Dome, columns, west towers and portico | Large |
| 4 | London Eye | 301 | Full model | Thin rim, spokes, capsules, legs | Medium |
| 5 | Buckingham Palace | 19 | Add-on | East front, balcony, railings | Medium |
| 6 | Royal Exchange | 0 | Full model | Portico, carved pediment, clock tower | Medium |
| 7 | Mansion House | 0 | Full model | Portico, side fronts | Medium |
| 8 | Bank of England | 36 | Add-on | Columned outer wall, Threadneedle Street portico | Medium |
| 9 | 30 St Mary Axe (the Gherkin) | 6 | Full model | Curved body, diamond frame, spiral of dark glass | Medium |
| 10 | Lloyd's of London | 9 | Full model | Outside pipes, stair towers, cranes, atrium roof | Large |
| 11 | The Shard | 11 | Add-on | Split glass top, gaps between the faces | Small |
| 12 | Tower of London | 114 | Full model | White Tower first, then the outer walls | Large |
| 13 | Westminster Abbey | 331 | Full model | West towers, buttresses, rose window | Large |
| 14 | Nelson's Column | 8 | Full model | Fluted column, statue, lions | Small |
| 15 | St Pancras hotel and station | 3 | Full model | Brick front, clock tower, arched train shed | Large |
| 16 | Royal Albert Hall | 11 | Full model | Curved brick front, frieze, dome | Medium |
| 17 | Natural History Museum | 0 | Full model | Twin towers, striped stone front | Large |
| 18 | St Martin-in-the-Fields | 0 | Full model | Portico and spire | Medium |
| 19 | Battersea Power Station | 12 | Add-on | Four chimneys, brick towers | Medium |
| 20 | The Leadenhall Building and 22 Bishopsgate | 8 and 6 | Add-on | Leadenhall's outside frame, then facade lines on both | Small |
| 21 | BT Tower | 7 | Add-on | Open decks and dishes | Small |
| 22 | Marble Arch, Wellington Arch and Temple Bar | 0, 0 and 3 | Full model | One small model each. The arches must stay open. | Small |
| 23 | Admiralty Arch | 11 | Full model | Curved front. Its three arches must stay open for the road. | Medium |
| 24 | The Monument | 13 | Add-on | Fluted column, viewing cage, gilded urn | Small |
| 25 | Somerset House | 0 | Full model | River front and courtyard | Large |
| 26 | Harrods | 1 | Full model | Terracotta front, dome | Large |
| 27 | Victoria and Albert Museum | 0 | Full model | Cromwell Road front, central tower | Large |
| 28 | The Cenotaph, Albert Memorial and Victoria Memorial | 0 | Full model | One small model each. The first two have no building outline, which the format does not cover. | Small |
| 29 | Royal Courts of Justice | 156 | Add-on | Strand front, turrets | Medium |
| 30 | Christ Church Spitalfields | 1 | Full model | Portico and spire | Medium |

Others to judge after these are Southwark Cathedral, Westminster Cathedral, the British Museum, Tate Modern, the National Theatre, Shakespeare's Globe, HMS Belfast, Leadenhall Market, Smithfield Market, King's Cross and the City churches.

## The East

The first seven are modelled. They wait for the bigger map and for the survey of the ground. 8 to 12 are in work, and the rest waits for the user.

| # | Place | Grid reference | What to model | Size |
| --- | --- | --- | --- | --- |
| 1 | The O2 | E539133 N180126 | Roof, masts, cables, service drums | Done |
| 2 | Thames Barrier | E541493 N179570 | Steel hoods, piers, machinery | Done |
| 3 | Cable car | E539818 N180230 | Three towers, cables, cabins, two stations | Done |
| 4 | One Canada Square and Newfoundland | E537548 N180304, E537164 N180216 | Pyramid roof, diamond frame | Done |
| 5 | Old Royal Naval College and Queen's House | E538498 N177850, E538715 N177693 | Domes, colonnades, river fronts | Done |
| 6 | Cutty Sark | E538305 N177867 | Hull, masts, rigging, glass canopy | Done |
| 7 | Blue Bridge, Preston's Road | E538306 N179914 | Lifting frame over the road | Done |
| 8 | Royal Victoria Dock footbridge | E540714 N180536 | Masts, stays and lift towers | Medium |
| 9 | Footbridges at South Quay and Poplar | E537506 N179982, E537650 N180617 | Masts and stays | Small |
| 10 | Royal Observatory | E538888 N177320 | Flamsteed House, telescope dome, Altazimuth Pavilion, planetarium | Done |
| 11 | Crossrail Place | E537680 N180437 | Timber lattice roof | Medium |
| 12 | 14 dock cranes, Royal Victoria Dock | E540318 to E540673, N180430 to N180660 | Two kinds of crane, placed 12 times and twice | Done |
| 13 | Ravensbourne University, beside the O2 | E539308 N179988 | Facade with a bold pattern of tiles | Small |
| 14 | Other lifting and swing bridges | Connaught, Woolwich Manor Way, Glengall, Marsh Wall, Creek Road, Greenwich Reach | Lifting parts | Small |
| 15 | Woolwich Ferry | E543262 N179373 | Landing bridges and boats | Medium |
| 16 | Seven gasholders, Bromley-by-Bow | E538598 N182575 | Open iron frames | Medium |
| 17 | St Anne's Limehouse, St Alfege, St Paul's Deptford | E536781 N181033, E538305 N177605, E537285 N177480 | Towers, porticoes | Medium |
| 18 | Abbey Mills Pumping Station | E538719 N183218 | Brick fronts, central lantern | Medium |

## Before starting

- Decide what to do about the limits. The ten Large landmarks and Tower Bridge do not fit in 15,000 triangles. Either raise the limit for them, or let several files share one building.
- Find open photos of every side. Landmarks have many, but the backs and roofs are often missing.
- Lengths and part counts come from the OSM data in `data/raw/`. The descriptions of each bridge and building are from general knowledge, so check them against photos first.
