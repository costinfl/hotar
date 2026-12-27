# Sources for the communes of 1930–1931 (looked up 2026-12-26)

Hotar has the counties and plăși of 1930 from RoHGIS, and the communes of 15 July 1931 from the table below.

## Main source: the ministry's table of 1931
*Tablou de regruparea comunelor rurale*, Ministerul de Interne, Direcțiunea Administrațiunii Locale, București, Monitorul Oficial și
Imprimeriile Statului, 1931. Scan by dacoromanica.ro, on
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:1931_-_Tablou_de_regruparea_comunelor_rurale.pdf) (480 pages).

- All 71 counties, in alphabetical order. For each rural commune: its villages, and the village of its seat.
- A supplement (pages 476–479 of the PDF) lists the towns, and the suburban communes with their villages.
- Checks the table offers: communes are numbered within a county; the seat is one of the villages; nearly every county ends with a
  "Recapitulație", the number of its communes and villages.
- **Its date is 1931, not the census day.** The communes are those formed by the law sanctioned on 14 July 1931 and published in
  Monitorul Oficial no. 161 of 15 July 1931. They replaced the communes of the census of 29 December 1930.
- It does not name the plasă.
- Sălciile is commune no. 121 of județul Prahova, with one village (PDF page 306).
- Licence: an official administrative text, not protected by copyright (Law 8/1996, art. 9 b), as the Commons page states.

Legibility: clean 300 dpi scan, printed rulings between the columns. On 14 sample pages a first machine reading gave a known village
name for about two lines in three (311 of 480, headings counted as errors); most of the others are off by a letter or two.

### How it was transcribed
Result: `builders/tables/communes_1931.csv`, one row for each village; `builders/tablou_1931.py` makes `site/data/tablou/1931.json` from it.

1. Each page was read by machine twice (400 and 300 dpi), cell by cell along the printed rulings, and compared with the scan's text layer.
2. The reading that most agree on was kept, helped by the known names of the county. About 4,400 of the 16,040 village names of the main
   table were compared by eye with the scan: all that have no match today, that matched only by a similar spelling, or that only one reading had.
   The supplement was read by eye. The other names were not looked at one by one, so a wrong letter here and there is possible.
3. A place is matched to today's by name, former name or spelling, near the other villages of its commune. 14,594 of 16,352 are matched.

Names are as printed, also where the print has a slip (*Rârzeiu* for Bârzeiu, *Domniu* for Domnin). One was corrected: commune 100 of Dolj, Măceșu-de-Sus,
lists the village *Măceșu-de-Jos*, though its seat is Măceșu-de-Sus. "Yes" in the column `seat` is missing for 97 communes, whose seat is blank or not
one of the villages listed. Jupalnic (Severin) and Oprișani (Turda) are printed both as rural and as suburban communes; both are kept.

### Checked against the printed totals
For 60 of the 71 counties the communes and villages equal the "Recapitulație". For the others the rows were counted again on the scan, and they
stay as printed in the table; the printed total seems to be wrong:

| County | Villages listed | Printed total | | County | Villages listed | Printed total |
|---|---|---|---|---|---|---|
| Argeș | 512 | 514 | | Putna | 229 | 228 |
| Botoșani | 227 | 229 | | Râmnicu Sărat | 240 | 241 |
| Dâmbovița | 369 | 370 | | Storojineț | 66 | 65 |
| Ilfov | 409 | 404 | | Tighina | 245 | 252 |
| Mehedinți | 411 | 410 | | | | |

Muscel has 80 numbered communes and a printed total of 79; Prahova 158 and 157. The supplement has 171 towns and 85 suburban communes, as printed,
and 141 villages where its total says 140.

## For checking
*Recensământul general al populației României din 29 decemvrie 1930*, on the Internet Archive (`recensamantul-romaniei-din-1930-vol.-N`).
Volume II lists every village by plasă, without its commune; volumes I, III and IX have village tables too. No volume has a column for
communes. Volume VIII was not found.

## Not used
| Source | Why |
|---|---|
| *Indicatorul statistic al satelor și unităților administrative din România*, 1932 | results of the 1930 census; no scan found |
| *Indicatorul localităților din România*, 1943 | the census of 6 April 1941; biblioteca-digitala.ro refuses automated downloads |
