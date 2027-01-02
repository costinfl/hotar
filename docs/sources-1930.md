# Sources for the communes of 1930–1931 (looked up 2026-12-26)

Hotar has the counties and plăși of 1930 from RoHGIS, and the communes of 15 July 1931 from the table below.

## Main source: the ministry's table of 1931
*Tablou de regruparea comunelor rurale*, Ministerul de Interne, Direcțiunea Administrațiunii Locale, București, Monitorul Oficial și
Imprimeriile Statului, 1931. Scan by dacoromanica.ro, on
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:1931_-_Tablou_de_regruparea_comunelor_rurale.pdf) (480 pages).

- All 71 counties, in alphabetical order. For each rural commune: its villages, and the village of its seat.
- A supplement (pages 476–479 of the PDF) lists the towns, and the suburban communes with their villages.
- Checks the table offers: communes are numbered within a county; the seat is one of the villages; nearly every county ends with a
  "Recapitulație", the number of its communes and villages.
- **Its date is 1931, not the census day.** The communes are those formed by the law sanctioned on 14 July 1931 and published in
  Monitorul Oficial no. 161 of 15 July 1931. They replaced the communes of the census of 29 December 1930.
- It does not name the plasă.
- Sălciile is commune no. 121 of județul Prahova, with one village (PDF page 306).
- Licence: an official administrative text, not protected by copyright (Law 8/1996, art. 9 b), as the Commons page states.

Legibility: clean 300 dpi scan, printed rulings between the columns. On 14 sample pages a first machine reading gave a known village
name for about two lines in three (311 of 480, headings counted as errors); most of the others are off by a letter or two.

### How it was transcribed
Result: `builders/tables/communes_1931.csv`, one row for each village; `builders/tablou_1931.py` makes `site/data/tablou/1931.json` from it.

1. Each page was read by machine twice (400 and 300 dpi), cell by cell along the printed rulings, and compared with the scan's text layer.
2. The reading that most agree on was kept, helped by the known names of the county. About 4,400 of the 16,040 village names of the main
   table were compared by eye with the scan: all that have no match today, that matched only by a similar spelling, or that only one reading had.
   The supplement was read by eye. The other names were not looked at one by one, so a wrong letter here and there is possible.
3. A place is matched to today's by name, former name or spelling, near the other villages of its commune. 15,739 of 16,387 are matched.
4. Caliacra and Durostor, where Bulgaria renamed most villages in 1942, were matched again from the lists of changes described below.

Names are as printed, also where the print has a slip (*Rârzeiu* for Bârzeiu, *Domniu* for Domnin). One was corrected: commune 100 of Dolj, Măceșu-de-Sus,
lists the village *Măceșu-de-Jos*, though its seat is Măceșu-de-Sus. "Yes" in the column `seat` is missing for 97 communes, whose seat is blank or not
one of the villages listed. Jupalnic (Severin) and Oprișani (Turda) are printed both as rural and as suburban communes; both are kept.

### Caliacra and Durostor: the villages renamed in 1942
An order of the Bulgarian ministry of the interior (no. 2191, published on 27 June 1942) gave most villages new names. The articles of the
Bulgarian Wikipedia on the municipalities list it village by village, with every later renaming, merger and removal and the act behind it.
Old names were followed through those lists to today's village and checked against the other villages of the commune and the border of 1930.
Only the facts are used (which village of today had which name); no text is copied. The lists cite the acts, but the acts themselves were not looked up.

| `match` | Places | Meaning |
|---|---|---|
| `renamed` | 198 | the same village under a new name |
| `merged` | 48 | later merged into another village; it has that village's point, except 4 whose new village was in another commune, or abroad, in 1931 |
| `deserted` | 31 | removed as deserted; no point on the map |

Thirteen matches made earlier from similar names were wrong and are corrected. The numbers above are those of this first reading.

**Second reading** (2026-12-27). The Romanian administration had renamed some villages itself, often by translating the old name:
- From the Bulgarian Wikipedia's article on the village: *Cloșca* is Septemvriiți, *Prisăcani* Pcelarovo, *Bejenari* Bejanovo, *Vânători* Gheneral Kantardjievo.
- From the older name in the municipality's list, near the rest of the commune: *Pârâul-Caprei* ("goat stream", Кечи дереси) is Porucik Kărdjievo, *Mihăileni* (Михал бей) Bojureț, *Lihacova* (Лиляково) Liuleakovo,
  *Rogojuia* Rogozina; *Simionova Serenino* is two villages on one line, now Aleksandăr Stamboliiski (Симеоново) and Sărnino.
- Corrected: *Idris-Cuiusu* was marked deserted, because another village once had the name of its successor; it is Țaricino. *Muncil* is taken for Момчил, deserted by 1963.
- By hand, less sure: *Ștejarul* (Karapelit; both names speak of oaks, and the Karapelit of Constanța was renamed Stejaru too), *Stâna Cadânei* (Zimnița, before Кара къшла), *Rasoviceni* (Gurkovo, which the other villages
  of the commune joined), *Crișan* (Rakovski, the only free village near), *Bucureni* (Kotlenți, before Хош кадем).
- 10 places stay open: *Brâncoveanu*, *Viișoara* and *Petia* in Caliacra (one of them may be Braniște, before Куруджа кьой), and seven of Durostor. *Orta-Mahle* and *Orta-Mahle-Bei* could both be Столник, deserted by 1965.

Articles, all "община", as of these revisions: [Балчик](https://bg.wikipedia.org/w/index.php?oldid=13014404), [Генерал Тошево](https://bg.wikipedia.org/w/index.php?oldid=13014407), [Добрич-селска](https://bg.wikipedia.org/w/index.php?oldid=13018361), [Каварна](https://bg.wikipedia.org/w/index.php?oldid=13000060), [Крушари](https://bg.wikipedia.org/w/index.php?oldid=12915301), [Тервел](https://bg.wikipedia.org/w/index.php?oldid=13000042), [Добрич](https://bg.wikipedia.org/w/index.php?oldid=13018332), [Шабла](https://bg.wikipedia.org/w/index.php?oldid=13018364), [Исперих](https://bg.wikipedia.org/w/index.php?oldid=13018389), [Кубрат](https://bg.wikipedia.org/w/index.php?oldid=13018390), [Алфатар](https://bg.wikipedia.org/w/index.php?oldid=13014394), [Главиница](https://bg.wikipedia.org/w/index.php?oldid=13014395), [Дулово](https://bg.wikipedia.org/w/index.php?oldid=13018354), [Кайнарджа](https://bg.wikipedia.org/w/index.php?oldid=13018346), [Силистра](https://bg.wikipedia.org/w/index.php?oldid=13014398), [Ситово](https://bg.wikipedia.org/w/index.php?oldid=12998253), [Тутракан](https://bg.wikipedia.org/w/index.php?oldid=12998252).
To check against, not seen: N. Michev and P. Koledarov, *Речник на селищата и селищните имена в България 1878–1987*, Sofia 1989.

### Bessarabia: the villages renamed or merged since 1945
*Молдавская ССР: Административно-территориальное устройство*, the official handbook of the Presidium of the Supreme Soviet, state on
1 April 1988, Chișinău 1988 ([scan](https://archive.org/details/moldavskaia_ssr_1988_god)), lists the settlements renamed from 1945 to 1988
(pp. 140–144) and those merged or removed from September 1957 to 1988 (pp. 145–163). Both lists were read by eye.
Only the facts are used; neither the scan nor its text is republished. It is silent on places removed before September 1957 and on Ukraine.

| `match` | Places | Meaning |
|---|---|---|
| `renamed` | 28 | the same village under a new name, by the handbook; some have since taken another or the old name again |
| `merged` | 74 | later merged into another village, by the handbook; it has that village's point, except 8 whose new village was in another commune in 1931 |
| `deserted` | 13 | removed by the handbook without a successor; no point on the map |
| `part` | 27 | two entries of 1931 (*-Sat* and *-Târg*, *-Noui* and *-Vechi*) are one village today |
| `far` | 5 | the same name, but today's point is 11 to 32 km from the rest of the commune |
| `by hand` | 139 | no list says so: a village within about 7 km (most within 4), or for single-village communes elsewhere in the county, has the same name in another form, often the Russian one (*Vladimirești*, Vladimireuca; *Cepcui*, Cupcui). The least certain group |

The figures are for this step only. Of the 266 places linked or corrected, 261 lie in the county of 1931 on the map of 1930; the other 5 are near a border or
have a doubtful point in today's data. Four older matches were wrong: *Izvoare* (Braniștea) and *Ștefănești* (Baimaz) have no match now, *Valea Perjei*
(Ecaterineanca) and *Mărculești-Sat* have another. 261 places of the nine counties stay open: hamlets and estates (*Conac Mimi*, *Cuza-Vodă*), monasteries, and names
that fit two villages (*Rediu*). Those now in Ukraine are the next step:

### Southern Bessarabia: the villages renamed in 1945
Two official sources, used for facts only:
- the decree of the Presidium of the Supreme Soviet of the Ukrainian SSR of 14 November 1945 on names in the Izmail region (Відомості Верховної Ради УРСР 1947, no. 3–4,
  pp. 11–18; [text](https://uk.wikisource.org/wiki/Категорія:Ізмаїльська_область), public domain): old and new name of 169 villages, by district and village council;
- *Українська РСР. Адміністративно-територіальний поділ*, state on 1 September 1946, Kyiv 1947 ([scan](https://archive.org/details/ukrajinska-rsr-administraryvno--terytorialnyj-podil_1947)):
  every village and hamlet that existed then.

Doubtful cases were checked in the Ukrainian Wikipedia's articles on the villages. In Cetatea Albă, Ismail and the Ukrainian part of Tighina 36 places got a match:
24 renamed, 6 under their old name, 5 by hand (*Bogdana Hajdău*, Богданівка) and 1 merged. The matches made earlier in Cetatea Albă and Ismail were compared with the decree,
and ten were wrong: *Bairamcea* stood on Paris, *Sărata* on Bairamcea, *Friedenstal* on New Friedenstal, *Slobozia* on Caiabei, *Vozneșeni* on Tvardița-Nouă and *Strasburg* on
another village; *Brieni*, *Hofnungstal*, *Aprodul Purice* and *Cuhuriui* have no match now. All 42 places linked or moved lie in the county of 1931 on the map of 1930.

54 places of Cetatea Albă and Ismail and 67 of Tighina stay open. About 20 of them are renamed in the decree (*Neufeld*, Нове Поле; *Frumușica-Nouă*, Краснянка; *Halle*, Алісівка) but
no village of that name is there today; what became of them was not found then; the third reading below has some of them.

### The rest of Romania: misprints, and villages merged later
830 places of the other counties were open, and 292 stood only on a place of the census of 1956 that has no village today. Both were gone through (2026-12-27):
- **Misprints and old spellings** (268 `spelling`): *Zladna* is Zlatna, *Urișov* Urișor, *Rolbav* Rotbav. The village of today is the most similar one that no other place
  of the table has, near the other villages of the commune; for a commune of one village, in the county of 1930. Each was read by eye, and unclear ones were left.
- **Renamed or merged after 1956**: carried over from the census of 1956 ([sources-1950-1968.md](sources-1950-1968.md)). A merged village has the id of the other one only if both
  were in one commune in 1931. The others have none, so 54 places lost the temporary id they shared with the census.
- **Merged before 1956**: nine from the histories of the communes in the Romanian Wikipedia (*Cerchezești-Lahovari*, Borzești; the five hamlets of Fundulea).
- **Two communes, one village today** (`part`): Pojejena-de-Jos and -de-Sus, Berivoii-Mari and -Mici, Voivodenii-Mari and -Mici, Chendul-Mare and -Mic, Cenadul-Mare and -Vechiu.

### Transylvania and the suburbs
Coriolan Suciu, *Dicționar istoric al localităților din Transilvania*, Editura Academiei, Bucharest, vol. I (A–N) and II (O–Z, 1966–1968; biblioteca-digitala.ro) gives for each village
its older names and, where it was joined to a town, which one. The open places of the 23 counties it covers were looked up in it (2026-12-27); only these facts are used, and
neither the scan nor its text is republished.
- **Older names**: *Schöndorf* is Frumușeni, *Regele Carol* (Arad) Răpsig, *Regina Maria* (Bihor) Avram Iancu, *Unguraș* (Sălaj) Românași.
- **Suburbs and joined villages**: the first 50 places are in `builders/tables/joined_1931.csv` with the place they joined and the source (Suciu with the page; for Suceava, Brăila, Craiova,
  Baia Mare and Bocșa the town's article in the Romanian Wikipedia). They keep an id of their own, since they were communes of their own in 1931, and a note says "Later joined to Sibiu (Suciu I, p. 276)."
- **Older matches corrected**: *Alma* (Târnava Mare) is Alma Vii, *Borș* (Bihor) Borș and not Borșa, *Câmpani* (Bihor) Câmpani de Pomezeu, *Gurbești* (Bihor) the one near Spinuș,
  *Vălișoara* (Hunedoara) the one near Deva. In each case the table lists both places.
- **Second reading** (2026-12-27), of the 46 places of these counties still open or merged without saying where:
  - *Ciunga* (Alba) is Uioara de Jos, *Bișa* (Târnava Mare) Stejărenii, until 1964 Beșa, and Sălaj's *Poptelec* is Popeni; the place it had is *Popteleac* in Someș. *Oarda-de-Jos*
    (Alba) is part of Oarda; it stood on Uioara de Jos. *Petribaca* (Turda) is Petrilaca. No. 152 of Arad is one commune, Revetiș, with the villages Revetiș and Cociuba.
  - By hand: *Cătunul Boziaș* (Caraș) is Baziaș, a hamlet of Socol; *Bănești* (Bihor) Benești; the second *Dobeni* of Odorhei (no. 50, printed so) Doboșeni, which the table lacks otherwise.
  - 24 villages of Suciu and the lists of 1956 were merged by the law of 1968; its annex says into which. They are in `joined_1931.csv`, with two more: *Colonia Mică* (Gelu) and *Sânpetrul-Nou*
    (Sânpetru Mare), and *Tufări-Comarnic* (Orșova).
  - 11 stay open. Suciu gives *Regele Ferdinand* (Bihor) as the name of Cauaceu in 1930, but the table lists *Canaceu* too; *Cădaciu* (Odorhei) is two villages, -Mare and -Mic; *Vulcez* and
    *Goizești* are in Suciu without their fate; *Oladova*, *Principele Mihai*, *Chiniș*, *Cuntău* and the hamlets *Tufeni*, *Săpoaia* and *Sever Bocu* are not in it.
- **The Old Kingdom counties, second reading** (2026-12-27), with the settlements of 1904, the dictionary of 1898–1902 and the annex of the law of 1968:
  - Most open names were misprints or misreadings of a settlement of 1904 that no other row had, near the other villages of the commune: *Olbești* is Oblești, *Gârcica* Gîrcea. They are `spelling`;
    a name with a word more or less is `longer name` (*Piteșteanca*: Piteșteanca-Polcești).
  - **Two villages on one line.** The table often prints two villages as one (*Rătești Tigveni*, *Higiu-Ursoaia*, seat *Pârlita-Cănești*). Where both are known places nearby and neither was in another row,
    each has its own row now: 32 lines, 14 of which had been matched to one of the two. The seat is given to the half with the commune's name. *Umbrăreștii-Tămășeni* stays one: Tămășeni is not found.
  - Corrected: *Reghinești* (Buzău) is Răghinești; the place it had is *Beșhi*, printed so for Beșlii. *Bărăști* in the two communes of Olt is Bărăștii de Cepturi and Bărăștii de Vede, not the Bărăști near Colonești.
  - 25 villages were merged into another by the law of 1968, nearly all into one of another commune (`joined_1931.csv`). Those that are settlements of 1904 keep that id, and so their place on the map.
  - By hand: *Mierlești* (Argeș; Miulești), *Valea-din-Dărăt-Mică* (Valea Îndărăt), *Biserica Zătreni* (Zătreni), *Popești Conduratu (Sârbi)* (Popeștii-Pavlicheni), *Slobozia-Sărata* (Slobozia Hănești).
  - Left open: hamlets and quarters no source has (*Ciupa-de-Jos*, *Bela*), stations, estates and colonies (*Gara Suzana*, *Ion Lahovari*), villages of colonists named after the royal family, and names with
    several candidates (*Vida*, *Poenari Spiridon*, *Grebănuț*).
- **Bessarabia and Bukovina, second reading** (2026-12-27), against the villages of Moldova and Ukraine that no row of the table had:
  - Misprints and spellings (*Pidecăuți* is Piedicăuți, *Căetu* Cîietu, *Bolbocii* Bulboci); halves of one village of today, which are `part` (*Mămăești-Noui* and *-Vechi*, *Lucavățul-de-Jos* and *-Sus*,
    *Secureni-Sat*); and two villages on one line (*Botușanița cu Gropeni*).
  - Wikidata puts several villages of raionul Fălești and Borogani at a wrong point, 20–30 km away. *Musteața*, *Cozmenii-Vechi*, *Congazul-Mic* and *Dediulești* were matched by their name and by their neighbours in the
    handbook of 1988, not by distance.
  - Joined to a town or village since: *Sadagura*, *Rohozna*, both *Jucica*, both *Lențești* and *Șerbăuții-de-Jos* to Cernăuți, *Crasna Putnei* to Crasna (both from the Ukrainian Wikipedia), *Buninți* to Mihoveni (Romanian Wikipedia).
    *Moara-Nouă* is the old name of Maramonovca (English Wikipedia), *Trestiana* of Dimca (Romanian Wikipedia).
  - Corrected: *Zelena* (Hotin) was given to Teiul Verde, 55 km from Medveja, its neighbour; *Albineț* is Albinețul Vechi, and *Albineștii-Noui* Albinețul Nou; Berhomet on the Prut is *Berhamutele p. Prut*, so *Seliștea* (Cernăuți) is
    open again; *Darabani* and *Anadoli* (Hotin) are one village today.
  - By hand, less sure: *Cartineni* (Coritnoe), *Hiliuța pe Prut* (Hlinița), *Vintileanca* (Viteluvca), *Zadobreni* (Zadobruvca), *Bording* (Burdiug), *Glina-Mare* (Hlinaia), *Brezent* (Bezeni), *Chiselar* (Cîzlar), *Peceșteni* (Peciște), *Nicolăești* (Nicolaevca), *Alexieni* (Alexeevca).
  - Left open: estates (*Conac …*), monasteries, stations, colonies named after the royal family, and names with two candidates (*Rediu*: de Jos or de Sus; *Cornești-Gara*; *Medveja-Mică*).
- Outside Transylvania the histories of the communes gave a few more: *General-Averescu* is Urecheni, *Vornicu Mărgineanu* I. L. Caragiale, *Găgeanu* Cochirleanca.

- **Old suburbs on the map** (2026-12-27): `builders/tables/quarters.csv` has 53 settlements of 1904 that are quarters of a town of today: *Militari*, *Băneasa*, *Colentina* and 11 more of Bucharest,
  *Copou*, *Galata* and *Socola* of Iași, *Găvana* of Pitești. The source is Wikidata, where the quarter has an item (and a position close by, if it gives one), or the town's article in the Romanian Wikipedia.
  *Herăstrău*, *Pipera*, *Plumbuita*, *Craiovița* and *Romanești* are not in it: neither source says it clearly.

The spellings that stay unread were compared with the scan and are printed so (*Chiniș*, *Cuntău*).

Five more were corrected after [issue 1](https://github.com/costinfl/hotar/issues/1): *Tăut* and *Tăuteu* (Bihor) were swapped, *Lița* (Teleorman) had the place
of Lisa, *Brusturi* (Bihor) that of a hamlet of Finiș first listed in 1956 (Suciu), and *Văcărești* (Gostinari, Ilfov) that of the one at Bucharest; it and
*Gostinari Belu*, open until then, are the two villages of that commune in the dictionary of 1898-1902.

The footnotes of the [volume of 1941](sources-1938-1950.md) say which places were renamed or part of another village by then (*Indicatorul 1943, notes*). A place
that joined a village of its own commune has that village's id; for the others `joined_1931.csv` says where they went.

508 places have no match now. 214 of them are explained (153 merged, mostly into another commune, 61 deserted). Most of the other 294 are hamlets, estates and stations.

**Third reading** (2026-12-31), of the 402 places still open, one by one, by Claude and not by a person: 48 are settled. A doubtful place stays a gap.
- **Renamed**, by the Romanian Wikipedia or Wikidata's older names: *Neculai Fleva* is Socariciu, *Regina Maria* (Tulcea) Horia, *Carol I* (Tutova) 1 Decembrie, *Principele Mihai* (Satu Mare) Traian,
  *Iuliu Maniu* (Brăila) Vameșu, *Cuza-Vodă* (Ismail) Alexandru Ioan Cuza. *Ion Lahovari* (Ialomița) is Tudor Vladimirescu, which the volume of 1941 lists as Ion-Lahovary.
- **Spellings and shorter names**: *Pâlma* is Pâhna, *Dănrăi* Dăncăi, *Tafu* Țifu, *Gâgânul* Găgîi; *Rădoeștii-de-Jos* is Rădoiești-Vale (dictionary of 1898–1902).
- **Two villages on one line**: *Biserica-Slănicel* (Bacău), *Ardeluța-Brateș* (Neamț), *Florești-Slobozia* (Putna).
- **Corrected**: *Șușița* near Grozești (Mehedinți) is the village of that name; the *Sușița* of Ionești (Gorj), which stood on it, is Gura Șușiței.
- **German colonies of Bessarabia**, with the [pages of the Bessarabiendeutscher Verein](https://www.bessarabien.de/geschichte/heimatgemeinden-in-bessarabien/), which give the later name: *Râileni* (Reulingen) is Iuriivka;
  *Benkendorf*, *Camciatca*, *Lunga*, *Blumental* and *Arsa Germană* are part of a village of their commune; *Parușeni*, *Fundul-Sărățichei* and *Șabolat* joined one of another commune (`joined_1931.csv`).
  *Inculțenii-Noui* stays open: the village those pages name is 22 km from its commune.
- **Deserted**: *Frumușica-Nouă*, *Hofnungstal* and *Cantemir*, emptied in 1946 for the Tarutino training ground ([Bessarabia Inform](https://bessarabiainform.com/2019/05/tsentr-etnograficheskogo-turizma-frumushika-nova-v-tarutinskom-rajone-selo-vozrozhdennoe-lyudmi-zabytoe-vlastyami/)); *Halle* and *Catlabug*, by the pages of the Verein.
- Left open: estates (*Conac …*), monasteries, stations, colonies named after the royal family, and names with several candidates.

**Fourth reading** (2027-01-02), of the 354 places still open, by Claude and not by a person: 60 are settled, 54 of them in Bessarabia and northern Bukovina. The source is the Romanian
Wikipedia (dump of December 2026): its articles on the plăși of Bessarabia, for example [Plasa Căinari](https://ro.wikipedia.org/wiki/Plasa_Căinari,_județul_Tighina), list the villages
of 1925-1938 with their present name, and many articles on villages give the name between the wars.
- **Renamed: 22**, and two under their own name. *Oituz* is Chirilovca, *Chirutnea* Corten, *General Poetaș* (Soroca) Cureșnița, *Cotul Sandagiului* Bulhac, *Hanul-Vechi* Hansca, *Gura Văilor* Ielîzavetivka.
- **Merged: 25**, for example *Cartușa* into Durlești and *Hajdeu-de-Jos* into Hajdeu de Sus. One that older lists have as a village of its own keeps its own place (`joined_1931.csv`).
- **Deserted: 11**, for example *Heredeuca*, struck off the register in 1999.
- *Hansca* and *Boroseni* have a point in today's data that is some 20 km or more off; so has probably *Hîncești* (Fălești).
- **Not followed**, because an official source says otherwise: *Cașpalat* as Novi Kaplany (by the decree of 1945 that is *Cuza-Vodă*, and Кашпалат became Рожевий) and *Strâmba* as Corlăteni
  (the handbook of 1988 has it merged with Singureni in 1966). *Strâmba-Nouă* stays open with it. *Ștefănești* (Baimaz), *Inculțenii-Noui* and *Gavrilovca* in Sîngerei lie too far away.
- *Traian* (Lăpușna) and *Principesa Elena* (Tălăeștii-Noui) are both Pervomaiscoe today.

### Checked against the printed totals
For 60 of the 71 counties the communes and villages equal the "Recapitulație". For the others the rows were counted again on the scan, and they
stay as printed in the table; the printed total seems to be wrong:

| County | Villages listed | Printed total | | County | Villages listed | Printed total |
|---|---|---|---|---|---|---|
| Argeș | 512 | 514 | | Putna | 229 | 228 |
| Botoșani | 227 | 229 | | Râmnicu Sărat | 240 | 241 |
| Dâmbovița | 369 | 370 | | Storojineț | 66 | 65 |
| Ilfov | 409 | 404 | | Tighina | 245 | 252 |
| Mehedinți | 411 | 410 | | | | |

Muscel has 80 numbered communes and a printed total of 79; Prahova 158 and 157. The supplement has 171 towns and 85 suburban communes, as printed,
and 141 villages where its total says 140.

## For checking
*Recensământul general al populației României din 29 decemvrie 1930*, on the Internet Archive (`recensamantul-romaniei-din-1930-vol.-N`).
Volume II lists every village by plasă, without its commune; volumes I, III and IX have village tables too. No volume has a column for
communes. Volume VIII was not found.

## Not used
| Source | Why |
|---|---|
| *Indicatorul statistic al satelor și unităților administrative din România*, 1932 | results of the 1930 census; no scan found |
| *Indicatorul localităților din România*, 1943 | the census of 6 April 1941; biblioteca-digitala.ro refuses automated downloads, [the public library of Soroca has the whole volume](https://bp-soroca.md/soroca/Indicatorul%20localitatilor%20din%20Romania%201941.pdf) (1,074 pages, with a rough text layer): see [sources-1938-1950.md](sources-1938-1950.md) |
