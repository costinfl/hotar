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
| name | 2120 | the same name |
| spelling | 523 | a spelling of the time (Vârbicioara, Verbicioara) or an ending (Calafatu, Calafat) |
| part | 296 | a half or a repeated name: Murta de Jos and Murta de Sus are Murta |
| nearest | 72 | two places of this name are near, this one is nearer |
| dictionary | 24 | another name of the place, by one of the two dictionaries below (Căciulații Banului, Pașcani) |
| without its kind | 21 | Cătunul Surlari, Surlari |
| longer name | 45 | Galicea, Galicea Mare; or the census adds a word (Oltenii de Știubei, Olteni) |
| joined | 2 | later a part of the place, by a dictionary (Giurești, Coșereni) |
| owner | 2 | the census adds the owner (Cațichea Mitropoliei, Cațichea) |
| other name | 12 | another name that the other files give |
| article | 13 | another name of the place, by an article of the Romanian Wikipedia (Slobozia lui Bagdat, Pântecani) |
| article joined | 7 | later a part of the place, by such an article (Ciungul, Dăbuleni) |
| divided | 30 | one village then, two or three today (Fierbinți) |
| several | 20 | no `today`: which of several places is not clear |
| far | 24 | no `today`: the only place of this name is too far away |
| other state | 3 | no `today`: the only place of this name was in Moldavia or Dobrogea |
| taken | 20 | no `today`: another village of the census is that place |
| (empty) | 394 | no `today`: not found |

The matches were checked against the counties of 1904: nearly all are in the same county or in one that is known to have taken over that
part. A random sample of 40 was looked through and none looked wrong. **They have not been checked one by one.**

On 2026-12-31 the 801 villages that had no match were gone through one by one (by Claude, not by a person) and 273 got one. For each, the
places with a like name were compared by their distance to the villages of the same plasă and to those with the nearest numbers, and looked
up in two dictionaries, which give old names, joined villages and owners:

- *Marele dicționar geografic al României*, 1898–1902, the dictionary that Hotar already uses;
- C. Alessandrescu, *Dicționar geografic al județului Ilfov*, 1892 ([scan](https://archive.org/details/dictionar-geografic-al-judetului-ilfov)).

A village that the census divides by owner (Orăștii Clucerului, Orăștii Lămotescului) is a part of the one that is known. A doubtful place stays a gap,
and so does one that would put a place in two plăși. Two older matches were corrected: Butimanul of Dâmbovița is the settlement of that county in 1904, not the one in
Ilfov, and Albești in plasa Râfovului is a gap, because Albeștii de Mur is another row.

On 2027-01-02 the 529 villages without a match were looked up in the articles of the Romanian Wikipedia on the villages around each plasă, and
68 got one. 126 of these articles speak of 1831, and many quote this census. Where they give the name and the plasă, they agree with the matches made here.

- **Another name or a later part: 20.** *Bertești* stands in two counties: in Slam Râmnic it is Berteștii de Jos, in Ialomița Berteștii de Sus.
  *Cătunu din Malu Spart*, which was taken as Malu Spart, is Suseni.
- **Divided: 30.** The census has one *Fierbinți*; today there are Fierbinți-Târg, Fierbinții de Jos and Fierbinții de Sus. Until now such a village had
  no place, because it could be any of them. Now each of them gets the plasă, and the note says that it was one village. That holds only if they lie near
  the plasă (at most about 7 km from its nearest village) and no other row is one of them. The census does not say that the second village did not exist yet.
  The same name on two or four rows of one plasă (*Crețulești*, *Talpa*) stands for all the villages of that name.
- **By name: 19.** Less certain: *Săuca* is Seuca (4 km), *Vârfu* is Vârfuri (4.7 km), *Oiești* is Uiești (3.3 km).

Hamlets named after another village (*Adunații ot X*, *Osebiții ot X*, *Sârbii ot X*: people from X, or gathered at it) are not matched to X, unless
X itself is not in the census and lies within 4 km of the plasă (*Adunații ot Băligoși*, Băligoși).
Most of the villages without a match are such hamlets, or estates' villages in Ilfov, Râmnicu Sărat and Brăila that moved, merged or
changed their name. They are shown without a point on the map. To add one, fill in `today` in `builders/tables/catagrafie_1831.csv`; once
this is published, its old id must also go into `builders/tables/moved.csv`.

Estates, owners, tenure and families are in the same tables. They are not Hotar's subject and are left out.
