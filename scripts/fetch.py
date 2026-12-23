"""Download Eurostat's abortion tables and the number of women by age.
    python3 scripts/fetch.py        (standard library only)

Writes archive/demo_fabort.json (legal abortions by age of the woman), archive/demo_fabortind.json (Eurostat's own rates),
archive/demo_pjan.json (women aged 15 to 49 on 1 January, by single year of age) and archive/sources.json.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
# EU members, EFTA and the candidate countries. The abortion tables also have the United Kingdom, Russia, Belarus, Armenia,
# Azerbaijan and San Marino, but Eurostat doesn't allow commercial reuse of figures for countries outside those groups.
# Several countries here (Ireland, Cyprus, Türkiye and others) have no figures yet; asking for them costs nothing.
GEO = ("BE BG CZ DK DE DE_TOT EE IE EL ES FR FX HR IT CY LV LT LU HU MT NL AT PL PT RO SI SK FI SE "
       "IS LI NO CH ME MK AL RS TR BA MD UA GE")
geo = "".join(f"&geo={g}" for g in GEO.split())
ages = "".join(f"&age=Y{a}" for a in range(15, 50))
TABLES = {"demo_fabort": geo, "demo_fabortind": geo, "demo_pjan": "&sex=F" + ages + geo}


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=180) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


ARCHIVE.mkdir(exist_ok=True)
files = []
for table, query in TABLES.items():
    url = f"{BASE}{table}?format=JSON&lang=en{query}"
    body = get(url)
    d = json.loads(body)
    if not d.get("value"):
        raise SystemExit(f"fetch: Eurostat returned no values for {table}")
    (ARCHIVE / f"{table}.json").write_bytes(body)
    files.append({"name": f"{table}.json", "url": url, "bytes": len(body), "updatedByEurostat": d["updated"],
                  "sha256": hashlib.sha256(body).hexdigest()})
    print(table, len(body), "bytes,", len(d["value"]), "values, updated", d["updated"])
    time.sleep(1)
(ARCHIVE / "sources.json").write_text(json.dumps({"retrieved": datetime.date.today().isoformat(), "userAgent": UA,
                                                  "files": files}, indent=2) + "\n")
