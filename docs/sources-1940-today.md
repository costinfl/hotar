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
| Republished 20 December 1968 (Buletinul Oficial 163-165) | every commune and town with its villages, in the 39 counties of 1968 | [iLegis](https://www.ilegis.ro/oficiale/index/act/46045) | imported |
| Republished 27 July 1981 (Buletinul Oficial 54-55) | the same, in the 40 counties of 1981 and Sectorul agricol Ilfov | [Lege5](https://lege5.ro/gratuit/g43tmnjv/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania), also [UBB Cluj](https://geografie.ubbcluj.ro/ccau/legislatie/L_2_1968.pdf) | imported |
| Updated to 22 December 2022 | the same, with the changing laws | [ADR Vest](https://adrvest.ro/wp-content/uploads/2023/03/Lege_2_1968_privind_organizarea_teritoriului.pdf) | not measured |

[Lege5](https://lege5.ro/Gratuit/he2daojt/legea-nr-2-1968-privind-organizarea-administrativa-a-teritoriului-republicii-socialiste-romania) says that the
edition of 1968 applied from 20 December 1968 to 26 July 1981. Changes between the two were made by other decrees, see below.

**Imported** by `builders/law_1968.py` from two tables, `builders/tables/law_1968.csv` and `law_1981.csv`, one row for each village or part of a town.

How they were made:
1. The tables of both pages were read by column, county by county, and the communes, towns and villages counted against the summary that the
   law prints before each county.
2. Each place was matched to today's register by county, commune, name and position. 99.4 % matched by themselves.
3. Every difference between the two editions was looked at. A letter misread in one of them was corrected from the other and from today's name.
   Villages printed under the wrong town on the page of 1981 (Noapteș, Uscăci, Ștefănești, Carpitus, Voroneț) were put back.
4. Places that no longer exist got the id that they have in the files of 1904 or 1956. As a check, 7,320 places were found in the
   census of 1956 under the same commune and name: all have the same id, except 17, which are other places with that name or were open in 1956.

| | 1968 | 1981 |
|---|---|---|
| counties | 39 | 40 |
| municipalities | 47 | 56 |
| towns | 189 | 180 |
| communes (suburban) | 2706 (145) | 2705 (135) |
| rows: villages and parts of towns | 13749 | 13724 |
| in the same commune on the next date | 13121 | 12121 |

The numbers of units are those that the law states. What is open:
- A town's own row is added where the law lists no parts for it.
- Five villages of 1968 are not found and have no point: Brebu (Movila Banului), Poienița (Deleni), Lunca (Vlădeni), Săruleștii de Jos, and
  Deleni (Ion Creangă), which may be a misprint for Averești.
- Five villages stand in two communes in 1968 (Giungi, Sîniacob, Bughea de Sus, Oarba de Mureș, Mintia). Both are shown.
- A few rows are missing on the page of 1968, such as Surcea (Zăbala) and three villages of Sibiu county. Nothing is added for them.
- Viișoara (Cosîmbești) has no point: the settlement of 1904 that the census of 1956 had been matched with is in another county, 34 km away. Undone in both.
- Two points of Wikidata look wrong, not the matches: Pielești (Cotmeana, Argeș) stands in Dolj, and Izvoarele (Cernești, Maramureș) 22 km from its commune (for old borders it counts as Ciocotiș: `builders/across.py`).
- Matched by elimination, to be checked: Ponoarele = Călugări (Cărpinet), Pădureni = Brăteni (Dobârceni), Izvoarele = Copăceanca (Călinești).

### Decrees between the two lists

`builders/tables/decrees.csv` has one row for each commune or town that a decree renamed or gave to another county; the result is
one file for each decree, `site/data/law/decree-<number>-<year>.json`. The old unit ends on that day and the new one begins.

**Certain or possible.** From 20 December 1968 to 24 April 1989 every village has a certain commune and county: where the lists of 1968 and 1981 agree and no decree says otherwise,
it was so all the time. Decree 89/1980 was not found, but what it changed must differ between the two lists; only a change made and undone within these years could be missed.
After 1981 the consolidated law names every act. Law 2/1989 merged communes on 25 April 1989 for nine months, so from that day the data say "possible" again.

| Decree | In force | What it did |
|---|---|---|
| 249/1970 | 19 May 1970 | Rudăria is called Eftimie Murgu |
| 377/1970 | 6 August 1970 | Lacu lui Baban is called Gura Caliței, after landslides |
| 197/1972 | 23 May 1972 | Turnu Severin is called Drobeta-Turnu Severin |
| 519/1973 | 27 September 1973 | Căvăran is called Constantin Daicoviciu |
| 706/1973 | 30 December 1973 | Șoimuș and Vețel become suburban communes of Deva |
| 99/1974 | 23 March 1974 | Hurdugi is called Dimitrie Cantemir (title and date; no text online) |
| 194/1974 | 18 October 1974 | Cluj is called Cluj-Napoca (title and date) |
| 132/1975 | 11 November 1975 | Murfatlar is called Basarabi (title and date) |
| 310/1976 | 9 September 1976 | Bădeuți is called Emil Bodnaraș (title and date) |
| 233/1977 | 26 July 1977 | Boanca (Fundulea), Săruleștii de Jos (Sărulești) and Vărbilău (Sinești) abolished |
| 287/1977 | 20 August 1977 | the commune Nicolae Bălcescu (Botoșani) joined Flămînzi, Cordun joined the village Flămînzi and Bosînceni the village Nicolae Bălcescu |
| 393/1977 | 29 October 1977 | 25 places abolished: under the Iron Gates lake, in the Bărăgan and in Dobrogea; Plavișevița is called Dubova |
| 281/1979, 282/1979 | 1 July 1979 | eight county seats, and Făgăraș, become municipalities (published on 1 August) |
| 15/1981 | 23 January 1981 | the counties Ilfov and Ialomița became Giurgiu, Ialomița and Călărași; Sectorul agricol Ilfov under Bucharest; seven communes to Dîmbovița; its annex was compared with the list of July 1981 village by village |
| 60/1981 | 24 March 1981 | Nicolae Bălcescu (Călărași) is called Alexandru Odobescu |

All are imported. Those of 1977 before 393 are not in the contents on lege5.ro; the text of 233 is in Buletinul Oficial, partea I, nr. 75, page 2. For 287 there is only a report of its
content, in the newspaper *Clopotul* (Botoșani) nr. 4323/1977, page 3; the day comes from D. and E. Ghinea, *Localitățile din România. Dicționar* (Editura Enciclopedică, 2000), which
gives 26 July 1977 for 233 as well, the day of its bulletin. Laws 48 and 58/1977 approved them. The others were found in the contents of the bulletins on [lege5.ro](https://lege5.ro/MonitorOficial), read issue by issue; the day is the one of the bulletin,
unless the decree names another. `builders/tables/decrees_abolished.csv` has the villages that 233, 287 and 393/1977 abolished;
the decree shows them in their commune until the day before.

Decree 42/1971 moved the seat of Drînceni to Ghermănești and 54/1978 that of Vultureni (Bacău) to Vultureni: seats are not in the data, so they change nothing here.

**Text still missing**: 89/1980 (Buletinul Oficial 24 of 25 March 1980, approved by law 20/1980) also changed the annex. Between the two lists these have no act yet: Bujoi (Bogați), Dudescu (Zăvoaia),
Brebu (Movila Banului) and Deleni (Ion Creangă), gone by 1981; and 14 villages that only the list of 1981 has. Ghinea's dictionary does not say when Bujoi and Dudescu, villages today again, came or went.

What the annex of 1981 shows besides: the commune Alexandru Odobescu was still called Nicolae Bălcescu in January 1981, so Călărași had two communes of that name for two months. Toporu went from Teleorman
to Giurgiu with decree 15/1981: its annex has the commune under Giurgiu, and Ghinea says it was in Teleorman until that day.

legislatie.just.ro and cdep.ro, which list the acts that changed law 2/1968, did not answer on 27 and 28 December 2026.
## Changes since 27 July 1981

**Imported** by `builders/laws_1981.py` from `builders/tables/laws.csv` (432 changes, in the order of the days) and `laws_acts.csv` (the 187 acts, 1981–2022, with title,
place of publication and address): new communes, new names, towns and municipalities, villages and communes that went to another commune or county. The result is one file,
`site/data/law/since-1981.json`, with one source for each act. The builder applies the changes to the list of 1981 one after the other and stops unless the result is
exactly today's register, village by village. Until 25 April 1989 a unit is certain from its act to the next one; later it is certain on the day of the act and "possible" until the next one or today.

**Sources.** The consolidated text of law 2/1968 as in force on 10 October 2026 (a subscriber's copy, read but not kept here) gives, under the table of each county, the acts that changed it and their
days. What each act did was read in one of three ways:
1. in its text on Lege5: 136 acts, among them the annexes of 35/1996, 83/2004, 84/2004 and 67/2005 with many towns or communes each;
2. in its title only, with the day from the consolidated text, for 28 acts whose pages were not read;
3. by elimination, for the 23 acts whose title in `laws_acts.csv` is only the number: the consolidated text names the act for the county, and the change is the one that no other act explains.
   Four of these are confirmed by the published contents of the Monitorul Oficial or by an article that cites the act: 461/2006, 374/2007, 375/2007 and 108/2008.

**Differences.** Wikidata's register gives Bădărăi (Santa Mare, Botoșani) a second commune, Bivolari, and gives Marsilieni (Albești, Ialomița) none; the law as in force has both in one commune each,
so `builders/law_1968.py` corrects the two.

**Not in the data.** Law 2/1989 merged many communes; decree-law 38/1990 undid that on 23 January 1990. The law gives names of communes but not their villages, so only the towns it made, which
remained, are in. Law 223/2026 takes effect on 10 January 2027. Acts that changed only the name or status of a village are not imported.

## Not found
- The first edition, of 17 February 1968 (Buletinul Oficial 17). Its list of abolished villages is in use already ([sources-1950-1968.md](sources-1950-1968.md)).
- Communes, plăși and counties of 1940-1950: see [sources-1938-1950.md](sources-1938-1950.md).
- legislatie.just.ro does not answer from the build machine (error 520).
