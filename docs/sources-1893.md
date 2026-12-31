# 1893: the communes of Transylvania, Banat, Crișana and Maramureș that the book of 1907 leaves out

The book used for [1907](sources-1907.md) lists only places with Romanian inhabitants. For the others, mostly Hungarian villages of the Székely counties and
German ones of the Banat, the commune comes from a gazetteer of 1893.

## The source

Dvorzsák János, *Magyarország helységnévtára tekintettel a közigazgatási, népességi és hitfelekezeti viszonyokra*, Budapest, 1893, vol. II, the communes by county and
district ([scan](https://archive.org/details/magyarorszghel01dvor)). Vol. I is the index ([scan](https://archive.org/details/magyarorszghel00dvor)).

Only facts were taken from it: the commune, its district and its county. The scan, its text, its population figures and its parishes are not in this repository.

- **The date.** The preface, of 2 April 1893, says that the book gives the communes of the last census, with the changes that the counties reported since. So the preface's day stands
  for it. Before it, from 1891, and after it, the units are only "possible": a commune's district until the census of 1900, a village's commune until 1918.
- **Only the places without a commune in 1907** were taken, with Bodzavám, which was a part of Magyarbodza by then, and only those in today's Romania. The other communes of 1893 are not in Hotar yet.
- **Names.** The commune has the book's Hungarian name, with the distinguishing word put first: *Borzsova (Csik-)* is Csik-Borzsova. Districts and counties are named as in the lists of
  Árpád E. Varga for 1890 and 1900, so that they are the same units.
- **Not taken:** whether a commune was large or small. The book does not say it in a way that could be read with certainty.
- **Hamlets** (*puszta*, *telep*) stand in brackets after their commune. 26 of them are villages today; most of their communes are in the book of 1907, and are the same units here.

## How it was matched

The recognised text of the scan was searched for each place's Hungarian names in the district that Varga gives it, and the rest was looked up by hand. The names were then read again,
because the recognition had spoiled many. `builders/tables/dvorzsak_1893.csv` has 430 rows: 404 communes and 26 hamlets.

| `match` | Rows | Meaning |
|---|---|---|
| name | 376 | found by its name |
| by hand | 52 | looked up: another name, or a hamlet |
| part | 2 | the book has one commune, today they are two villages: Giurcuța de Jos and Giurcuța de Sus |

**Check.** Of the 430 places, 408 are also in Varga's lists of 1890 or 1900, all in the same district. **The matches have not been checked one by one against the scan.** The least certain are the hamlets
Tonea (under Felső-Pián) and Dobra (under Sinna).

## Not found

| What | Why |
|---|---|
| Beliș, Bodo, Dumbrava (Igazfalva), Dumbrăvița (Újszentes), Acriș, Buzăiel | not in the book as communes; some were founded later |
| other hamlets and colonies that are villages today | the book does not name them |
