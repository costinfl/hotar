# The communes of the Old Kingdom in 1904

Two sources are put together here:

- **RoHGIS**, settlements of 1904: every settlement has the code of its commune, but the communes have no names.
- ***Marele dicționar geografic al României*** (1898–1902): articles for communes and villages, with the plasă.

Matching a code to an article gives the commune its name and its plasă. The builder does it where the names of the villages decide it
(2,564 of 2,973 communes). The other 409 were read one by one, by Claude and not by a person.

## What the reading gave (2027-01-01)

| | Communes |
|---|---|
| matched by hand, in `builders/tables/communes_1904.csv` | 192 |
| no article found, but one settlement: named after it | 119 |
| still without a name | 98 |

- **Matched by hand.** Mostly communes that the dictionary calls by a double name (*Jilava-Merlari*, *Herăști-Buciumeni*) or by a name that no village
  has (*Dara*, *Crucișoara*, *Samara*). `reason` says what decided it. The name is the dictionary's; `name` in the table corrects only what the
  scan misread (*Crfngurile*: Crîngurile). So a commune may be shown with its name of about 1900 and not with the official one of 1904.
- **Named after the one settlement.** The source gives only the code, so this is a conclusion, and the settlement's timeline says so. In the 528 communes of one
  settlement that the builder matched, the dictionary's name was the settlement's own in 495; in the others it was nearly always the same name in another spelling.
  Many were new in 1904, such as Vlad Țepeș in Ialomița. The towns without an article that we could match are among them too.
- **Still without a name.** Mostly communes joined or divided between the article and 1904. *Stoenești* in Muscel was made of Bădeni-Pămînteni and
  Bădeni-Ungureni, *Oltenești* in Fălciu of Oltenești, Tîrzii and Vinețești, *Bogdănița* in Tutova of Bogdănița and Vlădești. An article describes one of the parts, not the whole, so no name is taken from it.

## Corrections in the dictionary

In `builders/tables/dictionary_fixes.csv`:

- **Predealul** on the Prahova was filed under Dâmbovița, because its article names that county for a neighbour. Azuga, Bușteni and Poiana-Țapului
  had therefore been put in the other Predealul, in plaiul Teleajenul.
- **Stănești** and **Șerbănești** in Vâlcea are two communes each. Five villages name the plasă of the wrong one; the communes' own articles list them correctly.

## Settlements that are not a village today (2027-01-01)
2286 settlements of the map of 1904 had no place of today; for 1737 of them the site could only name a village close by. They were looked up in D. and E. Ghinea's
*Localitățile din România* (2000), which says what an abolished village joined and what a village was called before. Facts only; read by a program and then by Claude, not by a person.

| Result | Settlements | Where |
|---|---|---|
| joined a place of today | 536 | `builders/tables/quarters.csv` |
| are a village of today under an older name | 81 | `builders/tables/links.csv` |
| still without a place | 1669, of which 1248 close to a village; 911 and 553 after the second pass, 858 and 518 after the third, below | |

- **How a match was made**: the name of 1904, and the village that the dictionary names within 9 km, in the commune and county that it gives. Entries where the commune or county did not fit were read one by one.
- **Older name, yet "joined"**: where two old villages are one today (*Recea-de-Sus* and *Recea-de-Jos*), or a list has both names side by side (*Polieni* and Ulmi in 1931), the settlement is a part of today's village and not the same place. So each keeps its own history.
- **The lists of 1820–1941** had some of the renamed ones under the point of 1904 (36 in 1931, 23 in 1941); they now stand under today's village.
- **Dates**: the dictionary gives one for few villages (mostly 17 February 1968). None is taken, so the site does not say when a settlement joined.
- **Left open on purpose**: names with two possible places (*Linia Mare*, *Popești* and *Negulești* near Cocu, *Cotorani*, *Drumul Mare*), a commune or county that does not fit (*Mijlocu*, *Drăgoteștii*, *Recea-de-Jos*), or a village too far for the name alone
  (*Gura Tîrcovului*, *Gura Hangului*, *Budeasa*). *Neamțu* joined Marsilieni, which has no commune in today's list yet. *Chioara* joined Vlădeni by the dictionary, but was abolished in 1977 by the decree; the decree is kept.
- **Less certain**: *Gratia Mare* as Gratia, *Broștenii-de-Jos* as Broșteni (Broșteni-Deal in the lists), *Starosilța-Stavri* as Mihai Eminescu (5 km), *Surdu* as Hângănești (4 km), *Gherăești* of two communes, both in Bacău.

### The second pass (2027-01-01)
758 more settlements have a place now, 255 of the 391 among them that the lists of 1931 or 1941 also have.

| Evidence | Joined a place | Are a village of today |
|---|---|---|
| Ghinea's dictionary, read again with room for the errors of the scan, and the older names in the article of today's village | 237 | 44 |
| the map: the same name in another spelling or with an addition, at the same place (*Segarcea din Vale*, Segarcea-Vale) | 217 | 238 |
| the lists: one village of 1931, at most 0.8 km from one that the lists have only later (*Principele Nicolae*, Vlașin) | | 22 |

- **How near**: at most 1 km for the same name where the village is taken as the same place, with a few up to 1.6 km that have no other village near; up to 2 km for the parts of a village (*Satul Negrești* and *Tîrgul Negrești*).
- **Parts**: where two settlements have the name of one village, or one list has both, they are parts of it (`joined`), not the same place. For these the source given is the map itself, since no text says when they joined.
- **By position only**: the 22 of the lists, mostly villages with a royal name until 1948. No text read here says that they are the same. *Domnița* was left open, because the list of 1941 has Mihail Kogălniceanu beside it.
- **A check from the other side of the border**: no settlement of the Old Kingdom may be a place of Bukovina or Transylvania before 1918, but for Cândești and Mitocu Dragomirnei, which were known to be on both sides. *Cotul Tisăuți* failed it: Tișăuți was in Bukovina, so it stays open.
- **Left open**: 136 of the 391. Most are hamlets of hill communes (Argeș, Buzău, Vâlcea) and monasteries, whose village today has another name.

### The third pass (2027-01-02)
The names of the 911 settlements left were looked up in the articles of the Romanian Wikipedia on the villages and communes up to 8 km away. 149 are named in one; 53 of these articles also say what became of the settlement.

- **Joined a place of today: 40**, most of them around the towns of Bacău (Comănești, Moinești, Buhuși, Târgu Ocna) and Pucioasa, where the law of 1968 joined the villages to the town, and Corabia and Turnu Măgurele, which took in their neighbours.
- **Are a village of today: 13**, under an older name: *Tatlageacu Mare* is 23 August, *Caracoium* is Năvodari, *Fleașca* is Vultureni, *Teleajenu* is Cheia.
- **Less certain**: *Ceacîru* is 1.8 km from Tufești, and *Carmen Sylva* 1.3 km from Crișan. *Mahalaua* is Valea Voievozilor by one sentence, which calls it the old name of that part of the village. *Cosoba* (1.5 km) is taken as one of the two villages that became Cosoba in 1931.
- **Left open**: the other 96. Their articles name the settlement only among the villages of a commune, or say that it vanished (*Guțu*, *Atîrnați*, *Livedea*).

## To correct or add a match

Add a line to `builders/tables/communes_1904.csv`: the commune's code, the id of the article, the name, the reason. The builder stops if the code or the article is used
twice or the counties differ.
