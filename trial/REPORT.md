# Data trial: what can be imported

Run on 2026-12-26 with `trial/trial.py`; the raw numbers are in `trial/results.json`. Up to 60 villages per area (295 in
all) were tested against the borders. Each area is today's unit: Durostor stands for Silistra province, its northern part.

## Answer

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

- 71 counties (1930) and 494 plăși (1929–1933), in EPSG:3844.
- Every sampled village falls in a county, and at least 283 of 295 in a plasă (the report keeps the 12 commonest per area).
- It reaches Northern Bukovina, Bessarabia and Southern Dobrogea.
- Sălciile falls in plasa Drăgănești, Prahova, as the local sources say.

## What this changes

1. Phase 1 builds points and names (Wikidata), states (OHM, with corrections) and 1930 counties and plăși (RoHGIS).
   That is a useful first map for all five territories.
2. Phase 4 is a transcription project. The unit to enter is a published list (a law, a census, an index of communes),
   one county and one year at a time, not a village's life story.
3. First lists to look for: the 1930 census, Law 5/1950, Law 2/1968, the Hungarian gazetteers of 1873–1913.
