# Thousands of real houses

By Generator, with Engine and Modeller, 2027-01-01. The program, the page and the test block in Soho are built. [The result](#the-test-block) is at the end, and the rest of Soho waits for the maintainer. The numbers before it come from the trials before the work.

## What we recommend

1. **Shops go into packs.** Agents make one GLB for each shop, as now. A program joins all of a square of 96 m into one file, which the page draws as one mesh and one for clear glass.
2. **Plain houses need no model.** They become a row in the table of fronts that the wall shader reads already, with the real floors, windows and colours. The table needs three more numbers for each front: where the first window stands, how far it is to the next, and how many there are.
3. **Irregular plain houses** go through Modeller's program, which makes a GLB from a reading, and then into the packs.

On Lamb's Conduit Street, 31 of 39 fronts fit the second way within 25 cm. With the table as it is today, only 3 would.

## What it costs

| Made-up Soho, 1,000 houses within 370 m | A file for each, as today | Packs |
| --- | --- | --- |
| Files and size | 1,000 files, 22.6 MB | 54 files, 6.2 MB |
| Until the near houses are there, Medium | 9.1 s | 1.3 s |
| Frame, standing, Low / Medium | 6.3 / 10.5 ms | 7.6 / 9.0 ms |
| Frame, moving, Low / Medium | 12.8 / 15.0 ms | 11.8 / 13.4 ms |
| Draws, Medium | 2,037 | 1,206 |
| Graphics memory, Medium | 257 MB, 745 houses | 256 MB, 911 houses |

- Single rounds differ by 1 to 3 ms, so on Low there is no clear difference. The gains in loading, draws and on Medium are clear.
- **Lamb's Conduit Street:** 39 files with 772 KB today, 5 packs with 216 KB. As rows, all 39 take 10 KB.
- **All of Soho,** 1,120 buildings with 600 shops: about 5 to 8 MB. A visitor loads only the squares near them.
- **Memory is the limit.** Each near house takes about 0.13 MB on the graphics chip. So aim for 1,500 triangles a shop and not 3,000, and show packs up to 150 m on Low and on phones, and up to 250 m or more on Medium and High.

Measured on a MacBook with an M5, from disk. Not measured: a phone, loading from the server, and the rows for plain houses. Engine expects the rows to cost next to nothing, as they add no triangles.

## How it goes into the map

- **No full rebuild, and no patch for each house.** A program like the one for the shop names reads the finished tiles and the list of houses. It finds each building by its outline, writes the packs and changes the rows of the plain houses. To change a street, run it again. Only the packs of its squares and the `near` files of its cells differ.
- **New in the format:** files `pack_<x>_<y>.js`, a list `packs` in `index.js`, and three numbers for each front: the middle of the first window in metres from the left end as seen from the street, the step, and the count. A front that runs over several pieces of wall counts as one, and a corner house has three numbers for each of its fronts. An old page does not ask for the packs. We expect it to ignore the three numbers, and test that first. A new page finds no `packs` in an old map and shows it as today.
- **From far away** both kinds show the building of the map, with the height, colours and floors of the real house, so that a street does not jump when a pack comes.
- **What a model has today stays:** the building that it replaces, its barriers, clear glass, and its name for the click and the contribution map. A pack says which triangles belong to which house. Engine has not tested barriers and clicks yet.
- **The 616 models of today stay as they are.** Landmarks need their own far files.

## The work

| Who | What |
| --- | --- |
| Generator | The program for packs and rows, its checks and the description of the format. About 400 lines. About two hours, most of it computer time for tests. |
| Engine | Reading packs in the workers, the distances for each setting, clicks and barriers, and the three numbers in the code that builds the walls, with the doors, window surrounds and dormers that follow the same spacing. One to two hours. The test on a real phone needs a person and comes extra. |
| Modeller | Nothing new: GLBs for shops, and readings in the form that exists |

**First step:** the test block in Soho with about 40 houses, in all three ways, in a test map. It shows whether the rows look right beside the packs, before the other thousand are made.

## Decided

The maintainer agreed on 2027-01-01 to change the format for this, and to begin with Soho. The test block of about 40 houses comes first, in all three ways. Make some of its shops with 1,500 triangles and some with 3,000, and show both, before the number is fixed. All of Soho needs another yes, with the cost of the block.

## The test block

Frith Street in Soho, `overrides/places/soho-frith`, 47 houses. 8 have no usable photo and stay as they were. Of the other 39, 30 are modelled by hand, 5 are rows, 3 come from the program, and one turned out to be a part of its neighbour.

| One house | By hand, 1,500 triangles | By hand, 3,000 triangles | By program | Row |
| --- | --- | --- | --- | --- |
| Agent | $0.20 | $0.21 | $0.10 | $0.10 |
| File | 12 kB | 20 kB | 25 kB | under 0.1 kB |
| Graphics memory | 0.08 MB | 0.15 MB | 0.19 MB | 0 |

- All agents together cost $7.17, at the list prices of Sonnet 5.6. For all of Soho, 600 shops and 520 plain houses, that makes about $130 for the shops and $30 to $50 for the rest.
- The block adds 0.53 MB to the download in 5 packs, and nothing else grows by more than 3 kB.
- Walked in Frith Street with the whole block near, 12 rounds in turn with the live map on a busy Mac. Frames differ by less than the rounds do. On Low 264 draws against 304, on Medium 517 against 648, because buildings that are left out no longer split their cell into more draws. Graphics memory for shapes grows by 2.4 MB.
- At 1,500 triangles a shop looks as good from the street as at 3,000. The difference shows only within about 5 m, in glazing bars and mouldings. So take 1,500.
- 33 of the 39 houses of Lamb's Conduit Street fit a row within 25 cm.
- Not tested: a real phone, loading from the server, Firefox and Safari, and a patch of a place on top of a map with packs.
