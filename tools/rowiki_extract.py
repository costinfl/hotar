"""The articles on communes and towns, out of the monthly dump of ro.wikipedia → store/rowiki/articles.json, for tools/rowiki_1950.py.

Put these two files of https://dumps.wikimedia.org/rowiki/latest/ in store/rowiki/ first (the API refuses this many articles):
rowiki-latest-pages-articles-multistream.xml.bz2 as dump.xml.bz2, rowiki-latest-pages-articles-multistream-index.txt.bz2 as index.txt.bz2.
The titles come from Wikidata. Only the streams (100 pages each) that hold a wanted article are read."""
import bisect, bz2, html, json, os, re, sys
from multiprocessing import Pool
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "builders"))
import wikidata
from common import sparql

D = str(ROOT / "store/rowiki") + "/"
TITLES = "SELECT ?q ?t WHERE { ?q wdt:P843 ?s . ?a <http://schema.org/about> ?q ; <http://schema.org/isPartOf> <https://ro.wikipedia.org/> ; <http://schema.org/name> ?t . }"


def one(job):
    a,b,want=job
    with open(D+"dump.xml.bz2","rb") as f: f.seek(a); x=bz2.decompress(f.read(b-a)).decode("utf-8")
    out={}
    for p in x.split("<page>")[1:]:
        t=html.unescape(re.search(r"<title>(.*?)</title>",p)[1])
        if t in want:
            m=re.search(r"<text[^>]*>(.*?)</text>",p,re.S); out[t]={"rev":int(re.search(r"<revision>\s*<id>(\d+)",p)[1]),"text":html.unescape(m[1]) if m else ""}
    return out
if __name__=="__main__":
    items=wikidata.load(quiet=True); T={r["q"].rsplit("/",1)[1]:r["t"] for r in sparql("rowiki/titles.json", TITLES)}
    T={q:t for q,t in T.items() if q in items and items[q]["level"]=="commune"}; want=set(T.values())
    at={}; offs=set()
    for l in bz2.open(D+"index.txt.bz2","rt",encoding="utf-8"):
        o,_,t=l.rstrip("\n").split(":",2); o=int(o); offs.add(o); t=html.unescape(t)
        if t in want: at.setdefault(o,set()).add(t)
    offs=sorted(offs); end=os.path.getsize(D+"dump.xml.bz2")
    jobs=[(o,offs[i+1] if (i:=bisect.bisect_left(offs,o))+1<len(offs) else end,w) for o,w in at.items()]
    A={}
    with Pool(os.cpu_count()) as p:
        for r in p.imap_unordered(one,jobs,8): A.update(r)
    out={q:{"title":t,**A[t]} for q,t in T.items() if t in A}
    json.dump(out,open(D+"articles.json","w"),ensure_ascii=False); print(len(T),"titles",len(jobs),"streams",len(out),"articles")
