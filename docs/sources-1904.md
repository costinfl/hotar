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
| still without a place | 1669, of which 1248 close to a village | |

- **How a match was made**: the name of 1904, and the village that the dictionary names within 9 km, in the commune and county that it gives. Entries where the commune or county did not fit were read one by one.
- **Older name, yet "joined"**: where two old villages are one today (*Recea-de-Sus* and *Recea-de-Jos*), or a list has both names side by side (*Polieni* and Ulmi in 1931), the settlement is a part of today's village and not the same place. So each keeps its own history.
- **The lists of 1820–1941** had some of the renamed ones under the point of 1904 (36 in 1931, 23 in 1941); they now stand under today's village.
- **Dates**: the dictionary gives one for few villages (mostly 17 February 1968). None is taken, so the site does not say when a settlement joined.
- **Left open on purpose**: names with two possible places (*Linia Mare*, *Popești* and *Negulești* near Cocu, *Cotorani*, *Drumul Mare*), a commune or county that does not fit (*Mijlocu*, *Drăgoteștii*, *Recea-de-Jos*), or a village too far for the name alone
  (*Gura Tîrcovului*, *Gura Hangului*, *Budeasa*). *Neamțu* joined Marsilieni, which has no commune in today's list yet. *Chioara* joined Vlădeni by the dictionary, but was abolished in 1977 by the decree; the decree is kept.
- **Less certain**: *Gratia Mare* as Gratia, *Broștenii-de-Jos* as Broșteni (Broșteni-Deal in the lists), *Starosilța-Stavri* as Mihai Eminescu (5 km), *Surdu* as Hângănești (4 km), *Gherăești* of two communes, both in Bacău.

## To correct or add a match

Add a line to `builders/tables/communes_1904.csv`: the commune's code, the id of the article, the name, the reason. The builder stops if the code or the article is used
twice or the counties differ.
