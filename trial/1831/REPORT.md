# Trial: the 1831 census of Wallachia, Prahova county

**All 18 counties have been read since; the result is in [docs/sources-1831.md](../../docs/sources-1831.md).**

Run on 2026-12-27. Question: can the village tables of 1831 (village, plasă, estate, owner, families, labourers) be
extracted from the scan and matched to Hotar's places?

**Yes.** 144 of the book's 146 villages were read, and 125 of them (87%) matched to a place in Hotar.

Source: I. Donat, I. Pătroiu, D. Ciobotea, *Catagrafia obștească a Țării Românești din 1831*, Craiova, 1999
([scan](https://archive.org/details/catagrafia-tarii-romanesti-din-1831)). It is a modern edition: the originals burned in
1944 except for Dolj, and the editors rebuilt the tables from the state archives (dos. 280/1831 and others). Its text and
tables are not kept in this repository; facts taken from it are cited.

## Reading

| Plasa | Villages | Families: read / printed | Labourers: read / printed |
|---|---|---|---|
| Câmpului | 20 / 20 | 1406 / 1406 | 163 / 237 |
| Filipeștilor | 35 / 35 | 2539 / 2532 | 470 / 470 |
| Prahova | 26 / 27 | 2437 / 2435 | 469 / 464 |
| Râfovului | 23 / 23 | 1216 / 1216 | 166 / 170 |
| Târșor | 20 / 21 | 1398 / 1397 | 225 / 225 |
| Telega | 20 / 20 | 2095 / 2068 | 349 / 121 |

- Two readings are joined: the scan's own text layer (`extract.py`, good at digits, loses whole columns) and a new
  reading of each ruled cell with a Romanian model (`cells.py`, good at names, reads some digits wrongly).
- The printed 121 labourers for Telega are its last village's own figure: the book's total looks wrong, not the reading.
- Six villages have no owner in the reading: some are blank in the book, others still need a look.
- Names of owners are readable but carry small slips (g read as z, ț as t). They need a person's eye before publishing.

## Matching

- 103 by the same name, 22 by a rule (spelling, a leading "Cătunul" or "Slobozia", a village later divided, the estate).
- 9 matches have another village of that name within 45 km and should be checked by hand.
- The 19 not matched are mostly hamlets that merged or changed name.
- None of the matches has been checked by a person.

## The other counties

The text layer alone gives about 3,260 rows for all 18 counties, and 2,379 of them match a place before any page is
read again. The same steps should apply; only Prahova has been read twice.

Sălciile is there: plasa Jilava, Ialomița county, an estate of beizadea Costache Caragea. That agrees with the local source
(Jilava until autumn 1831) and is a second witness for the test case.

## What goes where

- Hotar: village → plasă → county in 1831, about 70 years before its first village-level date.
- The estates app (working name Ocina): estate, owner, tenure, families.

"Prahova" is the county of 1831. Much of today's Prahova was then in Saac (Săcuieni), which is not part of this trial.
