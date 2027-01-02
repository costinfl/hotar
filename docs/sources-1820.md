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
| name | 992 | the same name, with or without the article |
| spelling | 149 | a spelling of the time (Bilieștii, Biliești; Târzâia, Tîrzia) |
| part | 53 | a part named after its owner or its place: Pleșăștii Hermeziului and Pleșăștii Sineascăi are Pleșești |
| without its kind | 27 | Slobozia Bou, Bou; Târgușorul Moinești, Moinești |
| longer name | 17 | Cornii Unguri; Teșcurenii lui Timuș |
| dictionary | 9 | another name, by the dictionary of 1898–1902, as for 1832 |
| other name | 5 | Bunești, today Șes; the census itself gives the second name of two others |
| 1832 | 66 | `today` is a place that only the census of 1832 has, in the same ocol or ținut, so both lists show one place |
| divided | 11 | as for 1832 |
| one of | 2 | as for 1832 |
| article | 2 | as for 1832 |
| several | 1 | no `today`: which of several places is not clear |
| taken | 4 | no `today`: another village of the census is that place |
| far | 2 | no `today`: the only place of this name is too far away |
| other state | 1 | no `today`: Zagarancea; the place of this name lies across the Prut |
| deserted | 1 | no `today`: Liești, whose people moved to Gugești |
| (empty) | 33 | no `today`: not found |

Of the places of today or of 1904 that both censuses have, about 1100 were in the same ocol in 1820 and in 1832, and 13 were not: for example Orțăști went
from Neamț to Suceava, and Iacobeni from Hârlău to Iași. **The matches have not been checked one by one.**

### Second reading of the 93 open places (2027-01-01)
Read one by one, by Claude and not by a person: with the list of 1832, the dictionary of 1898–1902, and what the census says of each village's owner and place. 50 are settled, 43 are open.
- **The census gives the other name**: *Budeștii* is Guranda, *Ungurii Călugării* Luizi-Călugăra, *Mitocul Neamțului* Trestiana. The book's index gives Gligoreni for *Gligorești*, today Grigoreni.
- **The dictionary gives the other name**: *Târgul Nou* is Mihăileni, which got this name in 1837 (also in 1832, where it was open too); *Turluiu* is Pietricica; *Păușasca* is Frumușelele-Păușești. *Liești* was a village west of Gugești; its people moved there.
- **The same place as in the list of 1832**, 17 more: for example *Hotcăuți*, of the owner Dimitriu, is Hotcăuții Dimitriului, and *Rădiu de la Copou* is the Rădiul beside Mârzăști.
- **Villages in two units.** The census lists four places twice, each time in another ocol: *Bivolari* (one owner, Dorohoi and Iași), *Trestiana* and *Grajduri* (Vaslui and Iași), and *Tomești* (ocoale Codrul and Copoul of Iași). They are shown in both.
- **Read by position, less certain**: *Rușii* of Șomuzul as Huși and *Ivănești* of Crasna as Vinețești, each between the same neighbours or under the same number as in 1832; *Griești* of Roman as Gherăești, a large village that is otherwise missing;
  *Lescani* as Lețcanii, *Borcești* as Borșăști, *Mânzăștii* as Mârzăștii, and *Bodești* as Bodeștii Buhuș.
- **Two villages added**: the entry of *Dorna* also names Șaru and Păltiniș. *Dora* of 1832 is the same Dorna.
- **Rediu near Iași** was two places on the map, one of 1904 (Rediul lui Tătar) and one of today. They are one now, and the *Rădiul* of 1832 beside Mârzăști is no longer taken for it.
- **Still open**: parts of an entry that names two villages (*Ghindărești*, *Brașovinița*, *Nebuna*), sheepfolds and post stations, and small hamlets that no later source has.

To add a place, fill in `today` in `builders/tables/catagrafie_1820.csv`; once this is published, its old id must also go into
`builders/tables/moved.csv`.

On 2027-01-02, 18 places followed the [second reading of 1832](sources-1832.md); 41 are open.
