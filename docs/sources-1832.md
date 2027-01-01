# 1832: Moldavia

Which ocol and which ținut each village of Moldavia west of the Prut was in, from the fiscal census of 1831–1832.

## The source

Corneliu Istrati (ed.), *Catagrafia fiscală a Moldovei din anul 1831*, Iași, Editura Universității „Alexandru Ioan Cuza”, 2009
([scan](https://archive.org/details/istrati-corneliu-catagrafia-fiscala-a-moldovei-din-anul-1820_202602), in one item with the edition of the
census of 1820). It prints files of the Treasury of Moldavia from the state archives in Iași. Nothing is missing: all 16 ținuturi are there.

It is a modern book. Only facts were taken from it: which village was in which ocol and ținut, and the village's name. Its text, its
tables, its scan and its figures are not in this repository.

- **The date.** The census began in February 1831 and the Treasury checked it in 1832; the tables of the villages are headed 1832.
  The claims hold for that year only. The book gives no day.
- **Towns** are only in the table of totals of each ținut, outside the ocoale, so they have a ținut and no ocol. The town of Iași is not in it.
- **Herța** had no ocoale. The northern part of it is in Ukraine today.
- **Names of units** are as printed, without "ocolul". Several ținuturi had an ocol of the same name (de Sus, Mijlocul, Târgul), so the id
  of an ocol holds its ținut.
- There were no communes before 1864.

## How it was read

1. The 115 pages of tables were straightened, and each cell of the first column was read with a Romanian model.
2. The book's index of places was used as a second reading.
3. The 207 names without a close second reading were compared with the page image by eye, as were six pages whose columns were not
   found by the program. All other names rest on two readings that agree, or nearly.
4. A row with two villages (*Dolhasca și Buda*) became two rows with one number. *Cu cătunurile* ("with its hamlets") without names was left out.

## How it was matched

By name, among the villages of today and the settlements of 1904, at a plausible distance from the other villages of the ocol. The names that
this did not find were compared by eye with the places near by.

| `match` | Places | Meaning |
|---|---|---|
| name | 1102 | the same name, with or without the article |
| spelling | 426 | a spelling of the time (Grimeștii, Grămești; Șâvița, Șivița) |
| part | 158 | a part named after its owner or its place: Brăieștii Cavacului and Brăieștii Emandioaiei are Brăești |
| without its kind | 87 | Odaia Balinții, Balinți; Slobozia Fundeanu, Fundeanu |
| longer name | 21 | Tecucelul, Tecucelu Sec |
| dictionary | 14 | another name of the place or of a part of it, by the dictionary of 1898–1902 (Lăzărenii, Cilibiu) |
| nearest | 1 | two places of this name are near, this one is nearer |
| other name | 1 | Buneștii, today Șes |
| several | 32 | no `today`: which of several places is not clear |
| taken | 15 | no `today`: another village of the census is that place |
| far | 1 | no `today`: the only place of this name is too far away |
| other state | 1 | no `today`: Novosulița of Herța; Noua Suliță across the Prut was Russian and Austrian |
| (empty) | 193 | no `today`: not found |

The matches were checked against the counties of 1904. Where an ocol has places in two of them, they lie along the later county border:
Racova went from Tutova to Vaslui, Fundul de Sus in part to Roman, Hârlău and Cârligătura to Botoșani and Iași. **The matches have not been checked one by one.**

On 2026-12-31 the 312 places that had no match were gone through one by one (by Claude, not by a person) and 69 got one, by distance, by
the spelling of Moldavian speech (Chetrișul, Pietriș; Schinenii, Spineni; Ierghiceni, Erbiceni) and with the *Marele dicționar geografic al
României*, 1898–1902, which gives old names. A doubtful place stays a gap. Two places were called Bunești: the one on the Moldavian side of the
border with Bukovina is Șes today, and the other files now follow this too.

On 2027-01-01 the second reading of [1820](sources-1820.md) also changed three places here: Târgul Nou is Mihăileni, Dora is Dorna, and the Rădiul
beside Mârzăștii is open again.

Most of the places without a match are estates' hamlets (*odaie*, *hliza*, *slobozie*), hermitages and post stations. They are shown without
a point on the map. To add one, fill in `today` in `builders/tables/catagrafie_1832.csv`; once this is published, its old id must also go
into `builders/tables/moved.csv`.

Taxpayers and their numbers are in the same tables. They are not Hotar's subject and are left out.
