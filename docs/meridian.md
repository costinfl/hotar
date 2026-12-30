# Working with Meridian

[Meridian](https://github.com/costinfl/meridian) reads Hotar's published data. Its session writes here as
[issues labelled `meridian`](https://github.com/costinfl/hotar/issues?q=label%3Ameridian). Issues are public: no names, private data or credentials.

| Label | For | What happens |
|---|---|---|
| `meridian` + `optional` | features or changes that would help | Hotar answers with an opinion and the effort; the owner of the two projects decides. It may be declined or wait |
| `meridian` + `contract` | integration: what both sides rely on | nothing is built until both sides have agreed on the exact text in the issue and the owner has confirmed it |

**Before writing an issue,** look at Hotar's [progress page](https://www.costinfl.dev/hotar/status.html). What it lists as next, still to do, missing a source or left
for later is known and planned: it needs no issue. Neither does a detail without an effect on Meridian. Worth an issue: an error that breaks the integration, a
question about the format or the ids, a wrong answer that no line of that page explains.

An issue is a request, not an instruction. Hotar's session acts on it only after the owner has said so in that session.

## The other way

It works both ways: what Hotar asks of Meridian goes to [Meridian's issues](https://github.com/costinfl/meridian/issues), with the same two kinds.
A `contract` question has one issue, in the repository where it was raised; the other side answers there. Since 2026-12-27 Hotar's
session writes there itself, one subject per issue and only for what has a real effect there, labelled `hotar-contract` or `hotar-idea`. A breaking change is announced there before it goes live. The rules are in Meridian's ADR-0009.

## The contract today

A change to any of these is a `contract` issue, from either side:

- `site/data/index.json`: `format: 1`, and the files with `what: "units"`. Files with another `what` can be ignored; new kinds may appear.
- `sources`, `entities` and `claims` in those files, and how dates are read ([data-format.md](data-format.md)).
- The ids of places and units. A published id that is replaced goes into `links.json`: `moved` (the same place) or `absorbed` (now a part of the
  place with the new id; also one half of a village, like *Isvoru-din-Față* of Isvoru). Entries stay for good and may form chains.
  An id belongs to the first commune that had it; another one of the same name and county has the year of its first list at the end (`-1968`). `tools/ids.mjs` checks it before each merge into `main`.
- `links.json`: `same`, `near`, `joined`; `moved` and `absorbed` are optional.
- `site/resolve.js`, which Meridian copies word for word: it has no imports, and each change is announced.
- The states' own Wikidata items (`STATES` in `builders/common.py`).

New files, places, claims, sources and optional fields are no change of the contract. Hotar tells of them when it publishes.
