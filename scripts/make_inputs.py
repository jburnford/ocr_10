"""Write the inputs TSV for ocr_10 (Ceylon, Internet Archive scans) from the Ceylon item list and the hand decisions.

usage: python3 -I make_inputs.py BUILD_DIR
BUILD_DIR holds col_ids.txt, check.tsv, decisions.tsv, nometa_lookup.tsv; writes ocr10_inputs.tsv and excluded.tsv.
"""
import csv, os, re, sys, collections

B = sys.argv[1].rstrip("/") + "/"
T = "/mnt/data/jic823/ocr_inventory_2026-12-16/release_tools/"
items = list(csv.DictReader(open(T + "ceylon_ia_items.tsv"), delimiter="\t"))
meta = {x["id"]: x for x in csv.DictReader(open(T + "ceylon_ia_meta.tsv"), delimiter="\t")}
for x in csv.DictReader(open(B + "nometa_lookup.tsv"), delimiter="\t"):
    if x["found"] == "y":
        meta[x["id"]] = x
check = {x["identifier"]: x for x in csv.DictReader(open(B + "check.tsv"), delimiter="\t")}
dec = {x["identifier"]: x for x in csv.DictReader(open(B + "decisions.tsv"), delimiter="\t")}
col = set(open(B + "col_ids.txt").read().split())
CONFIG = "chandra, paginated output (other settings not recorded)"
NC = {"http://creativecommons.org/licenses/by-nc/3.0/": "CC-BY-NC-3.0"}
BAD = re.compile(r"/(by-nd|by-nc-nd|by-sa-nd)|nd/")


def clean_title(t):
    t = re.sub(r"^(நூல்|இதழ்)\s*-\s*", "", t.strip())
    return re.sub(r"\s+", " ", t).strip(" :")


def date_of(x):
    i = x["identifier"]
    if i in dec and dec[i]["date"]:
        return dec[i]["date"], "checked by hand from the title page"
    if i in dec:
        return "", "no date on the title page (the Internet Archive date is the scan's or a reprint's)"
    d = x["date"].strip()
    m = re.match(r"\[?(\d{4}(?:-\d{2})?(?:-\d{2,4})?)\]?$", d)
    if m:
        return m.group(1), ""
    m = re.match(r"(\d{4})", d)
    if m:
        return m.group(1), d if len(d) > 5 else ""
    md = meta.get(i, {}).get("date", "")
    m = re.search(r"1[5-9]\d\d", md)
    if m:
        return m.group(0), "Internet Archive metadata"
    m = re.search(r"1[5-9]\d\d", d)
    if m:
        return m.group(0), d
    c = check.get(i)
    if c:
        # a year in the title may be the subject's (a 1679 memoir printed in 1910): prefer a later printed year
        ty = [int(y) for y in re.findall(r"\b(1[5-9]\d\d)\b", x["title"])]
        ys = [int(k.split(":")[0]) for k in c["page_years"].split() if int(k.split(":")[0]) < 1950]
        if ys and (not ty or max(ys) > max(ty)):
            return f"c. {max(ys)}", "approximate: latest year printed on the first pages"
        if ty:
            return str(max(ty)), "year in title"
    return "", "undated"


rows, excl = [], []
n_by_id = collections.Counter(x["identifier"] for x in items)
for x in items:
    i = x["identifier"]
    if i in col:
        excl.append([i, x["title"][:100], "already in ocr_6 (Colonial Office List)"]); continue
    if i in dec and dec[i]["action"] == "drop":
        excl.append([i, x["title"][:100], dec[i]["reason"]]); continue
    lic_url = meta.get(i, {}).get("licenseurl", "")
    if BAD.search(lic_url):
        excl.append([i, x["title"][:100], f"scan licence forbids derivatives ({lic_url})"]); continue
    rights = meta.get(i, {}).get("rights") or ""
    licence = NC.get(lic_url) or ("CC-BY-4.0" if "by/4.0" in lic_url or "Attribution 4.0" in rights else "CC0-1.0")
    stem = os.path.basename(x["meta"])[: -len("_metadata.json")]
    vid = i if n_by_id[i] == 1 else f"{i}__{stem}"
    title = clean_title(x["title"])
    if n_by_id[i] > 1:
        y = re.match(r"(\d{4})", stem)
        title = f"The Ceylon Almanac and Annual Register for {y.group(1)}" if y and "Almanac" in title else f"{title} ({stem})"
    d, note = date_of(x)
    if n_by_id[i] > 1 and re.match(r"(\d{4})", stem):
        d, note = stem[:4], "year of this almanac within a multi-volume Internet Archive item"
    rows.append({"volume_id": vid, "title": title, "date": d, "date_note": note,
                 "contributor": meta.get(i, {}).get("creator", ""), "source_url": f"https://archive.org/details/{i}",
                 "repository": "archive.org", "licence": licence, "group": x["theme"].strip(),
                 "ocr_config": CONFIG, "pieces": x["meta"] + "@0"})

cols = ["volume_id", "title", "date", "date_note", "contributor", "source_url", "repository", "licence", "group",
        "ocr_config", "pieces"]
with open(B + "ocr10_inputs.tsv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
with open(B + "excluded.tsv", "w", newline="") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow(["identifier", "title", "reason"]); w.writerows(excl)
print(len(rows), "items;", len(excl), "excluded;", collections.Counter(r["licence"] for r in rows),
      "; undated", sum(1 for r in rows if not r["date"]), "; approx", sum(1 for r in rows if r["date"].startswith("c.")))
