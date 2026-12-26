# Hotar

Where was this village, administratively, on this date?

Hotar shows a place on a map of the historical Romanian territories with the administrative organisation valid on a
chosen day: commune, district (plasă, raion, uezd…), county, region and state. It covers today's Romania, the Republic
of Moldova, Northern Bukovina, the Bugeac and Southern Dobrogea, before and after the Great Union.

*Hotar* is a village's boundary: Hungarian *határ*, Transylvanian Saxon *Hattert*, Slovak *chotár*, Ukrainian *хотар*.

It is a companion of [Meridian](https://github.com/costinfl/meridian) and works like
[Stare Civilă IDX Finder](https://github.com/costinfl/stare-civila-idx-finder): static files, no server.

- [PLAN.md](PLAN.md): scope, phases, open questions
- [docs/data-format.md](docs/data-format.md): claims, dates, published files
- [NOTICE.md](NOTICE.md): code and data licences

    node --test tests/*.test.mjs            # tests, no dependencies
    python -m http.server -d site 8000      # preview

Status: the data trial is done ([trial/REPORT.md](trial/REPORT.md)); phase 1 (builders) is next. There is no usable map yet.
