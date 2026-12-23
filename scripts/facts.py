"""Print the figures quoted in README.md, datapackage.json, FACT.md and the promotion pack:  python3 scripts/facts.py"""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
R = list(csv.DictReader(open(D / "abortions.csv")))
A = list(csv.DictReader(open(D / "abortions-by-age.csv")))
C = sorted({r["country"] for r in R})
last = max(int(r["year"]) for r in R)
n = {(r["country"], int(r["year"])): int(r["abortions"]) for r in R if r["abortions"]}
rate = {(r["country"], int(r["year"])): float(r["abortions_per_1000_women_15_49"]) for r in R if r["abortions_per_1000_women_15_49"]}
print(len(R), "rows,", len(C), "countries; rows without a count:", [(r["country"], r["year"]) for r in R if not r["abortions"]])
for c in ("Romania", "Poland"):
    print(c, {y: v for (k, y), v in n.items() if k == c})
print("Poland, highest since 1998:", max((v, y) for (k, y), v in n.items() if k == "Poland" and y >= 1998))
print("latest rate, countries with a figure since 2020:")
L = sorted(((rate[c, y], c, y) for c in C for y in [max((y for k, y in rate if k == c), default=0)] if y >= 2020), reverse=True)
print("  ", L, len(L))
old = {c: max(y for k, y in n if k == c) for c in C if max(y for k, y in n if k == c) < 2020}
print("no figure since 2020:", old, "| latest count before", last, ":", {c: max(y for k, y in n if k == c) for c in C if 2020 <= max(y for k, y in n if k == c) < last})
for c in ("France", "Estonia", "Bulgaria", "Spain", "Germany", "Italy", "Hungary", "Georgia", "Latvia", "Lithuania", "Czechia", "Slovakia"):
    s = {y: v for (k, y), v in rate.items() if k == c}
    print(c, "rate:", {y: s[y] for y in (1970, 1980, 1990, 2000, 2001, 2010, 2014, 2016, 2019, 2020, 2021, 2023, 2024) if y in s}, "| peak", max((v, y) for y, v in s.items()), "| counts", {y: n[c, y] for y in (1990, 2010, 2016, 2021, 2023, 2024) if (c, y) in n})
print("higher or lower than 2010 (countries with 2010 and 2024 rates):", sorted((round(rate[c, last] / rate[c, 2010] - 1, 2), c) for c in C if (c, last) in rate and (c, 2010) in rate))
print("highest rates of all:", sorted(((v, *k) for k, v in rate.items()), reverse=True)[:12])
S = {(r["country"], int(r["year"]), r["age_group"]): int(r["abortions"]) for r in A}
for y in (2000, 2005, 2010, last):
    cs = [c for c in C if all((c, yy, "under 15") in S or (c, yy, "15-19") in S for yy in (2010, last))]
    t = {}
    for (c, yy, a), v in S.items():
        if yy == y and c in cs:
            t[a] = t.get(a, 0) + v
    if t and y in (2010, last):
        print(y, "share by age,", len(cs), "countries with both years:", {a: round(v / sum(t.values()) * 100, 1) for a, v in t.items()})
