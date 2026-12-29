"""The villages of the Banat that came to Romania in 1924 → site/data/curated/banat-1924.json. How each was found: docs/sources-1918-1924.md.

OpenHistoricalMap draws the later border from 1919 on. Until the protocol of Belgrade of 24 November 1923 these villages were in the
Kingdom of Serbs, Croats and Slovenes. states_1940.py and habsburg.py read the list from here."""
from common import write

STATE = "h:regatul-sarbilor-croatilor-si-slovenilor"
HANDED_OVER = "1924-04-10"
NAMED = {"siruta:155500": "Jimbolia", "siruta:155733": "Beba Veche", "siruta:155742": "Cherestur", "siruta:51403": "Iam"}      # in the text of the protocol
MISSING = {"siruta:156286": "Cenei", "siruta:159151": "Uivar", "siruta:159188": "Pustiniș", "siruta:156455": "Comloșu Mic", "siruta:155653": "Soca",
           "siruta:157415": "Lățunaș", "siruta:157371": "Jamu Mare"}                                                             # not in Romania's dictionary of 1920
DISPUTED = {"siruta:54591": "Ciortea"}                                                                                           # in both
UNTIL = {**dict.fromkeys(NAMED, HANDED_OVER), **dict.fromkeys(MISSING, "1923-11-24.." + HANDED_OVER)}
LATE = " The source has the place in Romania from 1919; it was in the Kingdom of Serbs, Croats and Slovenes until 1924."

SOURCES = {
    "protocol1923": {"title": "The protocol of 24 November 1923, as read in the Chamber of Deputies in December 1923; in Analele Banatului", "url": "https://analelebanatului.ro/static/media/articles/2022/01/19/29_novacescu.pdf"},
    "rowikifrontiera": {"title": "Wikipedia (ro), Frontiera dintre România și Serbia", "url": "https://ro.wikipedia.org/wiki/Frontiera_dintre_Rom%C3%A2nia_%C8%99i_Serbia", "note": "Only the date was taken; the article names Dan Petre, Hotarele românismului în date, 2005."},
    "dictionary1920": {"title": "Martinovici and Istrati, Dicționarul Transilvaniei, Banatului și celorlalte ținuturi alipite, Cluj 1921, as read by Varga E. Árpád", "url": "https://www.kia.hu/kiakonyvtar/konyvtar/erdely/erdstat/hnevtar.pdf"},
    "micic": {"title": "Milan Micić, on the villagers of Čenej and the border of the Banat, 1921–1923", "url": "https://www.ceeol.com/search/article-detail?id=1057042", "note": "Only the summary was read."},
}
NAMES = {"ro": "Regatul Sârbilor, Croaților și Slovenilor", "hu": "Szerb–Horvát–Szlovén Királyság", "de": "Königreich der Serben, Kroaten und Slowenen", "en": "Kingdom of Serbs, Croats and Slovenes",
         "tr": "Sırp, Hırvat ve Sloven Krallığı", "crh": "Sırp, Hırvat ve Sloven Qırallığı", "he": "ממלכת הסרבים, הקרואטים והסלובנים", "uk": "Королівство сербів, хорватів і словенців", "ru": "Королевство сербов, хорватов и словенцев", "bg": "Кралство на сърби, хървати и словенци", "sr": "Краљевина Срба, Хрвата и Словенаца"}


def build(out):
    claims = [
        {"child": sorted(NAMED), "parent": STATE, "from": "1918-12-01", "to": HANDED_OVER, "src": ["protocol1923", "rowikifrontiera"], "note": "Named in the protocol of 24 November 1923; handed over on 10 April 1924."},
        {"child": sorted(MISSING), "parent": STATE, "from": "1918-12-01", "to": UNTIL["siruta:156286"], "src": ["dictionary1920", "micic"],
         "note": "Missing from Romania's dictionary of 1920. Thirteen villages came to Romania by the border treaty of the end of 1923, but the protocol as quoted names only five; the day is not known."},
        {"child": sorted(DISPUTED), "parent": STATE, "from": "1918-12-01.." + HANDED_OVER, "to": "1918-12-01.." + HANDED_OVER, "src": ["protocol1923"],
         "note": "The protocol of 24 November 1923 names it among the villages given to Romania, but Romania's dictionary of 1920 already has it."},
    ]
    entity = {"id": STATE, "level": "state", "type": "stat", "names": [{"name": n, "lang": l} for l, n in NAMES.items()], "xref": {"wikidata": "Q15102440"}}
    write(out / "curated/banat-1924.json", {"format": 1, "sources": SOURCES}, entities=[entity], claims=claims)
    print(f"Banat until 1924: {len(NAMED)} + {len(MISSING)} + {len(DISPUTED)} places")
