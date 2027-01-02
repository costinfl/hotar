# Notice: code and data licences

**Code** is dedicated to the public domain under [CC0 1.0](LICENSE).

**Data** keeps the licence of its source. Every claim names its source, and every source its licence. Data under
different licences is never mixed in one published file: each source has its own folder under `site/data/`.

## Published

A folder is published only if it is in this table; `tests/build.test.mjs` checks it.

| Folder | Source | Licence | Notes |
|---|---|---|---|
| `rohgis/` | RoHGIS (rohgis.ro): settlements 1904–1913; counties and plăși of 1930 | CC BY 4.0 | attribution; taken from gitlab.com/m8ro/rohgis, not from the older CC BY-SA copy on geo-spatial.org |
| `dictionary/` | *Marele dicționar geografic al Romîniei*, 1898–1902, articles as split by Marius Comper | CC BY 4.0 | see below |
| `wikidata/` | Wikidata | CC0 1.0 | |
| `histogis/` | HistoGIS, Austrian Academy of Sciences: counties and seats 1815–1854, Bukovina's districts 1868–1918 | CC BY 4.0 | histogis.acdh.oeaw.ac.at |
| `ohm/` | OpenHistoricalMap | CC0 1.0 | unless an element is tagged otherwise; the builder stops if one is |
| `census/` | Census of 21 February 1956, Direcția Centrală de Statistică; scan at the Central University Library of Cluj (dspace.bcucluj.ro/handle/123456789/164628) | CC0 1.0 | our own transcription of facts only: which village was in which commune, raion and region. The scan, its text and its population figures are not republished. Villages renamed or merged later were looked up in the decree 799/1964 and the law 2/1968 (official texts, not protected), the Romanian Wikipedia, Suciu's dictionary and D. and E. Ghinea's *Localitățile din România* (2000) (facts only) |
| `trudy/` | I. N. Halippa, *Роспись землевладения и сословного строя населения Бессарабии по данным переписи 1817 года*, Труды Бессарабской губернской ученой архивной комиссии III, Chișinău, 1907 (public domain); scan at archive.org/details/trudy04unkngoog | CC0 1.0 | our own transcription of facts only: which settlement was in which ținut and ocol |
| `tyragetia/` | Dinu Poștarencu, *Organizarea administrativ-teritorială a Basarabiei în perioada țaristă*, Tyragetia III [XVIII], nr. 2, 2009, p. 203–212 | CC0 1.0 | our own list of facts only: the names of the counties of 1812–1859 and the days on which they changed; nothing of the text. The villages of each follow from the census of 1817, the map of 1829, the survey of 1827 and the list of 1859 |
| `piadyshev/` | V. P. Piadyshev, *Генеральная карта Бессарабской области*, St Petersburg, 1829 (public domain); scan at archive.org/details/dr_generalnaia-karta-bessarabskoi-oblasti--s-pokazaniem-pochtovykh-i-bolshikh-11233018 | CC0 1.0 | our own list of facts only: which place is inside which ținut's border. The image of the scan has its own terms (CC BY-NC-SA 3.0, David Rumsey Map Collection) and is not here |
| `budjak/` | *Статистическое описание Бессарабии собственно так называемой, или Буджака* (survey of 1822–1828), Akkerman, 1899 (public domain); scan at archive.org/details/statisticheskoeopisaniebessarabiisobstve80 | CC0 1.0 | our own list of facts only: which settlement was in which ținut |
| `vsori/` | *Военно-статистическое обозрение Российской империи* XI, 3: *Бессарабская область*, St Petersburg, 1849 (public domain); scan at dacoromania.net | CC0 1.0 | our own list of facts only: the uezd of the places in two lists |
| `anrm/` | Agenția Națională a Arhivelor (Chișinău), fond 211, inventory 17: *Parohiile din județul Cahul*, 1833–1856; PDF at doc.arhiva.gov.md | CC0 1.0 | our own list of facts only: the names of 42 villages with parish registers in Cahul county |
| `spiski/` | *Списки населенных мест Российской империи: Бессарабская область*, St Petersburg, 1861 (public domain); scan at archive.org/details/spiskinaselennyhmestrossijskojimperiis70 | CC0 1.0 | our own transcription of facts only: which settlement was in which uezd and police section |
| `arbore/` | Zamfir C. Arbore, *Dicționarul geografic al Basarabiei*, Bucharest, 1904 (public domain); scan at archive.org/details/dictionarul-geografic-al-basarabiei-1904 | CC0 1.0 | our own transcription of facts only: which settlement was in which volost and județ. The articles are not republished; 9 settlements were settled with facts from articles of the Romanian Wikipedia |
| `catagrafie/` | *Catagrafia obștească a Țării Românești din 1831*, ed. I. Donat, I. Pătroiu, D. Ciobotea, Craiova, 1999; scan at archive.org/details/catagrafia-tarii-romanesti-din-1831 | CC0 1.0 | our own transcription of facts only: which village was in which plasă and county. The books are modern editions, so their text, their tables, their scan and their figures are not republished; estates, owners and families are not in this repository; 20 villages were matched with facts from articles of the Romanian Wikipedia |
| `demeter/` | Gábor Demeter, [GISta Hungarorum](https://www.gistory.hu/g/en/gistory/index) | CC BY 4.0 | the Hungarian names, districts and counties of the settlements of 1910 in today's Romania; published with his permission of December 2026. His coordinates and his other data are not republished |
| `dvorzsak/` | Dvorzsák János, *Magyarország helységnévtára*, vol. II, Budapest, 1893 ([scan](https://archive.org/details/magyarorszghel01dvor) at the Internet Archive) | CC0 1.0 | our own transcription of facts only: the communes that `togan/` does not have, with their district and county, in 1893. The scan, its text and its population figures are not republished |
| `togan/` | Silvestru Moldovan, Nicolae Togan, *Dicționarul numirilor de localități cu poporațiune română din Transilvania, Banat, Crișana și Maramurăș*, 2nd ed., Sibiu, 1919 ([scan](https://dspace.bcucluj.ro/handle/123456789/87344) at the university library of Cluj) | CC0 1.0 | our own transcription of facts only: which place was a commune, of which kind, district and county, about 1907. The scan, its text and its population figures are not republished |
| `grigorovitza/` | Em. Grigorovitza, *Dicționarul geografic al Bucovinei*, Bucharest, 1908 (public domain); scan at archive.org/details/dictionarul-geografic-al-bucovinei-grigorovitza-emanuil-bucuresti-1908 | CC0 1.0 | our own transcription of facts only: which place was a commune, of which kind and in which district, and which hamlets it had, about 1896. The articles are not republished |
| `istrati/` | *Catagrafia fiscală a Moldovei din anul 1831*, 2009, and *Catagrafia fiscală a Moldovei din anul 1820*, 2011, both ed. Corneliu Istrati, Iași, Editura Universității „Alexandru Ioan Cuza”; scan of both at archive.org/details/istrati-corneliu-catagrafia-fiscala-a-moldovei-din-anul-1820_202602 | CC0 1.0 | our own transcription of facts only: which village was in which ocol and ținut. The books are modern editions, so their text, their tables, their scan and their figures are not republished; taxpayers and their numbers are not in this repository; 6 villages were matched with facts from articles of the Romanian Wikipedia |
| `tablou/` | *Tablou de regruparea comunelor rurale*, Ministry of the Interior, Bucharest 1931; scan by dacoromanica.ro on Wikimedia Commons (File:1931_-_Tablou_de_regruparea_comunelor_rurale.pdf) | CC0 1.0 | an official administrative text, not protected by copyright (Law 8/1996, art. 9); our own transcription of facts: which village was in which commune and county. The scan is not republished. For Caliacra and Durostor, which village of today had which name was looked up in the Bulgarian Wikipedia, and for Bessarabia in the official handbook of the Moldavian SSR of 1988, the Ukrainian decree of 14 November 1945 and the Ukrainian handbook of 1947 and the Romanian Wikipedia, and for the rest of Romania in the decree 799/1964, the law 2/1968, the Romanian Wikipedia and Coriolan Suciu's *Dicționar istoric al localităților din Transilvania* (1966–1968) (facts only, no text; [docs/sources-1930.md](docs/sources-1930.md)) |
| `indicator/` | *Indicatorul localităților din România. Datele recensământului general din 6 aprilie 1941*, Institutul Central de Statistică, Bucharest 1943 ([scan](https://bp-soroca.md/soroca/Indicatorul%20localitatilor%20din%20Romania%201941.pdf) at the public library of Soroca) | CC0 1.0 | our own transcription of facts only: which village was in which commune and county. The scan, its text and its population figures are not republished |
| `law/` | Law 2/1968 on the administrative organisation of the territory, as published on 20 December 1968 (Buletinul Oficial 163-165) and 27 July 1981 (Buletinul Oficial 54-55); read on ilegis.ro and lege5.ro; decrees of the Council of State that changed it (16 of 1970–1981), read on lege5.ro or in Buletinul Oficial; for 287/1977 the newspaper Clopotul 4323/1977 and Ghinea's *Localitățile din România* (2000); 187 decrees, laws and ordinances of 1981–2022 that changed it, read on lege5.ro, each named in `since-1981.json` | CC0 1.0 | an official text, not protected by copyright (Law 8/1996, art. 9); our own transcription of facts: which village was in which commune, town and county. The text of the law and the pages of the two sites are not republished |
| `rowiki/` | Romanian Wikipedia, the articles on communes, on the regions of 1950-1968, and on the ținuturi and counties of 1931-1950; the claims name the article and revision | CC BY-SA 4.0 | only the raion, the region and the years are taken; also `builders/tables/rowiki_1950.csv` `regions.csv` and `tinuturi.csv` |
| `varga/` | Árpád E. Varga, *Erdély etnikai és felekezeti statisztikája 1850–1992*, Helységnévtár ([PDF](https://www.kia.hu/kiakonyvtar/konyvtar/erdely/erdstat/hnevtar.pdf)) | CC0 1.0 | the licence is that of our list: our own transcription of facts only: which village was in which unit in the descriptions of 1839 and 1840, the censuses of 1850, 1857, 1880, 1890, 1900, 1910, 1941 and 1966, the gazetteers of 1863 and 1873 and the registration of 1920. The author's work is protected: its text, its notes on names and languages and its figures are not republished; also `builders/tables/varga.csv`, `varga_1839.csv`, `varga_1850.csv`, `varga_1880.csv` and `varga_1910.csv` |
| `base/` | Natural Earth: rivers, lakes, coast; today's borders of Romania's neighbours (its version for Ukraine, with Crimea in Ukraine) | public domain | |
| `curated/` | claims read by hand in books and on web pages | CC0 1.0 | each claim cites its source; no text is copied |

`links.json` (which entries of two sources are the same place) is our own work, CC0 1.0.

**The dictionary.** The book is in the public domain. Its articles were split and published by **Marius Comper**,
[Satul tău la 1900](https://mariuscomper.uk/satul-tau-la-1900/), under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) (site-wide terms: mariuscomper.uk/ai/). Only the names, plasă,
commune and county were extracted, with the volume and page; the texts of the articles are not republished.

The map can also show tiles of [OpenStreetMap](https://www.openstreetmap.org/copyright) (© OpenStreetMap contributors),
only when the visitor asks for them. Leaflet (BSD 2-Clause) is in `site/vendor/leaflet/`.

## Not published yet

| Source | Licence | State |
|---|---|---|
| A. Nacu, plăși 1938, 1943 and c. 1848 (Harvard Dataverse) | not confirmed | the author has been contacted |
| Harvard Imperiia | not confirmed | check the terms |

Sources that are not confirmed may be used locally, in the git-ignored `store/`, with `python builders/build.py --local`.
They do not reach the repository, the workflow artifacts or the site until this file records a licence.

## Corrections and removal

This project is independent and not affiliated with any of these sources. If a source's owner asks us to correct or remove
data, we will. [Open an issue](https://github.com/costinfl/hotar/issues/new).

`links.json` holds links between places. For the suburbs that are quarters of a town today it uses facts from Wikidata (CC0 1.0), the articles on towns and villages in the Romanian Wikipedia, Suciu's and Ghinea's dictionaries (facts only, no text); each link names its source.
