"""Shared by the builders: paced downloads kept in store/, SPARQL, name folding, writing data files.

Everything a builder downloads stays in store/ (git-ignored). Only site/data/ is published."""
import json, math, re, time, unicodedata, urllib.error, urllib.parse, urllib.request
from functools import cache
from pathlib import Path

# The Wikidata item of each state in its own time, checked by hand. OpenHistoricalMap tags the Kingdom of Romania as today's Romania.
STATES = {"h:monarhia-habsburgica": "Q153136", "h:imperiul-austriac": "Q131964", "h:austro-ungaria": "Q28513", "h:tara-romaneasca": "Q389004", "h:tara-moldovei": "Q10957559", "h:principatele-unite": "Q958291", "h:regatul-romaniei": "Q203493",
          "h:rpr": "Q2685298", "h:rsr": "Q842794", "h:romania": "Q218", "h:moldova": "Q217", "h:ucraina": "Q212", "h:bulgaria": "Q219"}
ROOT = Path(__file__).resolve().parent.parent
STORE = ROOT / "store"
AGENT = "Hotar build/0.1 (+https://github.com/costinfl/hotar)"
SPARQL = ["https://query.wikidata.org/sparql", "https://query-main.wikidata.org/sparql", "https://qlever.dev/api/wikidata"]
PREFIXES = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
"""


def fetch(url, data=None, headers=None, tries=5, timeout=120):
    last = None
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, **(headers or {})})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            last = f"HTTP {error.code}"
            if error.code in (400, 401, 403, 404):
                break
        except Exception as error:
            last = repr(error)
        if attempt + 1 < tries:
            time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"{url[:150]}: {last}")


def cached(path, url, pause=3, **options):
    """The bytes of store/<path>, downloaded once. Delete the file to download it again."""
    file = STORE / path
    if not file.exists():
        file.parent.mkdir(parents=True, exist_ok=True)
        body = fetch(url, **options)
        part = file.with_suffix(file.suffix + ".part")
        part.write_bytes(body)
        part.replace(file)
        time.sleep(pause)
    return file.read_bytes()


def sparql(path, query, pause=3):
    """Rows of a Wikidata query, kept in store/<path>. Keep queries small: large ones time out."""
    file = STORE / path
    if not file.exists():
        errors = []
        for endpoint in SPARQL:
            try:
                body = fetch(endpoint, urllib.parse.urlencode({"query": PREFIXES + query}).encode(),
                             {"Accept": "application/sparql-results+json"}, tries=2, timeout=90)
                rows = [{k: v["value"] for k, v in row.items()} | {f"{k}@": v["xml:lang"] for k, v in row.items() if "xml:lang" in v}
                        for row in json.loads(body)["results"]["bindings"]]
                break
            except Exception as error:
                errors.append(str(error))
        else:
            raise RuntimeError(" | ".join(errors))
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        time.sleep(pause)
    return json.loads(file.read_text(encoding="utf-8"))


@cache
def plain(text):
    """Lower case, no diacritics; â and î are one letter (Romînia, România)."""
    text = text.lower().replace("â", "i").replace("î", "i")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def letters(name):
    """The letters and digits of a name: two spellings with the same ones are one name (Ion-Corvin, Ion Corvin)."""
    return re.sub(r"[^a-z0-9]", "", plain(name))


def of_1904(settlements):
    """The names on the map of 1904, as `letters`, by id."""
    return {r["id"]: {letters(n) for n in [r["nume"], *r["nume_alt"].split(",")]} for r in settlements}


def slug(text):
    """For ids, in today's spelling: Cîmpul → campul."""
    text = "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")


def km(a, b):
    return math.hypot((a[0] - b[0]) * 111.2, (a[1] - b[1]) * 111.2 * math.cos(math.radians((a[0] + b[0]) / 2)))


def write(path, head, **lists):
    """One JSON file: the head's keys, then each list with one record per line, so that a change can be reviewed."""
    for e in lists.get("entities", []):
        for n in e.get("names", []): n["name"] = " ".join(n["name"].split())      # no spaces at the ends, no two in a row
        if e["id"] in STATES: e["xref"] = {**e.get("xref", {}), "wikidata": STATES[e["id"]]}
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    parts = [f"{dump(k)}:{dump(v)}" for k, v in head.items()]
    for name, rows in lists.items():
        parts.append(f"{dump(name)}:[\n" + ",\n".join(map(dump, rows)) + "\n]")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{" + ",\n".join(parts) + "}\n", encoding="utf-8")
    return path.stat().st_size
