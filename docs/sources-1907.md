# About 1907: the communes of Transylvania, Banat, Crișana and Maramureș

Which places were communes, which were hamlets of one, and the district and county of each, in the Hungarian part of Austria-Hungary.

## The source

Silvestru Moldovan and Nicolae Togan, *Dicționarul numirilor de localități cu poporațiune română din Transilvania, Banat, Crișana și Maramurăș*,
2nd edition, Sibiu, 1919 ([scan](https://dspace.bcucluj.ro/handle/123456789/87344), university library of Cluj). For each place it gives the
Romanian, Hungarian and German names, its kind (*cm.* large commune, a town, or nothing for a small commune), its county and its district.
A hamlet is listed under its commune.

Only facts were taken from it. The scan, its text, its population figures and its parishes are not in this repository.

- **The date.** The second edition reprints the first, of April 1909. The preface names what it was made from: the census of 1900 and the official
  gazetteer printed in 1907. The districts agree with that: Teiuș and Cisnădie are there, which the census of 1900 does not have yet, and
  Târgu Lăpuș and Ciucul de Sus still have places that the census of 1910 gives to the new districts of Copalnic-Mănăștur and Frumoasa. The gazetteer gives no day, so
  31 December 1907 stands for it. Before it, from 1901, and after it, the units are only "possible": a district until the census of
  1910, a commune until 1918.
- **Only places with Romanian inhabitants** are in the book, however few. The others are gaps here: mostly Hungarian villages in the counties of
  Udvarhely, Csík, Háromszék and Maros-Torda, German ones in the Banat, and parts of Szatmár.
- **Only places in today's Romania** were taken. The book also has places that are in Hungary, Serbia and Ukraine today.
- **Names of districts and counties** are as in the lists of Árpád E. Varga for 1900 and 1910, so that they are the same units. The names of
  the communes are the book's Romanian ones. The Hungarian and German names are given only where the printed one is a name known from another source.
- **Large and small communes** (*nagyközség*, *kisközség*): a large one had officials of its own, a small one shared a notary with others.

## How it was read

The text of the scan was split into its two columns by the position of each word, and into articles by their indentation. Names that the
recognition had spoiled were corrected with the Hungarian name beside them, today's name and Coriolan Suciu's *Dicționar istoric al localităților
din Transilvania* (1966–1968).

## How it was matched

By the Romanian and the Hungarian name together, among the villages of the same district; then the rest by hand, with Suciu's dictionary for places renamed
or joined since. The Hungarian names in the gazetteer of 1893 settled 16 more. `builders/tables/togan_1907.csv` has 3,798 rows: 3,712 communes and towns, 84 hamlets, and two more villages of Buzăul-ungar.

| `match` | Rows | Meaning |
|---|---|---|
| name | 3251 | found by its names |
| by hand | 359 | looked up: renamed, joined to another, or badly printed |
| part | 86 | one of several that are one place today: Berivoiu-mare and Berivoiu-mic are Berivoi |
| hamlet | 84 | a hamlet that the book puts under the commune, and that is a village today |
| (empty) | 18 | no `today`: not found |

150 hamlets that are no village today, or could not be told from another place, were left out.

Buzăul-ungar (*Magyarbodza*) stands for three villages: Varga's lists say that Întorsura Buzăului, Sita Buzăului and Vama Buzăului were joined into it by 1910, and that a hamlet beside them was a part of it in 1902.

**Check.** Varga's lists have the same places by district in 1900 and 1910, from another source. Leaving out the rows marked part,
only 13 places are in a district that neither list gives them, and all 13 are in one whose name is spelled in two ways there (Szinérváraljai, Szinyérváraljai). **The matches have not been checked one by one.**

## Not found yet

| What | Where it could come from |
|---|---|
| the villages without Romanians, in 1907 itself | the gazetteer of 1907 or 1913; for 1893 they are in ([sources-1893.md](sources-1893.md)) |
