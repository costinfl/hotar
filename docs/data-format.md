# Data format

Version 1, draft. `tests/fixtures/salciile.json` is a complete example; `site/resolve.js` is the reference reader.

## Entities

    { "id": "siruta:135155", "level": "village", "type": "sat", "names": [...], "coord": [lat, lon], "xref": {...} }

- `id`: an official code where one exists (`siruta:`, `cuatm:`, `katottg:`, `ekatte:`), else `h:` and a slug for units
  that no longer exist (`h:plasa-fulga-prahova`). An id never changes and is never reused.
- `level`: `village`, `commune`, `district`, `county`, `region`, `state`. The level is what is compared across countries.
- `type`: the local word: `plasă`, `raion`, `járás`, `uezd`, `kaza`…
- `names`: `{ "name", "lang", "from"?, "to"?, "src"? }`, in the original script.

A unit that keeps its name but is abolished and founded again is one entity with two claims. Two units with one name in
different counties are two entities (plasa Câmpu in Ialomița, plasa Câmpu in Prahova).

## Claims

    { "child": "siruta:135155", "parent": "h:plasa-fulga-prahova", "from": "1908", "to": "1911", "src": ["acor"] }

"According to `src`, `child` was inside `parent` from `from` to `to`."

- `child` is the smallest entity the source speaks about. `parent` may be any higher level; levels can be skipped.
- `src` is required. `note` explains a reading. `preferred: true` needs a `note` with the reason.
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

`fromAttested: true` means the source shows it in force at `from` but not when it began.

So on a given day a claim is **certain** (after the latest possible start, before the earliest possible end),
**possible** (inside an uncertain start or end), or does not hold.

## Resolving a place on a date

For each level above the place: every parent reached through claims that hold on that day. A parent is certain only if
every claim on its path is. A level with no result is a gap. A preferred claim is listed first; the others stay.

## Published files (phase 1 and 2)

Under `site/data/`, read by the site and by Meridian:

| File | Content |
|---|---|
| `index.json` | manifest: `format`, `generated_at`, shard list with sizes, sources and licences |
| `names/<key>.gz` | search shards by spelling-variant prefix: name key → place ids |
| `places/<shard>.gz` | villages with names, coordinates and claims |
| `units.json.gz` | every other entity and its claims |
| `geo/<source>/<level>-<from>-<to>.json.gz` | borders, one licence per file |

`format` goes up when a reader must change.

## Export to Meridian

Meridian allows one civil parent at a time and its `validTo` is included. The importer therefore takes the preferred or
only claim, ends it the day before `to` (or the year or month before, for a partial date), and shows disagreements to
the researcher instead of choosing.
