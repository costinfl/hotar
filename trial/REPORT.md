# Data trial: what can be imported

Run on 2026-12-26 with `trial/trial.py`; the raw numbers are in `trial/results.json`. Up to 60 villages per area (295 in
all) were tested against the borders. Each area is today's unit: Durostor stands for Silistra province, its northern part.

> **Updated the same day.** The section "Second look" at the end corrects two conclusions: the Old Kingdom around 1900
> can be imported down to the village, and Bukovina and Transylvania have usable district and county borders.

## Answer (first look)

**Village-level history cannot be imported.** Wikidata has no usable dated parents. What can be imported is where each
village is, its names, the state it was in, and for 1929–1933 its county and plasă. Communes over time, and districts in
other periods, need other sources or entry by hand.

| Level | 1800–1867 | 1867–1918 | 1918–1940 | 1940–1944 | 1950–1968 | 1968–today |
|---|---|---|---|---|---|---|
| State | OHM | OHM | OHM | OHM | OHM | OHM |
| Province, region | OHM: Bukovina, Wallachia, Transylvania | OHM: Bukovina, Bessarabia | – | – | none | – |
| County | none in the sample years | OHM: Hungarian counties | RoHGIS 1930 | none | – | not tested |
| District | none reliable | OHM: Hotin and Izmail uezds, dates unsafe | RoHGIS 1929–1933 | none | none | – |
| Commune | none | none | none | none | none | Wikidata, today only |

"None" means neither source has it for these five areas. A. Nacu's Harvard datasets (1930, 1938, 1943, southern
Transylvania c. 1848) could fill 1938–1944; Harvard refuses automated requests (HTTP 403), so they were not measured.

## Wikidata

| Area | Settlements | With coordinates | With another Latin-script name | With any dated parent |
|---|---|---|---|---|
| Prahova | 496 | 481 | 183 | 3 |
| Cluj | 485 | 473 | 457 | 4 |
| Cernăuți | 437 | 433 | 432 | 354, of which about 300 only from the 2020 reform |
| Cahul | 56 | 55 | 9 | 9 |
| Durostor | 120 | 120 | 119 | 1 |

- Good for points and names. "Another name" includes plain transliterations, so it overstates historical names.
- Hungarian names cover 468 of 485 settlements in Cluj, German ones 86.
- A commune and its village are separate items: Sălciile is Q2605315 (commune) and Q14242323 (village).
- Villages that no longer exist are almost absent (4 in all).

## OpenHistoricalMap

- States are right for the sampled villages in the 20th century, including the 1942 split of Cluj (34 villages in Hungary, 26 in Romania).
- Hungarian counties in 1900 and 1914 place all 60 Cluj villages (Kolozs, Torda-Aranyos, Szolnok-Doboka).
- No Romanian counties, plăși, regions or raions in any sampled year for these areas.
- To correct when importing:
  - Izmail and Hotin uezds appear already in 1800, before Russia took Bessarabia in 1812: missing or wrong dates.
  - In 1942 the Soviet Chernivtsi oblast overlaps Romania. Hotar shows who administered the place, with the claim as a note.
  - Vassal states are uneven: Wallachia is there in 1800, Moldavia is not (Cahul shows only the Ottoman Empire), and in
    1900 Silistra shows the Ottoman Empire, not the Principality of Bulgaria.
- Licence: no tested relation carries a licence other than CC0.

## RoHGIS (geo-spatial.org)

- 71 counties (1930) and 494 plăși (1929–1933), in EPSG:3844. *Corrected later: 322 plăși and 172 towns; the towns were
  outside the plăși.*
- Every sampled village falls in a county, and at least 283 of 295 in a plasă (the report keeps the 12 commonest per area).
- It reaches Northern Bukovina, Bessarabia and Southern Dobrogea.
- Sălciile falls in plasa Drăgănești, Prahova, as the local sources say.

## What this changes

1. Phase 1 builds points and names (Wikidata), states (OHM, with corrections) and 1930 counties and plăși (RoHGIS).
   That is a useful first map for all five territories.
2. Phase 4 is a transcription project. The unit to enter is a published list (a law, a census, an index of communes),
   one county and one year at a time, not a village's life story.
3. First lists to look for: the 1930 census, Law 5/1950, Law 2/1968, the Hungarian gazetteers of 1873–1913.

## Second look: four more sources

Found through Marius Comper's projects (mariuscomper.uk). Measured with `trial/sources.py`; output in `trial/sources.txt`.

| Source | Gives | Licence |
|---|---|---|
| RoHGIS settlements 1904–1913 (rohgis.ro, v1.0.1) | 10,036 Old Kingdom settlements, 9,984 with both coordinates and the 1904 commune | CC BY 4.0 |
| RoHGIS counties and plăși 1930 (rohgis.ro) | the layers tested above, now under a clear licence | CC BY 4.0 |
| *Marele dicționar geografic* 1898–1902, as split into articles by M. Comper | plasă and commune of a place around 1900 | book: public domain; his work: CC BY 4.0 |
| HistoGIS (Austrian Academy of Sciences) | Bukovina districts (1885, 1912 tested), Transylvanian counties and seats (1849 tested) | CC BY 4.0 |

**RoHGIS settlements.** `rd_c` is the code of the 1904 commune; its first two digits are the county. There are 2,975
distinct codes, but no commune names and no plasă. The type column is called `tip` in the file (`categ` in its documentation).
Sălciile (001283) is alone in its commune, 04039, in Prahova.

**The dictionary.** 33,574 articles in 100 JSON files behind the page; not among the 182 datasets of the MCP server.
In 16 random files, 1,560 of 1,912 village, hamlet and commune articles (82%) state a plasă (354 of 424 communes).
The scan reads "pl." as "pi." most of the time. Matching on county and name alone gives exactly one RoHGIS settlement for
1,023 of 1,912 (54%); using the commune named in the article should raise that. There are also 449 articles typed as plasă,
some of them wrongly. Comper's own check: 5 of 60 articles had the next one attached.
Sălciile: plasa Cîmpul, Prahova, with school figures for 1899–1900. The local source says Cricov-Podgoria from 1899, so
this is a second witness for the test case.

**HistoGIS.** Of 20 villages in today's Chernivtsi oblast, the 12 in Bukovina get a district in 1885 and in 1912. Of 20 in
Cluj, all get a county or seat in 1849, but only "Königreich Ungarn" in 1885 and 1912: use OpenHistoricalMap there.

**The MCP server** (mariuscomper.uk/mcp, read-only) serves budgets, climate and today's localities. It is not needed for the
build. Two datasets may help later: `prima-atestare` (15,457 places, first mention, 781 with old names) and
`moldova-sat-cu-sat` (1,525 localities in Moldova with commune, raion and official code).

**After slice 3** (what is published is in [docs/coverage.md](../docs/coverage.md)): OpenHistoricalMap has more than this trial
found: dated counties, provinces and states for nearly the whole Habsburg period, and Bukovina's districts for 1854–1867.

### Revised coverage

| Period | Old Kingdom | Transylvania, Banat | Bukovina | Bessarabia | Southern Dobrogea |
|---|---|---|---|---|---|
| c. 1849 | – | county (HistoGIS) | province | uezd, dates unsafe | – |
| c. 1885 | – | county (OHM, 1900 tested) | district (HistoGIS) | uezd, dates unsafe | – |
| c. 1900–1904 | **village → commune → plasă → county** | county (OHM) | district (HistoGIS) | uezd, dates unsafe | – |
| 1930 | plasă, county (RoHGIS) | plasă, county | plasă, county | plasă, county | plasă, county |
| 1950–1968 | none | none | none | none | none |
| today | commune, county | commune, county | Wikidata | raion | Wikidata |

Communes in 1930 and everything for 1950–1968 still have to be transcribed.
