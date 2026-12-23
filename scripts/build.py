"""Build data/ from archive/: legal abortions reported by European countries, by year, with rates.
    python3 scripts/build.py        (standard library only)
"""
import csv, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data"
AGES = {"Y_LT15": "under 15", "Y15-19": "15-19", "Y20-24": "20-24", "Y25-29": "25-29", "Y30-34": "30-34",
        "Y35-39": "35-39", "Y40-44": "40-44", "Y45-49": "45-49", "Y_GE50": "50 and over", "UNK": "unknown"}
METRO = "Metropolitan France only"
# France's figures for these years are the same as those for metropolitan France, so they leave out the overseas departments
METRO_YEARS = {1995, 1996}
# Placeholder zeros: Iceland reports about 1,000 a year up to 2018, and 0 for 2021
PLACEHOLDER = {("IS", 2021)}


def stop(msg):
    raise SystemExit("build: " + msg)


def load(table, ids):
    d = json.load(open(ROOT / "archive" / f"{table}.json"))
    if d["id"] != ids:
        stop(f"{table}: the layout has changed: {d['id']}")
    codes = [list(d["dimension"][i]["category"]["index"]) for i in ids]
    out = {}
    for i, v in d["value"].items():
        n, key = int(i), []
        for c in reversed(codes):
            key.append(c[n % len(c)])
            n //= len(c)
        key = [k for name, k in zip(ids, key[::-1]) if name not in ("freq", "unit", "sex")]
        out[(*key[:-1], int(key[-1]))] = (v, d.get("status", {}).get(i, ""))
    return out, d["dimension"]["geo"]["category"]["label"]


count, label = load("demo_fabort", ["freq", "unit", "age", "geo", "time"])
index, _ = load("demo_fabortind", ["freq", "indic_de", "unit", "geo", "time"])
women, _ = load("demo_pjan", ["freq", "unit", "age", "sex", "geo", "time"])
if not {k[0] for k in count} <= {"TOTAL", *AGES}:
    stop("a new age group has appeared")
label = {**label, "DE": "Germany", "FR": "France"}


def area(geo, y):
    """Which Eurostat code to read the count from, which one the women come from, and a note."""
    if geo == "FR":
        if ("TOTAL", "FR", y) not in count and ("TOTAL", "FX", y) in count and y < 1990 or y in METRO_YEARS:
            return "FX", "FX", METRO
        return "FR", "FR", ""
    if geo == "DE":  # Eurostat's count covers East and West from the start; DE has only West German women before 1991
        return ("DE" if ("TOTAL", "DE", y) in count else "DE_TOT"), "DE_TOT", ""
    return geo, geo, ""


def women_on(geo, y):
    v = [women.get((f"Y{a}", geo, y), (None,))[0] for a in range(15, 50)]
    return None if None in v else sum(v)


for y in METRO_YEARS:
    if count["TOTAL", "FR", y][0] != count["TOTAL", "FX", y][0]:
        stop(f"France {y} has been revised: check METRO_YEARS")
for k in PLACEHOLDER:
    if count.get(("TOTAL", *k), (0,))[0] != 0:
        stop(f"{k} now has a figure: take it out of PLACEHOLDER")
for (a, g, y), (v, _) in count.items():
    if g == "DE_TOT" and ("TOTAL", "DE", y) in count and a == "TOTAL" and count["TOTAL", "DE", y][0] != v:
        stop(f"the two German series differ in {y}")

geos = sorted({g for _, g, _ in count} - {"FX", "DE_TOT"}, key=lambda g: label[g])
rows, by_age, n_check = [], [], 0
for geo in geos:
    code = {"EL": "GR"}.get(geo, geo)
    for y in range(1960, max(k[2] for k in count) + 1):
        src, pop, note = area(geo, y)
        v, flag = count.get(("TOTAL", src, y), (None, ""))
        if (geo, y) in PLACEHOLDER:
            v = None
        rate = index.get(("ABORTRT", geo, y)) or (index.get(("ABORTRT", "DE_TOT", y)) if geo == "DE" else None)
        ratio = index.get(("ABRATIO", geo, y)) or (index.get(("ABRATIO", "DE_TOT", y)) if geo == "DE" else None)
        if (geo, y) in PLACEHOLDER or (v is None and rate is None and ratio is None):
            continue
        ours, w = None, None
        if v is not None:
            if v <= 0 or v != int(v):
                stop(f"{geo} {y}: {v} abortions")
            jan = [x for x in (women_on(pop, y), women_on(pop, y + 1)) if x]
            if jan:
                w = round(sum(jan) / len(jan))
                ours = v / w * 1000
                # Eurostat divides by women aged 10 to 54, so its rate should be a fifth to a third lower
                if rate and rate[0] >= 1:
                    n_check += 1
                    if not (rate[0] + 0.05) / ours > 0.65 or not (rate[0] - 0.05) / ours < 0.85:
                        stop(f"{geo} {y}: our rate {ours:.2f} doesn't fit Eurostat's {rate[0]}")
        rows.append([label[geo], code, y, "" if v is None else int(v), "" if w is None else w,
                     "" if ours is None else f"{ours:.2f}", "" if rate is None else rate[0], "" if ratio is None else ratio[0],
                     note, "yes" if "p" in flag else ""])
        ages = {a: count[a, src, y][0] for a in AGES if (a, src, y) in count}
        if v is None or not sum(ages.values()):
            continue
        total = sum(ages.values())
        if total > v or (len(ages) >= 8 and v - total > max(5, v * 0.002)):
            stop(f"{geo} {y}: ages add up to {total}, not {v}")
        by_age += [[label[geo], code, y, AGES[a], int(x)] for a, x in ages.items()]

if len(rows) < 1080 or len(geos) < 33 or n_check < 200:
    stop(f"too little data: {len(rows)} rows, {len(geos)} countries, {n_check} rates checked")
for r, t in ((rows, "rows"), (by_age, "ages")):
    keys = [tuple(x[1:4]) if t == "ages" else tuple(x[1:3]) for x in r]
    if len(keys) != len(set(keys)):
        stop(f"repeated keys in {t}")

OUT.mkdir(exist_ok=True)


def write(name, head, body):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(body)
    print(name, len(body), "rows")


write("abortions.csv", ["country", "country_code", "year", "abortions", "women_15_49", "abortions_per_1000_women_15_49",
                        "eurostat_rate_per_1000_women_10_54", "eurostat_ratio_per_1000_live_births", "area_note", "provisional"], rows)
write("abortions-by-age.csv", ["country", "country_code", "year", "age_group", "abortions"], by_age)
print(len(geos), "countries, latest year", max(r[2] for r in rows), "|", n_check, "rates checked against Eurostat's")
