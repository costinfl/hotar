"""Shared by the data trial: paced HTTP with retries, SPARQL, areas and sample points."""
import json, time, urllib.error, urllib.parse, urllib.request

AGENT = "Hotar data trial/0.1 (+https://github.com/costinfl/hotar)"
SPARQL = ["https://query.wikidata.org/sparql", "https://query-main.wikidata.org/sparql", "https://qlever.dev/api/wikidata"]
PREFIXES = """PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX p: <http://www.wikidata.org/prop/>
PREFIX ps: <http://www.wikidata.org/prop/statement/>
PREFIX pq: <http://www.wikidata.org/prop/qualifier/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX skos: <http://www.w3.org/2004/02/skos/core#>
"""
# today's unit used to list each area's villages (Durostor: Silistra province, its northern part)
AREAS = {"Prahova": "Q188665", "Cluj": "Q182624", "Cernăuți": "Q168856", "Cahul": "Q2128882", "Durostor": "Q2012423"}
YEARS = [1800, 1850, 1875, 1900, 1914, 1930, 1939, 1942, 1955, 1965, 1975, 2000]


def fetch(url, data=None, headers=None, tries=4, timeout=300):
    last = None
    for attempt in range(tries):
        try:
            request = urllib.request.Request(url, data=data, headers={"User-Agent": AGENT, **(headers or {})})
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.read()
        except urllib.error.HTTPError as error:
            last = f"HTTP {error.code}: {error.read()[:300]!r}"
            if error.code in (400, 401, 403, 404):
                break
        except Exception as error:
            last = repr(error)
        time.sleep(15 * (attempt + 1))
    raise RuntimeError(f"{url[:120]}: {last}")


def sparql(query):
    errors = []
    for endpoint in SPARQL:
        try:
            time.sleep(3)
            body = fetch(endpoint, urllib.parse.urlencode({"query": PREFIXES + query}).encode(),
                         {"Accept": "application/sparql-results+json", "Content-Type": "application/x-www-form-urlencoded"}, tries=1, timeout=100)
            return [{k: v["value"] for k, v in row.items()} | {f"{k}@": v["xml:lang"] for k, v in row.items() if "xml:lang" in v}
                    for row in json.loads(body)["results"]["bindings"]]
        except Exception as error:
            errors.append(f"{endpoint}: {error}")
    raise RuntimeError(" | ".join(errors))
