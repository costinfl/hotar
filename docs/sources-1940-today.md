# Sources for 1940 to today (looked up 2026-12-27)

## States: OpenHistoricalMap (CC0), the source already used until 1940
It has a chain of state borders from 1940 to today. Checked with 19 towns on both sides of each border; all are on the right side.

| Period | State relations | Checked |
|---|---|---|
| 1940-06-28, 1940-08-30, 1940-09-07 | Romania 2693258, 2693257, 2693256 | Chișinău, Cernăuți, Herța and Bolgrad leave; then Cluj, Oradea, Târgu Mureș, Sfântu Gheorghe and Sighet, but not Turda, Beiuș or Brașov; then Bazargic |
| 1940-08-30 to 1944 | Hungary 2747817, 2692359 | the same towns |
| 1941-08-19 to 1944-04-01 | Romania 2693255 | Bessarabia, northern Bukovina and Transnistria (Tiraspol, Odesa) are inside |
| 1940-06-28 to 1991 | Soviet Union, 23 relations; Moldova 2692836 and Ukraine 2692220 after it | 1940-1946 checked |
| 1940-09-07 to today | Bulgaria 2855603 and the next ones | Bazargic, 1940-1946 |
| 1945-03-09 to today | Romania 2877966, 2877964, 2877965, 2877968, 2877967, 2692837 | all towns |

**Imported** by `builders/states_1940.py`, with Romania since 1913. What the source leaves open or shows twice:
- No border of Romania between 1944-04-01 and 1945-03-09. A place inside before and after is only *possible* in between.
- Hungary ends in "1944", without a day, so northern Transylvania is *possible* in Hungary all that year, and has no state until 9 March 1945.
- Hungary and Bulgaria begin on the day of the award or treaty, not on the day their administration arrived.
- From 1941-08-19 to 1944-04-01 Bessarabia and northern Bukovina are in Romania and in the Soviet Union at once. Both are shown, with the
  sentence that Romania administered the place and the Soviet Union claimed it. Between 1941-07-17 and 1941-08-19 it has only the Soviet Union.
- The Moldavian SSR begins in "1944": nothing is said about 1940-1941. The Ukrainian SSR is imported from 30 January 1946.
- The box cuts large states, so a point is tested towards the side that is whole: west, and east for Hungary.
- Four villages of Moldova have rounded points that fall across a border river (Brînza, Horești, Hănăsenii Noi, Cairaclia); they take the
  state of the nearest place in their country.

After the import every place of today's registers is in its own country.

## Communes and counties: Law 2/1968
An official text, not protected by copyright (Law 8/1996, art. 9). Only facts would be transcribed.

| Edition | Gives | Where | State |
|---|---|---|---|
| Republished 20 December 1968 (Buletinul Oficial 163-165) | every commune and town with its villages, in the 39 counties of 1968 | [iLegis](https://www.ilegis.ro/oficiale/index/act/46045) | complete text, some letters misread |
| Republished 27 July 1981 (Buletinul Oficial 54-55) | the same, in the 40 counties of 1981 and Sectorul agricol Ilfov | [Lege5](https://lege5.ro/gratuit/g43tmnjv/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania), also [UBB Cluj](https://geografie.ubbcluj.ro/ccau/legislatie/L_2_1968.pdf) | complete text |
| Updated to 22 December 2022 | the same, with the changing laws | [ADR Vest](https://adrvest.ro/wp-content/uploads/2023/03/Lege_2_1968_privind_organizarea_teritoriului.pdf) | not measured |

[Lege5](https://lege5.ro/Gratuit/he2daojt/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania) says that the
edition of 1968 applied from 20 December 1968 to 26 July 1981. Changes between the two were made by other decrees, which are not read yet.

A first, rough reading, compared with today's communes by name only:

| | 1968 | 1981 |
|---|---|---|
| communes stated in the county summaries | 2694 | 2695 |
| communes read | 2561 | 2408 |
| villages of a commune with the same name today | 11668 | 10847 |
| other villages with a name in the same county | 642 | 1473 |

The rest are the suburban communes and the towns, which stand in other tables, and errors of the reading. The number of 1968 villages
not found (671) is mostly a later table of the law read by mistake.

## Not found
- The first edition, of 17 February 1968 (Buletinul Oficial 17). Its list of abolished villages is in use already ([sources-1950-1968.md](sources-1950-1968.md)).
- One list of the communes created after 1989. The articles of the Romanian Wikipedia give the law for some of them.
- Communes, plăși and counties of 1940-1950.
- legislatie.just.ro does not answer from the build machine (error 520).
