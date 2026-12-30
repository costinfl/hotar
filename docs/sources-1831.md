# 1831: Wallachia

Which plasă or plai and which county each village of Wallachia was in, from the census of 1831 (*Obșteasca catagrafie*).

## The source

I. Donat, I. Pătroiu, D. Ciobotea, *Catagrafia obștească a Țării Românești din 1831*, Craiova, 1999
([scan](https://archive.org/details/catagrafia-tarii-romanesti-din-1831)). The originals burned in 1944, except those of Dolj; the
editors rebuilt the tables from files in the state archives. So this is a modern reconstruction, not the census itself.

It is a modern book. Only facts were taken from it: which village was in which plasă and county, and the village's name. Its text, its
tables, its scan and its figures are not in this repository.

- **The date.** The book says 1831 and gives no day. The claims hold for the whole year, like those of the communes of 1904.
  Plăși were regrouped at about that time: Sălciile was in plasa Jilava, and a local source moves it to plasa Câmpu in autumn 1831.
- **Not in it.** The book's tables are of villages, so towns are mostly missing. There were no communes before 1864.
- **Names of units** are as printed. Two counties have another name in the other files, and both are given: Saac is Săcuieni, Slam Râmnic
  is Râmnicu Sărat.
- **160 or 161.** The editors count 161 plăși and plaiuri. The tables have 160; Brăila has only one.

## How it was read

1. The tables were found on the straightened page images, and each cell was read with a Romanian model (`trial/1831/cells.py`).
2. The scan's own text layer was used as a second reading, and the name of the estate, often the same, as a third.
3. The rows were checked against the printed numbering and, for the counties that have one, the table of totals per plasă.
4. About 700 names were compared with the page image by eye: those with a word that no other source has, and those that differ
   from today's name and were read in two ways.
5. On 2026-12-29 the end of every plasă was compared with the page image, while Ocina's table of the holders was checked (by Claude, not by a
   person). Two rows were missing: Vulpeni, no. 8 of Oltețul de Sus, and Găița și Pietroiu de Jos, no. 18 of Stelnica. 19 other names were
   corrected; most lacked the mark of a letter. Pietroiu de Jos has no match: the Pietroiu that is known is no. 3 of the same plasă.

## How it was matched

By name, among the villages of today and the settlements of 1904, at a plausible distance from the other villages of the plasă:

| `match` | Villages | Meaning |
|---|---|---|
| name | 2129 | the same name |
| spelling | 422 | a spelling of the time (Vârbicioara, Verbicioara) or an ending (Calafatu, Calafat) |
| part | 191 | a half or a repeated name: Murta de Jos and Murta de Sus are Murta |
| nearest | 61 | two places of this name are near, this one is nearer |
| without its kind | 14 | Cătunul Surlari, Surlari |
| longer name | 10 | Galicea, Galicea Mare |
| several | 64 | no `today`: which of several places is not clear |
| far | 40 | no `today`: the only place of this name is too far away |
| other state | 3 | no `today`: the only place of this name was in Moldavia or Dobrogea |
| taken | 35 | no `today`: another village of the census is that place |
| (empty) | 659 | no `today`: not found |

The matches were checked against the counties of 1904: nearly all are in the same county or in one that is known to have taken over that
part. A random sample of 40 was looked through and none looked wrong. **They have not been checked one by one.**

Hamlets named after another village (*Adunații ot X*, *Osebiții ot X*, *Sârbii ot X*: people from X, or gathered at it) are not matched to X.
Most of the villages without a match are such hamlets, or estates' villages in Ilfov, Râmnicu Sărat and Brăila that moved, merged or
changed their name. They are shown without a point on the map. To add one, fill in `today` in `builders/tables/catagrafie_1831.csv`; once
this is published, its old id must also go into `builders/tables/moved.csv`.

Estates, owners, tenure and families are in the same tables. They are not Hotar's subject and are left out.
