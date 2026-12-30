# Hotar

Where was this village, administratively, on this date?

Hotar shows a place on a map of the historical Romanian territories with the administrative organisation valid on a
chosen day: commune, district (plasă, raion, uezd…), county, region and state. It covers today's Romania, the Republic
of Moldova, Northern Bukovina, the Bugeac and Southern Dobrogea, before and after the Great Union.

*Hotar* is a village's boundary: Hungarian *határ*, Transylvanian Saxon *Hattert*, Slovak *chotár*, Ukrainian *хотар*.

It is a companion of [Meridian](https://github.com/costinfl/meridian) and works like
[Stare Civilă IDX Finder](https://github.com/costinfl/stare-civila-idx-finder): static files, no server.

- [PLAN.md](PLAN.md): scope, phases, open questions
- [Progress](https://www.costinfl.dev/hotar/status.html): how much is done, what is left, what comes next (texts in `site/status-text.js`)
- [docs/data-format.md](docs/data-format.md): claims, dates, published files
- [docs/coverage.md](docs/coverage.md): what is known, county by county
- [NOTICE.md](NOTICE.md): code and data licences

Commands:

    node --test tests/*.test.mjs            # tests, no dependencies
    python -m http.server -d site 8000      # preview
    python builders/build.py                # site/data/ from the sources; Python 3.12, no packages
    node tools/coverage.mjs                 # docs/coverage.md from site/data/
    node tools/status.mjs                   # site/status.json, the numbers of the progress page; after each build that changes the data

The first build downloads the sources slowly into `store/` (about 25 minutes); later builds use those copies and need no
network. Delete a file there to fetch it again. Readings that a person checked are in `builders/tables/`.

Status: working from data to map: the state of every place from 1775 to today; the Old Kingdom around 1900–1904, down to the commune, and the counties, plăși and
towns of 1930 for all territories, and the Habsburg lands from 1775 to 1918 by province and county (districts in Bukovina),
the last two with their borders; the plasă and county of the villages of Wallachia in 1831; the ocol and ținut of those of Moldavia in 1832, and in 1820 without the ținuturi of Tecuci, Covurlui and Tutova; the county of the villages of Bessarabia from 1812 to 1859, with the ocol in 1817 and the police section in 1859, and their volost and județ about 1902; the commune of the villages of Transylvania, Banat, Crișana and Maramureș about 1907, where Romanians lived, and in 1893 for the others; the communes of Bukovina about 1896; every village's commune and county on 15 July 1931, for all territories; and every village's commune, raion and region on the day of the census of 21 February 1956, with raions and regions from 1950 to 1968 where an article of the Romanian Wikipedia states them. Most of Transylvania has no county source yet for 1854–1876.
