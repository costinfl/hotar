"""Ocoale and ținuturi of Moldavia in 1820 → site/data/istrati/1820.json.

The fiscal census of 1820, from the registers that the Treasury of Moldavia had made: villages numbered within each ocol, for 13 of the 16
ținuturi. The registers of Tecuci, Tutova and Covurlui are lost, so their places are gaps. The rows are in builders/tables/catagrafie_1820.csv
(the method is in docs/sources-1820.md), with the columns of catagrafie_1832.csv; `today` can also be a place that only the census of 1832 has.
The units have the ids of 1832."""
import catagrafie_1832

DAY = {"from": "1820-01-01", "to": "1821-01-01", "fromAttested": True, "toAttested": True, "src": ["catagrafie1820"]}     # the year is known, not the day
SOURCE = {**catagrafie_1832.SOURCE, "title": "Catagrafia fiscală a Moldovei din anul 1820, ed. Corneliu Istrati, Iași, Editura Universității „Alexandru Ioan Cuza”, 2011"}


def build(out):
    catagrafie_1832.build(out, 1820, "istrati", DAY, SOURCE, ("istrati/1832.json",))
