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
- [ ] Ask about licences: Nacu 1938 and 1943, GISta Hungarorum, Imperiia (none of them blocks phase 1)
- [x] Austrian Bukovina: HistoGIS, CC BY 4.0
- [ ] Find a source for Ottoman Dobrogea

Result ([trial/REPORT.md](trial/REPORT.md), see "Second look"): points, names, states, 1930 counties and plăși, and the Old
Kingdom around 1900–1904 down to the commune can be imported under open licences. Communes in 1930 and all of 1950–1968
must be transcribed.

### 1. Data model and builder
- [x] Claim format, date rules, resolver, Sălciile test case
- [ ] Builder for villages and names (extends IDX Finder's `places_build.py`: Moldova, Ukraine, Bulgaria; keeps
      non-Latin names, which IDX Finder drops)
- [ ] Builder for units, states and borders: OHM states (with the corrections in the report), RoHGIS 1930, HistoGIS
      Bukovina districts and 1849 Transylvania, OHM Hungarian counties
- [ ] Old Kingdom 1904: RoHGIS settlements → commune → county; commune names from the settlements and the dictionary
- [ ] Old Kingdom c. 1900: plasă from the *Marele dicționar geografic*, by vote among a commune's articles; conflicts kept
- [ ] One test case each for the other four areas

Done when: all five test cases pass on built data.

### 2. Site
- [ ] Map without modern borders or labels (rivers and coast only); OpenStreetMap as an option
- [ ] Year slider and exact date; the calendar follows the ruling state
- [ ] Search by any name, in any script; spelling-variant key shared with IDX Finder, with its fixtures
- [ ] Place page: chain on the date, full history, conflicting sources side by side
- [ ] Link state in the URL: `#place=…&date=…&lang=…`
- [ ] Romanian, Hungarian, German, English, Turkish, Crimean Tatar, Romani, Hebrew; right to left for Hebrew

### 3. Meridian integration
See ADR-0009 in Meridian.

### 4. Village-level depth
Transcribed from published lists (laws, censuses, indexes of communes), one county and one year at a time.
1968–today, 1950–1968, 1918–1950, 1864–1918, then earlier. Each period is released by county when it is complete.

### 5. Languages and corrections
- [ ] Ukrainian, Russian, Bulgarian; then Serbian, Slovak, Polish, Czech, Croatian, Gagauz, Yiddish, Armenian, Greek
- [ ] Translations not checked by a speaker carry the "under review" notice
- [ ] Correction form (GitHub issue) that asks for a source

## Open questions
- Which calendar did each administration use, and until when? Known: Romanian civil records are Julian to 31 March 1919.
