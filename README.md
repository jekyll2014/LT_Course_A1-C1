# Lithuanian course A1–C1 (our own textbook)

| Folder | What is in it |
|---|---|
| `plan/` | `units.txt` (72 units), `units_notes.md` (word growth, pass marks), `exceptions.csv` (special words E1–E9), `grammar_titles.txt` (grammar of each unit in one line: Lithuanian, Russian, English; second line in the contents and in the web course titles) |
| `A1/` `A2/` `B1/` `B2/` `C1/` | One folder per level, three subfolders each |
| `<level>/source/` | One bilingual source per unit: `u02.txt`, `cp1.txt` … Edit only these |
| `<level>/ru/`, `<level>/en/` | Built LT–RU and LT–EN editions, same file names. Do not edit by hand |
| `tools/` | `build.py`, `build_site.py` + `site_layout.py` + `site_tables.py` (the page with all tables) + `site_assets/` (book site; Noto fonts, SIL Open Font License), `check_plan.py`, `check_units.py` (u05–u20), `check_later.py` (u21 and later: vocabulary, recycling, stress), `check_keys.py` (answer keys against exercises), `stress.py` |


Names: `u01`–`u72` are units, `cp1`–`cp18` are checkpoints, numbered through the whole course. Levels: A1 = u01–u16, cp1–cp4; A2 = u17–u32, cp5–cp8; B1 = u33–u48, cp9–cp12; B2 = u49–u64, cp13–cp16; C1 = u65–u72, cp17–cp18. All written. `build.py` picks the folder from the number.
Exception: unit 1 has no bilingual source. Edit `A1/ru/u01.md` and `A1/en/u01.md` directly and keep the Lithuanian identical.

Build: `python tools/build.py u05 cp2` (no names = all).
Book site: `python -X utf8 tools/build_site.py` writes `site/`: one static page per unit in `site/ru` and `site/en`, contents, `tables.html` (collected from the units, list in `tools/site_tables.py`), search, sitemap. The public address is `BASE` in that script. Styles, script and fonts: `tools/site_assets/`. Never edit `site/` by hand.

Tables: persons (aš, tu, jis…) and cases go in rows, word forms or types (tense, verb, gender, number) in columns; a table that turns one form into another (Один → Много) has one word type per row. Endings table first, then examples. Topic titles: Lithuanian term first, then the official native term and everyday wording in brackets, then the question. Terms: every grammar name has one wording, kept in `tools/terms.py` (it also makes the list of terms on the tables page): Lithuanian first, the translation in brackets, then all questions, for example *Kilmininkas* (Родительный) **ko? kieno?** (кого? чего? чей?); persons and genders as **jis** (он, мужской род); no separate columns for the two languages, no abbreviations. `python -X utf8 tools/terms.py` lists table cells that differ.
Hosting: copy the contents of `site/` to the web root; server settings in `deploy/nginx.conf`.
Checks: `python -X utf8 tools/check_later.py u21 cp6`, `python -X utf8 tools/check_keys.py`, `python -X utf8 tools/check_units.py`. Known harmless reports: old layout in u01–u05, count in u07 and cp1, hint text in u28.
