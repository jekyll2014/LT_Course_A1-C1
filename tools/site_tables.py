"""The page with all grammar tables (tables.html), made from the grammar step of the units, and the links between it and the units.
Used by build_site.py. Nothing is typed twice: a table changed in a unit changes here too."""
import re
import markdown
from bs4 import BeautifulSoup
from build import ed as edition
from terms import CASES, TERMS, glossary

# anchor, unit of the tables, start of the topic in the Russian edition; then other topics that link to the same tables
GROUPS = [
    ("Существительные", "Nouns", [
        ("gender", "u02", "Мужской и женский"),
        ("nouns", "u25", "Все окончания существительных", "u03 Местный падеж", "u04 Родительный падеж", "u05 Винительный падеж", "u07 Множественное", "u08 Винительный падеж мн",
         "u09 Родительный падеж мн", "u10 Творительный падеж", "u17 Дательный падеж", "u18 Местный падеж мн", "u20 Творительный падеж мн", "u25 Дательный падеж"),
        ("names", "u02", "Звательный"),
        ("place", "u06", "Падежи места"),
        ("reflexive-nouns", "u67", "Возвратные сущ")]),
    ("Прилагательные и наречия", "Adjectives and adverbs", [
        ("adjectives", "u32", "Прилагательные во всех", "u07 Прилагательные", "u15 Прилагательные в вин", "u22 Родительный прил", "u24 Винительный мн"),
        ("degrees", "u13", "Степени сравнения"),
        ("comparative", "u29", "Сравнительная степень"),
        ("adverbs", "u25", "Степени сравнения наречий"),
        ("definite", "u37", "Местоимённые")]),
    ("Местоимения", "Pronouns", [
        ("pronouns", "u30", "Местоимения во всех", "u14 Дательный"),
        ("this", "u15", "Указательные"),
        ("which", "u31", "Относительное"),
        ("all", "u46", "Местоимения visi"),
        ("two", "u68", "Двойственное")]),
    ("Числа", "Numbers", [
        ("numbers", "u07", "Числа 1–9"),
        ("numbers-buy", "u09", "Числа 1–9 в вин"),
        ("numbers-cases", "u26", "Числа 2–9"),
        ("ordinals", "u18", "Порядковые"),
        ("numbers-plural", "u31", "Числительные vieneri")]),
    ("Глаголы", "Verbs", [
        ("verbs", "u27", "Все окончания глагола"),
        ("be", "u02", "Глагол būti"),
        ("present", "u08", "Настоящее время", "u03 Настоящее", "u05 Настоящее", "u06 Настоящее"),
        ("past", "u11", "Прошедшее однократное время,"),
        ("used-to", "u27", "Прошедшее многократное"),
        ("future", "u16", "Будущее время"),
        ("future-s", "u16", "Будущее время: если"),
        ("imperative", "u12", "Повелительное"),
        ("conditional", "u23", "Сослагательное наклонение"),
        ("past-conditional", "u48", "Сослагательное наклонение прош"),
        ("reflexive", "u21", "Возвратные глаголы: наст", "u14 Возвратный"),
        ("si", "u21", "Возвратные глаголы: где"),
        ("compound", "u49", "Составные времена")]),
    ("Причастия", "Participles", [
        ("past-active", "u33", "Действительное причастие прош"),
        ("present-active", "u44", "Действительное причастие наст"),
        ("half", "u35", "Полупричастие"),
        ("padalyvis", "u39", "Деепричастие"),
        ("result", "u36", "Страдательное причастие прош"),
        ("process", "u38", "Страдательное причастие наст"),
        ("passive", "u50", "Страдательный"),
        ("reporting", "u54", "Косвенное наклонение"),
        ("necessity", "u58", "Причастие необх")]),
    ("Предлоги, приставки и падежи", "Prepositions, prefixes and cases", [
        ("genitive-use", "u09", "Когда нужен"),
        ("genitive-adjectives", "u22", "Когда нужен родительный"),
        ("until", "u12", "Предлоги"),
        ("on", "u13", "Предлоги"),
        ("around", "u18", "Предлоги"),
        ("time", "u19", "Предлоги времени"),
        ("prefixes", "u19", "Приставки"),
        ("cause", "u40", "Предлоги причины"),
        ("along", "u37", "Предлоги места ties")]),
]
# the page shows more than the topic in the unit is called after
NAMES = {"present": dict(ru='<b lang="lt">Esamasis laikas</b> (Настоящее время): все три типа', en='<b lang="lt">Esamasis laikas</b> (The present tense): all three types')}
T = {"ru": dict(title="Все таблицы грамматики", lead="Окончания и формы из всех уроков на одной странице. Номер урока ведёт к объяснению и упражнениям.", link="Все таблицы", unit="Урок", terms="Термины", about="Все названия, которые встречаются в таблицах: сначала по-литовски, в скобках по-русски, и вопросы, на которые отвечает слово."),
     "en": dict(title="All grammar tables", lead="The endings and forms from all units on one page. The unit number leads to the explanation and the exercises.", link="All tables", unit="Unit", terms="Terms", about="Every name used in the tables: in Lithuanian first, in English in brackets, and the questions the word answers.")}


KNOWN = {w.lower() for w in [c[0] for c in CASES.values()] + list(TERMS.values())}


def label(body):
    """Lithuanian terms are Lithuanian; in a table the question or the translation of a person goes under the name, smaller."""
    lt = lambda s: s.lower() in KNOWN
    body = re.sub(r"(<t[hd]>)<em>([^<]*)</em>", r'\1<b lang="lt" class="name">\2</b>', body)
    body = re.sub(r"(<h3>)<em>([^<]*)</em>", r'\1<b lang="lt">\2</b>', body)
    body = re.sub(r"<em>([^<]*)</em>", lambda m: f'<b lang="lt">{m[1]}</b>' if lt(m[1]) else m[0], body)
    body = re.sub(r"(<t[hd]>(?!<strong>)(?:(?!</t[hd]>).)*?\)) (<strong>[^<]*\?</strong> \([^<>]*\))(?=</t[hd]>)", r'\1<span class="q">\2</span>', body)
    body = re.sub(r"(<t[hd]><strong>[^<]*</strong>) (\([^<>]*\)(?:: [^<]*)?)(?=</t[hd]>)", r'\1<span class="q">\2</span>', body)
    return re.sub(r"<td>(?=<strong>-[^<\s]{1,9}(?:, -[^<\s]{1,9})?</strong></td>)", '<td class="nb">', body)      # an ending never breaks at its hyphen


def topics(md):
    """Headings of the grammar step."""
    step = re.search(r"(?ms)^## (?:Шаг|Step) 3\..*?(?=^## (?:Шаг|Step) 4\.)", md)
    return [h.replace("*", "") for h in re.findall(r"(?m)^### (.*)$", step[0])] if step else []


def plan(md_ru):
    """{unit: [(position of the topic in its grammar step, anchor, is it the source of the tables)]}"""
    out = {}
    for _, _, rows in GROUPS:
        for a, u, start, *more in rows:
            for k, (unit, text) in enumerate([(u, start)] + [m.split(" ", 1) for m in more]):
                hit = [i for i, h in enumerate(topics(md_ru[unit])) if re.sub(r"^[^а-яёА-ЯЁ]*\((?=[А-ЯЁ])", "", h).replace(")", "", 1).startswith(text)]          # the Lithuanian term comes first
                exact = hit if len(hit) == 1 else hit[:1] if a in ("future", "degrees") or text == "Кому?" else hit
                assert len(exact) == 1, (a, unit, text, hit)
                out.setdefault(unit, []).append((exact[0], a, k == 0))
    return out


def connect(body, md, rows, ed, store):
    """Give the topics of one unit their anchors and links, and keep the tables for the page. store[anchor] = (heading, html)"""
    B, names = BeautifulSoup(body, "html.parser"), topics(md)
    for pos, a, source in rows:
        h = next(h for h in B.find_all("h3", recursive=False) if h.get_text() == names[pos])
        parts, last = [], h
        for x in h.find_next_siblings():
            if x.name in ("h2", "h3") or "cards" in x.get("class", []):
                break
            parts.append(x)
            last = x if x.name == "div" else last
        assert last is not h, (ed, a, "no table")
        if source:
            h["id"] = "t-" + a
            keep = parts[:parts.index(last) + 1]
            while keep[0].name != "div" and not (keep[0].get_text().strip().endswith(":") and len(keep[0].get_text()) < 60):
                keep.pop(0)                      # the explanation stays in the unit; short captions of tables go along
            cap = lambda x: "<p>" + x.get_text().strip().rsplit(". ", 1)[-1] + "</p>" if x.get_text().strip().endswith(":") else ""
            store[a] = (NAMES.get(a, {}).get(ed) or h.decode_contents(), "".join(str(x) if x.name == "div" else cap(x) for x in keep))
        p = B.new_tag("p", attrs={"class": "all"})
        link = B.new_tag("a", href=f"tables.html#{a}")
        link.string = T[ed]["link"] + " →"
        p.append(link)
        last.insert_after(p)
    return str(B)


def tables_page(store, ed):
    """(side menu, body)"""
    t, side, out = T[ed], "", f'<h1>{T[ed]["title"]}</h1>\n<p>{T[ed]["lead"]}</p>\n'
    side += f'<a href="#terms">{t["terms"]}</a>'
    out += f'<h2 id="terms">{t["terms"]}</h2>\n<p>{t["about"]}</p>\n'
    for name, table in glossary():
        part = label(markdown.markdown(edition(f"### {name}\n\n{table}", ed), extensions=["tables"]).replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>"))
        out += re.sub(r"<strong>([^<]*)</strong>", r'<b lang="lt">\1</b>', part) + "\n"
    for i, (ru, en, rows) in enumerate(GROUPS):
        name = ru if ed == "ru" else en
        side += f'<a href="#s{i}">{name}</a>'
        out += f'<h2 id="s{i}">{name}</h2>\n'
        for a, u, *_ in rows:
            n = int(u[1:])
            out += f'<section class="tb" id="{a}"><h3>{store[a][0]}</h3><p class="all"><a href="unit-{n}.html#t-{a}">{t["unit"]} {n} →</a></p>\n{store[a][1]}</section>\n'
    return side, out
