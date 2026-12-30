# Data format

Version 1. `tests/fixtures/salciile.json` is a complete example; `site/resolve.js` is the reference reader.

## Entities

    { "id": "siruta:135155", "level": "village", "type": "sat", "names": [...], "coord": [lat, lon], "xref": {...} }

- `id`: an official code where one exists (`siruta:`, `cuatm:`, `katottg:`, `ekatte:`), else `h:` and a slug for units
  that no longer exist (`h:plasa-fulga-prahova`). An id never changes and is never reused.
- `level`: `village`, `commune`, `district`, `county`, `region`, `state`. The level is what is compared across countries.
- `type`: the local word: `plasă`, `raion`, `járás`, `uezd`, `kaza`…
- `names`: `{ "name", "lang", "from"?, "to"?, "src"? }`, in the original script. It is empty only for a unit that its
  source gives as a number, which is then in `code`. The files of 1931, 1941 and 1956 name a village only where its name is
  not today's, or where several of their villages are one today (then all of them).
- `skips`: levels that do not exist above this unit. A town of 1930 has `["district"]`: it was outside the plăși, so the
  missing plasă is a fact and not a gap. Bucharest today (`h:municipiul-bucuresti`) also skips `county`.
- `full`: the first name is the unit's whole name in its own time (`Kolozs vármegye`, `Bezirk Kotzmann`); no type is put before
  it, and names in other languages are shown beside it.
- `exonyms`: a province, shown like a state by its name in the language of the page.
- A source without official codes uses its own prefix: `rohgis:001283` (settlement), `rohgis:c04039` (commune of 1904),
  `dict:29968` (article of the dictionary), `wikidata:Q…`. A village that is only in the census of 1956 is `h:sat-<name>-<commune>-raion-<raion>`
  and has no `coord`; the communes and towns of 1956 are `h:comuna-<name>-raion-<raion>` and `h:oras-<name>-raion-<raion>` (or `-regiune-<region>`).
  In the table of 1931 they are `h:comuna-<name>-judet-<county>` and `h:sat-<name>-<commune>-judet-<county>`; the lists of 1968 and 1981 use the same form, with
  `h:oras-<name>-judet-<county>` and `h:municipiu-<name>-judet-<county>` for towns. In 1931 the towns have the ids of 1930, `h:oras-<name>-<county>`.
  A commune or town of 1941 keeps its id of 1931, also where the spelling or the county is another one; the new ones have the form of 1931.
  A village that is only in the census of 1831 is `h:sat-<name>-plasa-<plasă>-<county>` (or `-plai-`). In Russian Bessarabia the units are
  `h:gubernia-basarabia`, `h:uezd-<name>` and `h:volost-<name>-<uezd>`; a village only in the dictionary of 1904 is `h:sat-<name>-volost-<volost>-<uezd>` or `h:sat-<name>-uezd-<uezd>`.
  In 1812–1818: `h:tinut-<name>` and `h:ocol-<name>-<ținut>`; a village only in the census of 1817 is `h:sat-<name>-tinut-<ținut>`.
  In Moldavia in 1820 and 1832: `h:tinut-<name>-moldova` and `h:ocol-<name>-<ținut>-moldova`; a village only in one of the two censuses is `h:sat-<name>-ocol-…`.
  In Hungary about 1907: a commune is `h:kozseg-<name>-<county>`, with the district before the county if the county had two of that name; towns have the ids of
  Varga's lists, `h:varos-<name>-<county>`. A village only in that list is `h:sat-<name>-kozseg-…`.
  In Hungary in 1893 a commune that is not in the list of 1907 has an id of the same form, with its Hungarian name.
  In Bukovina about 1896: a commune is `h:gemeinde-<name>-<district>`; the city of Cernăuți is `h:stadt-czernowitz`, as in HistoGIS. A village only in that list is `h:sat-<name>-gemeinde-…`.
  In 1818–1859 also `h:tinut-acherman`, `h:tinut-leova`, `h:uezd-cahul`, `h:uezd-comrat` and `h:administratia-ismail` (the town administration of Ismail, a county of its own). A ținut that lasted keeps its id, though its land changed in 1818.
  In 1859: `h:oblast-basarabia` and the police sections `h:uciastoc-<number>-<uezd>`; the uezds that lasted keep the id of 1904, and `h:uezd-iasi` is the later `h:uezd-balti`.

A unit that keeps its name but is abolished and founded again is one entity with two claims. Two units with one name in
different counties are two entities (plasa Câmpu in Ialomița, plasa Câmpu in Prahova).

## Claims

    { "child": "siruta:135155", "parent": "h:plasa-fulga-prahova", "from": "1908", "to": "1911", "src": ["acor"] }

"According to `src`, `child` was inside `parent` from `from` to `to`."

- `child` is the smallest entity the source speaks about. `parent` may be any higher level; levels can be skipped.
- `src` is required. `note` explains a reading. `preferred: true` needs a `note` with the reason.
- In a published file `child` may be a list: one claim for each id.
- Claims at the same level may overlap: that is a disagreement and all of them are shown.

## Dates

Gregorian, `YYYY`, `YYYY-MM` or `YYYY-MM-DD`. A Julian date is converted; `fromAsWritten` / `toAsWritten` keep the original.

`from` is the first day in force. `to` is **the day the change took effect, so it is not included**: when one unit
replaces another, the old `to` equals the new `from`.

A date that is not a full day says that the change happened at some unknown moment inside that period:

| Written | The change happened |
|---|---|
| `1892-11-01` | on that day |
| `1882` | some day in 1882 |
| `1844~` | about 1844 (1842 to 1846, as in Meridian) |
| `1778..1800` | between the start of 1778 and the end of 1800 |
| absent `from` | unknown, long before |
| absent `to` | still in force |

`fromAttested: true` means the source shows it in force at `from` but not when it began. `toAttested: true` is the same for
`to`: not when it ended.

Two common cases:

| The source | Written as | Shown as |
|---|---|---|
| describes one year (communes of 1904; the census of 1831) | `from: 1904-01-01`, `to: 1905-01-01`, both attested | certain in 1904, nothing before or after |
| describes one day (the census of 1956; the communes of 15 July 1931) | `from: 1956-02-21`, `to: 1956-02-22`, both attested | certain on that day; for other days it is the nearest known |
| two lists agree, and the acts between them are known (the law 2/1968 as published in 1968 and in 1981) | `from: 1968-12-20`, attested, `to: 1981-07-27`, attested, with a note; the next list has its own claim | certain all the time; where the lists differ and no act is known, nothing in between |
| two lists agree, but not every act between them is known (the law as of 1981 and today's register, since law 2/1989) | `from: 1981-07-27`, attested, `to: 1989-04-25..2026-12-26`, with a note | certain until 24 April 1989, then possible |
| is undated, but published over some years (the dictionary) | `from` and `to`: `1898..1902` | possible from 1898 to 1902 |

An absent `to` always means "still in force", so a source about the past must give one.

So on a given day a claim is **certain** (after the latest possible start, before the earliest possible end),
**possible** (inside an uncertain start or end), or does not hold.

## Resolving a place on a date

For each level above the place: every parent reached through claims that hold on that day. A parent is certain only if
every claim on its path is. A level with no result is a gap. A preferred claim is listed first; the others stay.

For a gap, `nearestTo` gives what the sources say for the closest other date, at most 25 years away, with that date
(`span`, when the steps of the path hold on different dates). It is shown apart and never as the answer for the day asked.

## Published files

Under `site/data/`, read by the site and by Meridian. Each source has its own folder, ids and licence, so that a source can be
removed by deleting its folder and its line in `builders/build.py`.

| File | Content |
|---|---|
| `index.json` | manifest: `format`, `generated_at`, `periods` (what the slider offers: area, years, levels known; written by hand in `build.py`), and each file with `what` it holds, its size and its sources |
| `links.json` | `same`: `[id, id, reason]`, one place or unit in two sources; `near`: `[id, id, km]`, today's closest village when the name does not match (not a claim); `joined`: `[id, id, source]`, a place that is part of another one today, a suburb and its town or a village merged into another, with the source that says so (not a claim); `moved` (optional): `[old id, new id, reason]`, an id that was published once and is now replaced, for the same place; `absorbed` (optional): the same for a village that is only a part of the place with the new id (merged into it later, or one half of it: reason `part`). Both stay for good, an old id has one line for each new id, and a new id can itself be an old one further on; `tools/ids.mjs` checks that no published id is lost |
| `<source>/*.json`, `what: units` | `sources`, `entities`, `claims` |
| `rohgis/1930-areas.json`, `ohm/areas.json`, `histogis/areas.json`, `what: areas` | `arcs`: lines `[[lat, lon], …]`, each shared by the units on both sides; `areas`: `{ unit, county, from, to, rings }`, a ring is a list of arc numbers, `~n` (−n−1) is arc n backwards. Even-odd rule: a ring inside another one is a hole. `county` is absent for a district without one. `rim: "state"`: the areas fill the state, so their outer edge is its border |
| `ohm/borders.json`, `ohm/borders-1913.json`, `what: borders` | `lines`: `{ from, to, line: [[lat, lon], …] }`; `labels`: `{ unit, from, to, at: [lat, lon] }`, where the map writes a state's name; dates as in claims |
| `ohm/borders-today.json`, `base/today.json`, `what: today` | today's borders of Romania and its neighbours, on the map on every date: `lines`: `{ kind, line }`, kind `border`, `coast` or `disputed` (Serbia and Kosovo; dotted); `labels`: `{ names, at }`. The choices are explained in `builders/today_borders.py` |
| `base/water.json`, `what: base` | `lines`: `{ kind, line }` |

`join(files, links.same)` in `resolve.js` makes one data set of the `units` files: linked ids become one, an official code
first, and `alias` keeps the others so that old links still work. A link to a source that is absent is ignored.

Files are plain JSON with one record per line, so that a change can be reviewed; the server compresses them. A file is split
into shards only when it passes about 1 MB compressed. `format` goes up when a reader must change.

## Export to Meridian

Meridian allows one civil parent at a time and its `validTo` is included. The importer therefore takes the preferred or
only claim, ends it the day before `to` (or the year or month before, for a partial date), and shows disagreements to
the researcher instead of choosing.
