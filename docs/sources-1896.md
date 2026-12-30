# About 1896: the communes of Bukovina

Which places were communes, small towns or cities, the district of each, and some of their hamlets, in Austrian Bukovina.

## The source

Em. Grigorovitza, *Dicționarul geografic al Bucovinei*, Bucharest, 1908
([scan](https://archive.org/details/dictionarul-geografic-al-bucovinei-grigorovitza-emanuil-bucuresti-1908), Internet Archive). An article says
what the place was (*com. rur.*, *tîrg*, *oraș*, *sat*, *cătun*), its district and often the hamlets under it.
Only these facts were taken. The scan and the text of the articles are not in this repository.

- **The date.** The book is of 1908, its data are older. It has the district of Gura Humorului, founded on 1 October 1893, but not those of
  Vășcăuți (1 October 1903) and Zastavna (1 October 1905), and it names the count of livestock of 1896. It gives no day, so 31 December 1896 stands for it. From 1 October 1893 to
  30 September 1903 the district of a commune is "possible"; a village's commune is possible until October 1918.
- **Districts.** They have the ids of HistoGIS, so that they are the same units. The city of Cernăuți was outside the districts, and is the city that HistoGIS has.
- **Names** are the book's, in today's letters: `ș` and `ț` for the printed cedillas, and `Vechiu` for the endings that the recognition spoiled.
- **Villages without a commune.** The book calls some villages just *sat*, with a district and no commune: Argel, Ciumârna, Slătioara, Voroneț, Lisaura, Sinăuții-de-Sus and others.
  They are gaps here. Of the 489 places of Bukovina that have a point on the map, 336 have a commune.

## How it was read and matched

The text of the scan was split into articles by their first words, and spoiled names were corrected with the alphabetical order, the German or Polish name in
brackets and today's name. Then each commune was matched by name to the places in the same district, and the rest by hand, with the position the book describes and the table of 1931.
`builders/tables/grigorovitza_1896.csv` has 359 rows: 304 communes and towns, and 55 hamlets.

| `match` | Rows | Meaning |
|---|---|---|
| name | 212 | found by its name in its district |
| by hand | 82 | looked up: renamed, joined to another, or badly printed |
| part | 4 | two communes that are one place today: Frătăuții Vechi and Mămăești |
| hamlet | 55 | a hamlet whose commune the book names, and that is a place today |
| (empty) | 6 | no `today`: not found |

Hamlets that are no place today, or whose name fits several, were left out. **The matches have not been checked one by one.**

## Where the sources disagree

HistoGIS has the borders of the districts. Both answers are shown for ten places:

| Place | The book | HistoGIS |
|---|---|---|
| Climăuți, Fântâna Albă, Hadicfalva (Dornești) | Siret | Rădăuți |
| Dobronăuț | Cernăuți | Cozmeni |
| Istenșeghiț (Țibeni) | Siret | Rădăuți |
| Liteni, Stroești, Zaharești | Suceava | Gura Humorului |
| Milișăuțul-de-Jos | Suceava | Siret |
| Zeleneu | Cozmeni | Storojineț |

Cândești, Mitocu Dragomirnei and Onut lay by the border. The book has them in Bukovina, the drawn borders across it: both states are shown.

## Not found yet

| What | Where it could come from |
|---|---|
| Augustendorf, Horecea, Lențești-Cameral, Lențești-Privat, Noua-Suliță, Storoneț-Putila: which place it is today | a map of the time |
| the commune of the other villages; the communes of 1900 and 1910 | *Gemeindelexikon der im Reichsrate vertretenen Königreiche und Länder*, XIII, *Bukowina*, 1907 ([GenWiki](https://wiki.genealogy.net/Gemeindelexikon_der_im_Reichsrate_vertretenen_K%C3%B6nigreiche_und_L%C3%A4nder/13)) |
