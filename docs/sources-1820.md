# 1820: Moldavia

Which ocol and which ținut each village of Moldavia west of the Prut was in, from the fiscal census of 1820. Three ținuturi are missing.

## The source

Corneliu Istrati (ed.), *Catagrafia fiscală a Moldovei din anul 1820*, Iași, Editura Universității „Alexandru Ioan Cuza”, 2011
([scan](https://archive.org/details/istrati-corneliu-catagrafia-fiscala-a-moldovei-din-anul-1820_202602), in one item with the edition of the
[census of 1831–1832](sources-1832.md)). It prints the registers of the Treasury of Moldavia, one for each ținut.

It is a modern book. Only facts were taken from it: which village was in which ocol and ținut, and the village's name. Its text, its scan
and its figures are not in this repository, nor are the owners and the taxpayers that the registers name.

- **What is missing.** The archives have no register for Tecuci, Covurlui and Tutova. Their places are gaps in 1820, not places outside Moldavia.
- **The date.** Two registers name March 1820. The claims hold for that year only.
- **Towns** are registers of their own, outside the ocoale, so they have a ținut and no ocol.
- **Herța** had no ocoale, as in 1832.
- **Putna** has two registers with the same villages; the first is used.
- **Names of units** have the ids of 1832. Three ocoale are spelled in another way in 1820 (de Mijloc in Roman, Biliești in Putna, Miletinul in
  Hârlău) and are shown as in 1832.

## How it was read

1. The registers number the villages of each ocol. A program found the numbers and the names in the text of the scan, and the gaps in the
   numbering were filled by looking at the pages.
2. The book's index of places was used as a second reading. The names without a close second reading were compared with the page image by eye.
3. An entry with two villages became two rows with one number.
4. Left out: 54 entries that are groups of people and no place, or an *odaie* named only after a person; and the unnumbered *odăi* of
   estates and persons in Hârlău.

## How it was matched

First with the list of 1832: the same name in the same ținut is the same place. Then by name and distance, as for
[1832](sources-1832.md). The names that this did not find were compared by eye with the places near by.

| `match` | Places | Meaning |
|---|---|---|
| name | 995 | the same name, with or without the article |
| spelling | 143 | a spelling of the time (Bilieștii, Biliești; Târzâia, Tîrzia) |
| part | 37 | a part named after its owner or its place: Pleșăștii Hermeziului and Pleșăștii Sineascăi are Pleșești |
| without its kind | 25 | Slobozia Bou, Bou; Târgușorul Moinești, Moinești |
| longer name | 8 | Cornii Unguri; Teșcurenii lui Timuș |
| dictionary | 6 | another name, by the dictionary of 1898–1902, as for 1832 |
| other name | 1 | Bunești, today Șes |
| 1832 | 65 | `today` is a place that only the census of 1832 has, in the same ocol, so both lists show one place |
| several | 3 | no `today`: which of several places is not clear |
| taken | 9 | no `today`: another village of the census is that place |
| far | 4 | no `today`: the only place of this name is too far away |
| other state | 2 | no `today`: Novosulița of Herța, and Zagarancea; the places of these names lie across the Prut |
| (empty) | 75 | no `today`: not found |

Of the places of today or of 1904 that both censuses have, about 1100 were in the same ocol in 1820 and in 1832, and 13 were not: for example Orțăști went
from Neamț to Suceava, and Iacobeni from Hârlău to Iași. **The matches have not been checked one by one.**

To add a place, fill in `today` in `builders/tables/catagrafie_1820.csv`; once this is published, its old id must also go into
`builders/tables/moved.csv`.
