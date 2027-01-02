# Plan

## Agreed (2026-12-26)

- Name: Hotar. Repo `costinfl/hotar`, served at `https://www.costinfl.dev/hotar/`.
- Depth: states and provinces from 1775; villages from 1864, earlier where sources exist.
- Share-alike data (CC BY-SA) is accepted, in separate files.
- Stack as in IDX Finder: Python builders, static files, Leaflet, GitHub Actions, GitHub Pages. No server.

## Principles

1. A village is a permanent point. Its names and memberships are dated claims, each with a source.
2. Sources disagree. Every claim is kept; one is marked preferred only with a written reason.
3. A gap is shown as a gap. Nothing is filled by guessing.
4. A border is drawn only where a source has one. Otherwise the unit's villages are highlighted, marked "border unknown".
5. For 1940–1944 and other contested periods the app shows who administered the place, with a note on legal claims.

## Phases

### 0. Data trial
Areas: Prahova, Cluj, Cernăuți, Cahul, Durostor.

- [x] Measure Wikidata: villages with coordinates, other-language names, dated P131 parents, per area
- [x] Measure OpenHistoricalMap: county and state relations by period, per area
- [x] Load RoHGIS counties and plăși; check them against known villages
- [x] RoHGIS licence: CC BY 4.0 (rohgis.ro)
- [ ] Ask about licences: Nacu 1938 and 1943, Imperiia (none of them blocks phase 1)
- [x] GISta Hungarorum (Gábor Demeter): the Hungarian names, districts and counties of 1910, under CC BY 4.0 ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [x] Austrian Bukovina: HistoGIS, CC BY 4.0
- [ ] Find a source for Ottoman Dobrogea

Result ([trial/REPORT.md](trial/REPORT.md), see "Second look"): points, names, states, 1930 counties and plăși, and the Old
Kingdom around 1900–1904 down to the commune can be imported under open licences. Communes in 1930 and all of 1950–1968
must be transcribed.

### 1. Data model and builder
- [x] Claim format, date rules, resolver, Sălciile test case
- [x] Builder for villages and names: Romania and the Herța area
- [x] The same for the parts of Moldova, Ukraine and Bulgaria that were in Romania in 1930
- [ ] Transnistria and the rest of Ukraine's and Bulgaria's border areas, if a period needs them
- [x] States around the Old Kingdom, 1881–1913 (OHM)
- [x] States of the Habsburg lands 1775–1918, and Romania 1913–1940 (OHM)
- [x] States of all territories from 1940 to today ([docs/sources-1940-today.md](docs/sources-1940-today.md))
- [x] States of Moldavia, Wallachia, Dobrogea and Bessarabia before 1881 (OHM; [docs/sources-1775-1881.md](docs/sources-1775-1881.md))
- [ ] Which places between the Prut and the Dniester were Moldavian before 1812
- [x] Slice 2: RoHGIS 1930: 71 counties, 322 plăși, 172 towns, with their areas
- [x] Slice 3: Habsburg lands 1775–1918: provinces, Hungarian counties and Bukovina's districts 1854–1867 (OHM); counties and
      seats 1815–1854 and Bukovina's districts 1868–1918 (HistoGIS)
- [ ] Transylvania's counties and seats before 1815 and 1854–1876, Hungarian járás: not in the sources used so far
- [x] Old Kingdom 1904: RoHGIS settlements → commune → county; commune names from the settlements and the dictionary
- [x] Old Kingdom c. 1900: plasă from the *Marele dicționar geografic*, by vote among a commune's articles; conflicts kept.
      Result per county: [docs/coverage.md](docs/coverage.md)
- [x] The communes of 1904 without a match in the dictionary: 192 of 409 matched by hand, 119 named after their one settlement;
      98 stay without a name ([docs/sources-1904.md](docs/sources-1904.md))
- [x] The places of 1956 known only from the map of 1904: 18 of 47 tied to a place of today, 19 explained, 10 open
      ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [x] Settlements of 1904 without a place of today, with Ghinea's dictionary: 617 tied to one ([docs/sources-1904.md](docs/sources-1904.md))
- [x] A second pass, by spelling, place and the lists of 1931–1956: 758 more
- [x] A third pass, with the articles of the Romanian Wikipedia: 53 more
- [ ] Later, with a new source: the 518 settlements of 1904 that still have only a neighbour today: `builders/tables/links.csv`, `builders/tables/quarters.csv`
- [ ] One test case each for the other four areas

Done when: all five test cases pass on built data.

### 2. Site
- [x] Map with rivers and coast only, no modern towns or roads; OpenStreetMap as an option
- [x] Year slider and exact date; the Julian date is shown for Romania before 1 April 1919
- [ ] The calendar of the other states
- [x] Search by any name, in any script; spelling-variant key shared with IDX Finder, with its fixtures
- [x] Place page: chain on the date, full history, conflicting sources side by side
- [x] Link state in the URL: `#place=…&date=…&lang=…`
- [x] Romanian, Hungarian, German, English, Turkish, Crimean Tatar, Romani, Hebrew; right to left for Hebrew
- [x] The place panel as a timeline (`site/timeline.js`): for each period the name of the place then and the commune, plasă or raion, county or region it belonged to, with the source; years without a source stay visible gaps
- [x] Today's borders of Romania and its neighbours on the map on every date, with the names of the states, so that the app honours them and gives
  no cause for nationalistic conflict: that is not its purpose. Solid lines; borders of the chosen date are dashed. Crimea is in Ukraine and
  Transnistria in Moldova; the line between Serbia and Kosovo is dotted (`builders/today_borders.py`)
- [x] A page about the progress of the work (`site/status.html`), with numbers made from the data
- [ ] The translations read by speakers

### 3. Meridian integration
See ADR-0009 in Meridian. What both sides rely on, and how Meridian asks for changes (GitHub issues): [docs/meridian.md](docs/meridian.md). Meridian reads `data/index.json`, `links.json` and every file listed there as `units`, with a
copy of `resolve.js` (its tests use `tests/fixtures/salciile.json`). A change to the format, to `resolve.js` or to the ids
must be followed there. States carry their own Wikidata items (`STATES` in `builders/common.py`): Meridian's context lanes
depend on them.

### 4. Village-level depth
Transcribed from published lists (laws, censuses, indexes of communes), one county and one year at a time.
- [x] Bessarabia about 1902: volost and județ from Arbore's dictionary ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] Bessarabia in 1859: uezd and police section, from the official list ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] Bessarabia in 1812-1818: the ținut, and in 1817 the ocol, from the census ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] Bessarabia from 1818 to 1859: the counties after each change ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] 1831, Wallachia: plasă and county from the census ([docs/sources-1831.md](docs/sources-1831.md))
- [x] 273 of the 801 villages of 1831 that had no match: by hand, with two dictionaries of 1892–1902 ([docs/sources-1831.md](docs/sources-1831.md))
- [x] 68 of the other 529, with the articles of the Romanian Wikipedia and as villages that are two today
- [ ] The other 461: only with a new source, in `builders/tables/catagrafie_1831.csv`
- [x] The villages of Bessarabia whose article in the dictionary of 1904 the first reading had missed: 79 more ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] 1832, Moldavia: ținut and ocol from the fiscal census ([docs/sources-1832.md](docs/sources-1832.md))
- [x] 69 of the 312 places of 1832 that had no match, and 8 of 1820: by hand, with the dictionary of 1898–1902 ([docs/sources-1832.md](docs/sources-1832.md))
- [x] 1832, second reading: 46 of the other 242, and 18 of 1820 with them
- [ ] The other 196: only with a new source, in `builders/tables/catagrafie_1832.csv`
- [x] 1820, Moldavia: ținut and ocol from the census of that year, without Tecuci, Covurlui and Tutova ([docs/sources-1820.md](docs/sources-1820.md))
- [x] The places of 1820, second reading: 50 of the 93 that had no match ([docs/sources-1820.md](docs/sources-1820.md))
- [ ] The other 43 of 1820: only with a new source, in `builders/tables/catagrafie_1820.csv`
- [x] The places of Bessarabia in 1817, second reading: 21 of the 60 that had no match ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [ ] The other 39 of 1817: only with a new source, in `builders/tables/census_1817.csv`
- [x] The places of Bessarabia in 1859, second reading: 13 of the 35 that had no match ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [ ] The other 22 of 1859: only with a new source, in `builders/tables/places_1859.csv`
- [x] About 1907: the communes of Transylvania, Banat, Crișana and Maramureș with Romanian inhabitants ([docs/sources-1907.md](docs/sources-1907.md))
- [x] The communes of 1907, second reading: 13 of the 18 that had no match ([docs/sources-1907.md](docs/sources-1907.md))
- [ ] The other 5 of 1907: only with a new source, in `builders/tables/togan_1907.csv`
- [x] About 1896: the communes of Bukovina ([docs/sources-1896.md](docs/sources-1896.md))
- [ ] The villages of Bukovina for which that book names no commune
- [x] 1893: the communes of Transylvania, Banat, Crișana and Maramureș that the book of 1907 does not have, mostly without Romanian inhabitants ([docs/sources-1893.md](docs/sources-1893.md))
- [x] 21 February 1956, all of Romania, from the census ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [x] 15 July 1931, all territories, from the ministry's table of communes ([docs/sources-1930.md](docs/sources-1930.md))
- [x] Caliacra and Durostor 1931: the villages renamed in 1942 ([docs/sources-1930.md](docs/sources-1930.md))
- [x] Bessarabia 1931: the villages renamed or merged since 1945, in Moldova ([docs/sources-1930.md](docs/sources-1930.md))
- [x] Southern Bessarabia 1931: the villages renamed in 1945, in Ukraine ([docs/sources-1930.md](docs/sources-1930.md))
- [x] 1931, the rest of Romania: misprints, and villages renamed or merged later ([docs/sources-1930.md](docs/sources-1930.md))
- [x] 1931: suburbs that joined a town, and Transylvania with Suciu's dictionary ([docs/sources-1930.md](docs/sources-1930.md))
- [x] Large cities: Bucharest's municipality, towns shown as towns, their names on the map, old suburbs linked to their town
- [x] 1931, third reading: 48 of the 402 places still open ([docs/sources-1930.md](docs/sources-1930.md))
- [x] 1931, fourth reading, with the Romanian Wikipedia's lists of the plăși: 60 of the other 354
- [ ] The other 294 of 1931: only with a new source, in `builders/tables/communes_1931.csv` (215 more have no place of today: 61 deserted, 154 merged, mostly into another commune)
- [x] The dictionary of Bessarabia of 1904, second reading: 127 of the 232 places still open ([docs/sources-1812-1918.md](docs/sources-1812-1918.md))
- [x] The dictionary of Bessarabia of 1904, third reading: 33 of the other 107
- [ ] The other 76 of 1904: only with a new source, in `builders/tables/arbore_1904.csv`
- [x] The villages of 1956 renamed in 1964 or merged in 1968 ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [x] 1956: Transylvania, Banat, Crișana and Maramureș with Suciu's dictionary ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [x] Communes, towns and counties of 20 December 1968 and 27 July 1981 ([docs/sources-1940-today.md](docs/sources-1940-today.md))
- [ ] The decrees that changed communes, towns and counties between 1968 and 1981: 16 are in (2026-12-28), the text of 89/1980 is missing ([docs/sources-1940-today.md](docs/sources-1940-today.md))
- [x] Changes of communes, towns and counties since 27 July 1981: 432 by 187 acts ([docs/sources-1940-today.md](docs/sources-1940-today.md))
- [x] 20 December 1968 to 24 April 1989: every commune and county certain, not only possible
- [x] 1950-1968: which region each raion was in, by period (1950, 1952, 1956, 1960), so also the Hungarian Autonomous Region; sources in [docs/sources-1950-1968.md](docs/sources-1950-1968.md)
- [x] Counties of 1931-1950 (possible), ținuturi of 1938-1940; plăși and járás of 1941 and communes of 1966 in Transylvania ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [x] One date for each reform of 1950-1968 in all files, and for the changes of state in Prahova and Ilfov (issues 7 and 8)
- [x] The villages of the Banat that came to Romania in 1924: Jimbolia, Cenei and others ([docs/sources-1918-1924.md](docs/sources-1918-1924.md))
- [x] The land of the units of 1850, and seven points on the wrong side of a border (issue 10)
- [x] The land of the units of 1839, 24 more such points, and a wrong outline of Kreis Karlsburg (issue 12)
- [x] The same for 1839, 1850, 1857, 1863 and 1873: Austrian districts, then counties, seats and járás ([docs/sources-1850-1873.md](docs/sources-1850-1873.md))
- [x] The same for 1880, 1890, 1900, and county and plasă of 1920 ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [x] County and járás of 1910 in Transylvania, by village, from Varga ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [x] Communes of 1941 in the whole country, from the index of the *Indicatorul localităților* of 1943 ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [x] The places of 1941, second reading: 58 of the 136 still open ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [ ] The other 80 of 1941 (387 more are known only from the table of 1931): only with a new source, in `builders/tables/communes_1941.csv`
- [ ] Plăși of 1932-1950, and communes of its other years, in the rest of the country: a source is missing ([docs/sources-1938-1950.md](docs/sources-1938-1950.md))
- [ ] 1990-2026 certain in the same way, after the years before 1990 are done
- [ ] The communes merged for nine months by law 2/1989 (25 April 1989 to 23 January 1990)
- [x] The places of 1956, second reading: 32 of the 42 still open ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [ ] The other 10 of 1956: only with a new source, in `builders/tables/census_1956.csv`
- [x] Villages known only from the map of 1904, whose new name is in the decree of 1964 or the law of 1968 ([docs/sources-1950-1968.md](docs/sources-1950-1968.md))
- [x] Villages known only from the map of 1904 that the law of 1968 merged under their own name: 662 name the village they joined
- [ ] Next: the 46 places of 1956 known only from the map of 1904 that no source here joins to a place of today (206 others are, 2026-12-28)
- [x] The years around 1956, only where an article on ro.wikipedia states them (own file, CC BY-SA)

Order: 1968–today, 1950–1968, 1918–1950, 1864–1918, then earlier. Each period is released by county when it is complete.

### 5. Languages and corrections
- [ ] Ukrainian, Russian, Bulgarian; then Serbian, Slovak, Polish, Czech, Croatian, Gagauz, Yiddish, Armenian, Greek
- [ ] Translations not checked by a speaker carry the "under review" notice
- [ ] Correction form (GitHub issue) that asks for a source

## Open questions
- Which calendar did each administration use, and until when? Known: Romanian civil records are Julian to 31 March 1919.
