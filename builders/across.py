"""Places whose point falls on the wrong side of a border drawn by OpenHistoricalMap or HistoGIS (issues 10, 12 and 13).

A directory of the time, read by Varga E. Árpád, says on which side each was. In the tests against the drawn borders such a place
counts as a village near it on the right side; the note of the claim says so. Its point on the map is not changed.
Only points near a border are here, and one that is wrong in Wikidata. Where a source really has the place in another
unit, both stay: docs/sources-1850-1873.md."""
ACROSS = {  # place: (its neighbour, the neighbour's name, why)
    "siruta:53238": ("siruta:51895", "Maciova", "the gazetteers of 1863 and 1873 and the censuses have it in Krassó, and the censuses of Transylvania of 1850 and 1857 do not have it"),
    "siruta:51065": ("siruta:52927", "Padina Matei", "the descriptions of 1839 and the gazetteers of 1863 and 1873 have it in the county of Krassó, not in the regiment"),
    "siruta:57369": ("siruta:57396", "Cara", "it is in Hungary's census of 31 January 1941"),
    "siruta:58437": ("siruta:58400", "Mănăstireni", "it is in Romania's census of 6 April 1941"),
    "siruta:56595": ("siruta:56611", "Dângău Mare", "it is in Romania's census of 6 April 1941"),
    "siruta:31903": ("siruta:31896", "Hotar", "it is in Romania's census of 6 April 1941"),
    "siruta:107029": ("siruta:107010", "Ardusat", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Szatmár"),
    "siruta:137498": ("siruta:136740", "Mihăieni", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Közép-Szolnok"),
    "siruta:107261": ("siruta:107243", "Bicaz", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Közép-Szolnok"),
    "siruta:138798": ("siruta:138789", "Săcășeni", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Közép-Szolnok"),
    "siruta:138994": ("siruta:138958", "Giorocuta", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Közép-Szolnok"),
    "siruta:138930": ("siruta:138958", "Giorocuta", "the descriptions of 1839 and the gazetteer of 1863 have it in the county of Közép-Szolnok"),
    "siruta:138985": ("siruta:138958", "Giorocuta", "it lies between Chegea and Supuru de Sus, which the descriptions of 1839 have in the county of Közép-Szolnok"),
    "siruta:106791": ("siruta:108847", "Coruia", "the descriptions of 1839 and the gazetteer of 1863 have it in Kővárvidék"),
    "siruta:31413": ("siruta:141367", "Fufez", "the census of 1850 and the gazetteer of 1863 have it in Transylvania, the latter in the county of Kraszna"),
    "siruta:147768": ("siruta:147740", "Iedu", "it was a village of Bukovina"),
    "siruta:38198": ("siruta:38189", "Călinești", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:38223": ("siruta:38189", "Călinești", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:38170": ("siruta:38205", "Pârâu Negru", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:146682": ("siruta:38205", "Pârâu Negru", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:148952": ("rohgis:006437", "Meningeni", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:150659": ("siruta:151237", "Vulturești", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:147474": ("siruta:147492", "Podeni", "the census of 1941 calls it Bunești-Bucovina; the other Bunești, on the Romanian side, is Șes today"),
    "siruta:147508": ("siruta:147517", "Uncești", "it is Bunești of the Romanian side: the map of 1904 and the census of 1832 have it in Moldavia, not in Bukovina"),
    "siruta:151200": ("siruta:151237", "Vulturești", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:121377": ("siruta:121359", "Bicazu Ardelean", "the descriptions of 1839 and the census of 1850 have it in the seat of Csík, with Bicazu Ardelean"),
    "siruta:86160": ("siruta:86142", "Tulgheș", "Suciu's dictionary of the places of Transylvania has it as a hamlet of Tulgheș"),
    "siruta:41015": ("siruta:41006", "Fundata", "Suciu's dictionary of the places of Transylvania has it as a hamlet of Fundata"),
    "siruta:124607": ("siruta:124590", "Neagra", "the map of 1904 has it in Romania, not in Transylvania"),
    "rohgis:008537": ("siruta:23831", "Hârja", "the map of 1904 has it in Romania, not in Transylvania"),
    "siruta:146361": ("siruta:146806", "Adâncata", "the ministry's table of communes of 1931 has it in the county of Dorohoi, which was not in Bukovina"),
    "katottg:UA73060430090050842": ("rohgis:006338", "Mamornița", "the map of 1904 has Mamornița, 0.7 km away, in Romania, not in Bukovina"),
    "katottg:UA73060550050080352": ("katottg:UA73060530050040211", "Tureatca", "the map of 1904 has Sinăuți, 0.8 km away, in Romania, not in Bukovina"),
    "siruta:146334": ("siruta:146806", "Adâncata", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:150515": ("siruta:149691", "Panaci", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:147795": ("siruta:147857", "Sasca Mică", "the map of 1904 has it in Romania, not in Bukovina"),
    "rohgis:006829": ("siruta:147900", "Chiril", "the map of 1904 has it in Romania, not in Bukovina"),
    "rohgis:006400": ("katottg:UA73060530050040211", "Tureatca", "the map of 1904 has it in Romania, not in Bukovina"),
    "siruta:176631": ("siruta:176622", "Măicănești", "the census of 1831 and the map of 1904 have it in the county of Râmnicu Sărat"),
    "siruta:43527": ("siruta:43518", "Băndoiu", "both are in the commune of Mărașu, between the arms of the Danube on the side of Brăila"),
    "siruta:43545": ("siruta:43518", "Băndoiu", "both are in the commune of Mărașu, between the arms of the Danube on the side of Brăila"),
    "cuatm:1715200": ("cuatm:1743000", "Văleni", "its point is rounded and it lies east of the Prut"),
    "cuatm:4320000": ("cuatm:4320002", "Unteni", "its point is rounded and it lies east of the Prut"),
    "cuatm:5720000": ("cuatm:5720001", "Nicolaevca", "its point is rounded and it lies east of the Prut"),
    "ekatte:14653": ("ekatte:62788", "Rogacevo", "the ministry's table of communes of 1931 has it in Romania"),
    "ekatte:38296": ("ekatte:30689", "Zebil", "the ministry's table of communes of 1931 has it in Romania"),
    "ekatte:39459": ("ekatte:99958", "Albena", "the ministry's table of communes of 1931 has it in Romania"),
    "ekatte:49518": ("ekatte:06389", "Brenița", "the ministry's table of communes of 1931 has it in Romania"),
    "ekatte:61875": ("ekatte:30689", "Zebil", "the ministry's table of communes of 1931 has it in Romania"),
    "ekatte:72337": ("ekatte:06389", "Brenița", "the ministry's table of communes of 1931 has it in Romania"),
    "katottg:UA73060010020055327": ("katottg:UA73060430050054014", "Horbova", "the map of 1904 has it in Romania, not in Bukovina"),
    "cuatm:5318000": ("cuatm:5335000", "Negrea", "the official list of 1859 has it in the Russian Empire, so it was not in the part given to Moldavia in 1856"),
    "katottg:UA51040030020014178": ("katottg:UA51040250030076972", "Achmanghit", "the official list of 1859 has it in the Russian Empire, so it was not in the part given to Moldavia in 1856"),
    "katottg:UA51040250010015619": ("katottg:UA51040250030076972", "Achmanghit", "the official list of 1859 has it in the Russian Empire, so it was not in the part given to Moldavia in 1856"),
    "katottg:UA51040270020079449": ("katottg:UA51040110090034171", "Chebabcea", "the official list of 1859 has it in the Russian Empire, so it was not in the part given to Moldavia in 1856"),
    "katottg:UA51040250090012372": ("katottg:UA51060010020099401", "Burgugi", "the official list of 1859 has it in the Russian Empire, so it was not in the part given to Moldavia in 1856"),
    "katottg:UA73060410010023503": ("katottg:UA73060410080064009", "Marșenița", "the census of 1817 and the list of 1859 have it in Bessarabia, in Hotin"),
    "rohgis:006340": ("katottg:UA73060430050054014", "Horbova", "the map of 1904 has it in Romania, not in Bukovina"),
}
MISPLACED = {"siruta:107635": ("siruta:107617", "Ciocotiș", "its point in Wikidata is about 22 km from its commune")}
ALL = {**ACROSS, **MISPLACED}


def stand_in(places, table=ALL):
    """The points for the tests against drawn borders."""
    if missing := {i for i, (n, _, _) in table.items() if n not in places}: raise SystemExit(f"no neighbour for {missing}")
    return {**places, **{i: places[n] for i, (n, _, _) in table.items() if i in places}}


def explain(claims):
    """Takes these places out of the claims and gives each its own, with the reason."""
    out = []
    for c in claims:
        mine = [k for k in c["child"] if k in ALL]
        rest = [k for k in c["child"] if k not in ALL]
        if rest: out.append({**c, "child": rest})
        for k in mine:
            _, name, why = ALL[k]
            what = "The settlement's point falls just across the border drawn by the source" if k in ACROSS else "The settlement's point is wrong"
            tail = c.get("note", "").split(".", 1)[1] if "." in c.get("note", "") else ""
            out.append({**c, "child": [k], "note": f"{what}; it counts as {name}, on the right side: {why}.{tail}"})
    return out
