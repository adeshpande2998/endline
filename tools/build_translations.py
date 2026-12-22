#!/usr/bin/env python3
"""Read the translated strings CSV and put the translations into index.html (between /*TR_BEGIN*/ and /*TR_END*/).

Usage:   python3 tools/build_translations.py strings_translated.csv [index.html]

CSV columns: id, english, hindi, marathi, section, note   (the English text is the key; id is only for convenience)
Checks (it prints a warning and skips the row if a check fails):
  - the same {blanks} appear in the English and in the translation
  - the same number of ** (bold) and * (italic) marks
Empty translations are left out: the app then shows the English for those. Nothing else in index.html is touched.
"""
import csv, json, re, sys
src = sys.argv[1]; target = sys.argv[2] if len(sys.argv) > 2 else "index.html"
tr = {"hi": {}, "mr": {}}; warn = 0; empty = {"hi": 0, "mr": 0}
for row in csv.DictReader(open(src, encoding="utf-8-sig", newline="")):
    en = row["english"]
    for code, col in (("hi", "hindi"), ("mr", "marathi")):
        t = (row.get(col) or "").strip()
        if not t: empty[code] += 1; continue
        if sorted(re.findall(r"\{\w+\}", en)) != sorted(re.findall(r"\{\w+\}", t)):
            print(f"WARNING {code} {row.get('id')}: the {{blanks}} differ -> skipped: {en!r}"); warn += 1; continue
        if en.count("**") != t.count("**") or en.replace("**", "").count("*") != t.replace("**", "").count("*"):
            print(f"WARNING {code} {row.get('id')}: ** or * marks differ -> skipped: {en!r}"); warn += 1; continue
        tr[code][en] = t
html = open(target, encoding="utf-8").read()
new = re.sub(r"/\*TR_BEGIN\*/.*?/\*TR_END\*/", lambda m: "/*TR_BEGIN*/" + json.dumps(tr, ensure_ascii=False) + "/*TR_END*/", html, count=1, flags=re.S)
if new == html and json.dumps(tr, ensure_ascii=False) not in html: sys.exit("markers not found in " + target)
open(target, "w", encoding="utf-8").write(new)
print(f"done: hindi {len(tr['hi'])} strings, marathi {len(tr['mr'])} strings; empty hindi {empty['hi']}, empty marathi {empty['mr']}; warnings {warn}")
