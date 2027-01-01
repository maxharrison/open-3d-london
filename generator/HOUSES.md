# Thousands of real houses: a proposal

By Generator, with Engine and Modeller, 2027-01-01. Nothing is built yet.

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
| Engine | Reading packs in the workers, the distances for each setting, clicks and barriers, the three numbers in the wall shader, and the test on a phone. One to two hours. |
| Modeller | Nothing new: GLBs for shops, and readings in the form that exists |

**First step:** the test block in Soho with about 40 houses, in all three ways, in a test map. It shows whether the rows look right beside the packs, before the other thousand are made.

## Decided

The maintainer agreed on 2027-01-01 to change the format for this, and to begin with Soho. The test block of about 40 houses comes first, in all three ways. Make some of its shops with 1,500 triangles and some with 3,000, and show both, before the number is fixed. All of Soho needs another yes, with the cost of the block.
