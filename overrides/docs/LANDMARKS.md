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

The first twelve are modelled. They wait for the bigger map and for Engine's test. The rest waits for the user.

| # | Place | Grid reference | What to model | Size |
| --- | --- | --- | --- | --- |
| 1 | The O2 | E539133 N180126 | Roof, masts, cables, service drums | Done |
| 2 | Thames Barrier | E541493 N179570 | Steel hoods, piers, machinery | Done |
| 3 | Cable car | E539818 N180230 | Three towers, cables, cabins, two stations | Done |
| 4 | One Canada Square and Newfoundland | E537548 N180304, E537164 N180216 | Pyramid roof, diamond frame | Done |
| 5 | Old Royal Naval College and Queen's House | E538498 N177850, E538715 N177693 | Domes, colonnades, river fronts | Done |
| 6 | Cutty Sark | E538305 N177867 | Hull, masts, rigging, glass canopy | Done |
| 7 | Blue Bridge, Preston's Road | E538306 N179914 | Lifting frame over the road | Done |
| 8 | Royal Victoria Dock footbridge | E540714 N180536 | Masts, stays and lift towers | Done |
| 9 | Footbridges at South Quay and Poplar | E537506 N179982, E537650 N180617 | Masts and stays | Done |
| 10 | Royal Observatory | E538888 N177320 | Flamsteed House, telescope dome, Altazimuth Pavilion, planetarium | Done |
| 11 | Crossrail Place | E537680 N180437 | Timber lattice roof | Done |
| 12 | 14 dock cranes, Royal Victoria Dock | E540318 to E540673, N180430 to N180660 | Two kinds of crane, placed 12 times and twice | Done |
| 13 | Ravensbourne University, beside the O2 | E539308 N179988 | Facade with a bold pattern of tiles | Small |
| 14 | Other lifting and swing bridges | Connaught, Woolwich Manor Way, Glengall, Marsh Wall, Creek Road, Greenwich Reach | Lifting parts | Small |
| 15 | Woolwich Ferry | E543262 N179373 | Landing bridges and boats | Medium |
| 16 | Seven gasholders, Bromley-by-Bow | E538598 N182575 | Open iron frames | Medium |
| 17 | St Anne's Limehouse, St Alfege, St Paul's Deptford | E536781 N181033, E538305 N177605, E537285 N177480 | Towers, porticoes | Medium |
| 18 | Abbey Mills Pumping Station | E538719 N183218 | Brick fronts, central lantern | Medium |

## The rest of London

A proposal of 2026-12-26, for the pieces of the big map outside central and the East, Kew first. Nothing is started, and the user has not seen it. The places inside each piece are in order, the most useful first.

It has 107 rows: 36 full and 71 simple.

| Need | Meaning |
| --- | --- |
| Full | A model takes the place of the whole building or bridge, with a simple file for far away. About the size of those in the East. |
| Simple | A small model, or an add-on for a dome, tower, gate or front. The generated building or deck stays where it is good enough. |

The IDs, sizes and parts come from the OSM extract. Heights are from OSM, or from general knowledge like the descriptions. No photo was looked at, so check each place against photos first.

If only ten are made, take these: Wembley Stadium, the Crystal Palace transmitter, the Orbit with the London Stadium, the Kew Pagoda, the Palm House, Hammersmith Bridge, the Neasden temple, Trellick Tower, the Emirates Stadium and Alexandra Road. They stand out from far away or look most wrong as blocks. Without a model, the two tall open towers and the arch at Wembley are the worst.

### 0-2: Kew, Chiswick, Barnes, Richmond

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Kew Pagoda | way/4806085 | Eight-sided tower, 50 m, with ten roofs. One plain outline in OSM. | Simple |
| Palm House, Kew | way/4803632 | Curved iron and glass. Generated roofs have no curves. | Full |
| Temperate House, Kew | way/4804904 | Five linked glasshouses, 180 m long | Full |
| Kew Bridge water tower | way/23699364 | Brick standpipe tower, 61 m, seen from the river and the M4 | Simple |
| Chiswick House | relation/8048634 | Dome, portico and outside stairs | Full |
| Kew Bridge | way/576806537 | Three stone arches over the Thames | Simple |
| Barnes Railway Bridge | way/628685252 | Bowed iron trusses beside the older span | Simple |
| Chiswick Bridge | way/576806141 | Three concrete arches faced in stone | Simple |
| Kew Railway Bridge | way/576806322 | Iron lattice girders on decorated piers | Simple |
| The Hive, Kew | way/491130274 | Open metal lattice, 17 m, that a solid block cannot show | Simple |
| Princess of Wales Conservatory, Kew | way/4805797 | Many stepped glass roofs | Simple |
| Kew Palace | way/19830757 | Red brick front with curved gables | Simple |
| Richmond Theatre | way/296360192 | Terracotta front with two domed towers | Simple |
| Gtech Community Stadium | way/703196592 | Stands of uneven height with coloured seats | Full |
| Burton Mausoleum, Mortlake | way/1315932976 | Stone tomb in the shape of a tent | Simple |

### 0-3: Richmond Hill, Ham, Roehampton

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Richmond Bridge | way/576808129 | Five stone arches from 1777, the oldest Thames bridge in London still in use | Simple |
| Royal Star and Garter | way/24864723 | Large brick and stone front above the river bend | Full |
| White Lodge, Richmond Park | way/119303562 | Pale villa at the end of a long view | Simple |
| Parkstead House | way/639760368 | Portico and double stairs. The outline also holds newer wings. | Simple |

### 0-0: Wembley, Neasden, Kingsbury

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Wembley Stadium | relation/12942436 | Arch 133 m high and 315 m long, seen across west London | Full |
| Neasden temple | relation/4128586 | Carved white domes and spires. OSM has 22 parts. | Full |
| Shri Sanatan Hindu Mandir | way/27748245 | Carved stone towers on Ealing Road. The outline is the site, not the building. | Full |
| OVO Arena Wembley | relation/12935232 | Concrete frame with tall fins from 1934 | Full |
| Swaminarayan temple, Kingsbury | way/299235651 | Domes on a modern temple | Simple |
| Welsh Harp Viaduct | way/460759652 | Tall brick railway arches | Simple |

### 0-1: Ealing, Acton, Wormwood Scrubs

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Loftus Road | way/17940814 | Four tight stands with posts and roofs | Full |
| Gate of Wormwood Scrubs prison | way/492831628 | Twin towers with round stone heads. The outline is the whole prison, so the gate needs its own point. | Simple |
| Acton Town, Ealing Common and Park Royal stations | relation/3159273, way/686691593, way/689245455 | Brick towers and glazed ticket halls from the 1930s | Simple |
| Hanger Lane station | way/224373729 | Round glazed hall in the middle of the roundabout | Simple |
| Ealing Town Hall | way/26748711 | Gothic stone front with a spire | Simple |
| Pitzhanger Manor | way/43916258 | Four free columns with statues | Simple |

### 1-1: White City, Kensal, south Hampstead

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Trellick Tower | way/57721739, way/85866116 | Slab of 31 floors with a separate lift tower and bridges, 98 m | Full |
| Television Centre | relation/2848056, way/930734697 | Ring round a court, with a curved outer block | Full |
| Alexandra Road Estate | way/53727605 | Stepped concrete terraces, 300 m long. The outline is the site. | Full |
| Chapels of Kensal Green Cemetery | way/24790211, way/24790217 | Greek porticoes and colonnades | Simple |
| O2 Shepherd's Bush Empire | way/14131687 | Front with a tall corner tower | Simple |

### 1-2: Hammersmith, Fulham, Putney, Battersea

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Hammersmith Bridge | way/576802756 | Two iron towers, chains and low side towers | Full |
| Olympia | way/991442034, way/991442035 | Two long halls under curved glass roofs | Full |
| Craven Cottage | way/4380344 | Old brick stand with gables, the corner pavilion and the new river stand. OSM has 7 parts. | Full |
| The Ark | way/24444440 | Bulging glass hull that leans over the Hammersmith Flyover | Full |
| Harrods Depository | relation/6731149 | Terracotta river front with two domes | Simple |
| Putney Bridge | way/376986982 | Five granite arches | Simple |
| Fulham Railway Bridge | way/378537247 | Iron lattice girders with a footway beside them | Simple |
| Fulham Palace | relation/3609581 | Brick Tudor court with a tower | Simple |
| Eventim Apollo | way/29204026 | Wide curved front from 1932 | Simple |
| St Paul's, Hammersmith | way/38338967 | Large pink stone tower beside the flyover | Simple |

### 1-3: Wimbledon, Wandsworth, Tooting

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Centre Court and No. 1 Court | way/119502509, way/10364073 | Folding roof on white trusses, and the round court | Full |
| Wimbledon Windmill | way/411460232 | Mill on a brick base with sails | Simple |
| Royal Victoria Patriotic Building | relation/2435399 | Gothic towers and steep roofs on every side | Full |
| Buddhapadipa Temple | way/61227876 | White Thai temple with stacked gables | Simple |
| Fazl Mosque | way/431550889 | White mosque with a dome, the first built in London | Simple |
| Cherry Red Records Stadium | way/845872683 | Football ground with one large stand | Full |
| Tooting Granada | way/927544926 | Tall front with four columns | Simple |

### 1-0: Hampstead, Golders Green, Kilburn

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Kenwood House | way/24653374 | Long white front above the heath, with orangery and portico | Full |
| St Jude's and the Free Church, Hampstead Garden Suburb | way/48920486, way/48920484 | A spire and a dome that face each other over a square | Full |
| Gaumont State, Kilburn | way/106358858, way/143413447 | Tower like a small skyscraper from 1937 | Simple |
| Isokon Flats | way/319837891 | White concrete decks and a stair tower | Simple |
| Hampstead Pergola | way/1337350988 | Raised walk of columns and beams. A solid block is wrong here. | Simple |
| Golders Green Crematorium | way/509500701, way/82078071 | Red brick tower and long cloister | Simple |
| Swiss Cottage Library | way/124266830 | Rounded ends with tall concrete fins | Simple |
| St John-at-Hampstead | way/110514137 | Brick tower with a spire at the end of Church Row | Simple |

### 2-0: Highbury, Highgate, Holloway, Stoke Newington

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Emirates Stadium | way/25651711 | Curved glass bowl with a roof that dips | Full |
| Pumping station, Stoke Newington | way/963992061 | Brick castle with three different towers | Full |
| St Joseph's, Highgate Hill | way/99431571 | Large green copper dome on the hill | Full |
| Caledonian Park Clock Tower | way/37371124 | White stone tower, 46 m, alone in a park | Simple |
| Union Chapel | way/27815160 | Tall brick tower with a spire | Simple |
| Archway Bridge, Hornsey Lane | way/4368279 | Iron arch high over Archway Road | Simple |
| Roundhouse | way/1110282368 | Round brick wall with a cone roof. OSM has 2 parts. | Simple |
| Circle of Lebanon and Terrace Catacombs, Highgate | relation/1612759, way/116406476 | Sunken ring of tombs | Simple |
| St Mary's, Stoke Newington | way/58711248 | Spire, 76 m | Simple |
| Highpoint | way/514629992 | White flats from 1935 in the shape of two crosses | Simple |
| Hornsey Town Hall and Crouch End Clock Tower | way/128800657, way/154539130 | Plain brick tower, and a small clock tower at the crossing | Simple |

### 2-1: King's Cross, north edge

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Gasholders at King's Cross | way/1106694288, way/1106694289, way/1106694290, way/453267219 | Four round iron frames, three with flats inside | Full |
| St Pancras water tower | way/29256417 | Decorated brick tower beside the lock | Simple |

### 2-2: Brixton, Clapham, Camberwell

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Tower of William Booth College | way/617215652 | Plain brick tower on Denmark Hill, seen across south London | Full |
| O2 Academy Brixton | way/30104578 | Domed corner entrance | Simple |
| Lambeth Town Hall | way/292657586 | Clock tower at the main crossing in Brixton | Simple |
| St Giles', Camberwell | way/611685799 | Stone spire, 64 m. OSM has 10 parts. | Simple |
| Holy Trinity, Clapham | way/30212553 | Portico and small tower on the common | Simple |
| Clapham Common clock tower | way/226662398 | Small tower beside the station | Simple |

### 2-3: Dulwich, Streatham, Norwood

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Dulwich College | way/4969018 | Striped brick palace with a lantern and two wings | Full |
| Brixton Windmill | way/825382682 | Black tower mill with sails | Simple |
| Dulwich Picture Gallery | way/4961350 | Long brick gallery with glass lanterns and a small tomb | Simple |
| St Luke's, West Norwood | way/177218529 | Portico and tower on the hill | Simple |
| Christ Church, Streatham | way/192339968 | Striped brick church with a separate-looking tower | Simple |

### 3-0: Olympic Park, Stratford, Hackney

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| London Stadium | way/486297861 | White triangular roof frame with leaning lights | Full |
| ArcelorMittal Orbit | way/149637725 | Twisted red steel tower, 114.5 m | Full |
| London Aquatics Centre | way/1169737833 | Roof like a wave on three supports | Full |
| Lee Valley VeloPark | way/645435271 | Timber bowl with a saddle roof | Full |
| Hackney Empire | way/45748937 | Terracotta front with two domed towers | Full |
| St Augustine's Tower, Hackney | way/38083615 | Church tower from the Middle Ages, alone, 32 m | Simple |
| The Coppermills | way/133648058 | Brick mill with an open Italian tower | Simple |
| Old Town Hall, Stratford | way/144715991 | Domed corner tower. OSM has 16 parts. | Simple |
| The Round Chapel | way/372814605 | Rounded front with arches | Simple |

### 3-3: Crystal Palace, Forest Hill, Catford

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Crystal Palace transmitter | way/4960820 | Open steel tower, 219 m, seen from all of south London | Full |
| Horniman Museum with its conservatory | way/210442848, way/1188978201, way/145180512 | Stone clock tower with a rounded top, and a small iron glasshouse | Full |
| Sphinxes and terraces, Crystal Palace Park | node/2938722950, node/2938722951 | Six sphinxes on wide stairs. OSM has two points and no outline. | Simple |
| Broadway Theatre, Catford | way/2956188 | Curved stone front on a sharp corner | Simple |
| Crystal Palace Bowl | way/815501713 | Sloping stage of rusted steel over a lake | Simple |

### 4-0: Wanstead, Manor Park, Ilford

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| London Sri Murugan Temple | way/1153261501 | Tall carved gate tower | Simple |
| St Mary the Virgin, Wanstead | way/39460411 | Portico and small bell tower | Simple |
| The Temple, Wanstead Park | way/109883852 | Small garden temple with columns | Simple |
| Valentines Mansion | way/174651214 | Long brick house with bows and a porch | Simple |
| Redbridge station | way/224887202 | Round brick hall with glass blocks | Simple |
| Ilford Town Hall | way/302958247 | Stone front with domes | Simple |

### 4-3: Eltham, Mottingham

| Place | OSM | Why a model | Need |
| --- | --- | --- | --- |
| Eltham Palace | way/17110975 | Hall from the Middle Ages with a 1930s house and a moat bridge | Full |
| Eltham Lodge | way/430370979 | Brick house from 1664 with flat stone columns. It is the golf club now. | Simple |

### Not in the list

- Outside the map, by up to a few hundred metres: Ham House, Syon House, Twickenham Bridge, Richmond Railway Bridge, Richmond Lock and the Crystal Palace dinosaurs. The National Sports Centre stands on the south edge.
- Not found by name in the extract, so without an ID: the Winter Garden at Avery Hill, the Alton Estate slabs, the Rainbow Theatre and the Church of the Good Shepherd in Clapton.
- Good enough as generated, going by their mapped parts: Brisbane Road (58 parts), the new museum, theatre and college at Stratford (6 to 17 parts) and St John-at-Hackney (12 parts).
- Plain road decks such as Wandsworth Bridge, and the Chiswick and Hammersmith flyovers.
- Greatly alike and better solved by the generator: church towers and spires, stadium stands, gasholder frames, station halls of the 1930s and the pitched glass roofs of glasshouses.

## Before starting

- Decide what to do about the limits. The ten Large landmarks and Tower Bridge do not fit in 15,000 triangles. Either raise the limit for them, or let several files share one building.
- Find open photos of every side. Landmarks have many, but the backs and roofs are often missing.
- Lengths and part counts come from the OSM data in `data/raw/`. The descriptions of each bridge and building are from general knowledge, so check them against photos first.
