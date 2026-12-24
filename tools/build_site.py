"""Build the book site (static pages, Russian and English) from the built .md files.

python -X utf8 tools/build_site.py      -> site/ru|en/unit-N.html, checkpoint-N.html, index.html (contents), tables.html; it also opens from disk
The .md files stay the source of truth; never edit site/ by hand.
"""
import hashlib, html, json, pathlib, re, shutil
import markdown
from site_layout import fold, index, lithuanian, plain, shape
from site_tables import T as TABLES, connect, label as labels, plan as table_plan, tables_page

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEVELS = ["A1", "A2", "B1", "B2", "C1"]
EMAIL = "kalugin.office@gmail.com"          # the public contact address of LtTrainer
BASE = "https://lt_course.jekyll2026.duckdns.org"      # the public address: canonical links and the sitemap
TITLE = "Литовский · Lithuanian A1–C1"
T = {
    "ru": dict(title="Литовский с нуля до C1", lead="72 урока и 18 контрольных работ. Объяснения на русском.",
               meta="Учебник литовского языка для говорящих по-русски, уровни A1–C1. 72 урока с диалогами, грамматикой, упражнениями, тестами и ответами, 18 контрольных работ. Выберите урок в оглавлении, чтобы открыть его. Красное поле с узором тканого пояса.",
               unit="Урок", exercise="Упражнение", check="Проверить", show="Показать ответ", gap="Пропуск", letters="проверьте буквы", lt="Литовские буквы", skip="К тексту урока", nopage="Такой страницы нет.", sections="Разделы", search="Поиск", find="Слово или тема грамматики", none="Ничего не найдено.", found="Найдено", go_on="Продолжить", finish="Отметить пройденным", finished="Пройдено", of="из", cp="Контрольная", contents="Оглавление", hide="Скрыть", name="Русский", about="Об учебнике и cookie", ok="Понятно", more="Подробнее",
               note="Это бесплатный независимый учебник, созданный с помощью ИИ, поэтому в нём могут быть ошибки. Файлы cookie сохраняют только ваш выбор языка, темы и панели ответов, а также пройденные уроки.", light="Светлая тема", dark="Тёмная тема", prev="Назад", next="Дальше",
               fail="Урок не загрузился. Обновите страницу.", start="Начать с урока 1", answers="Ответы", wait="Загружаю…",
               script="Показать текст аудио", heard="Послушайте|Диктант", texts="Тексты для чтения вслух",
               goal=["Первые разговоры", "Повседневная жизнь", "Самостоятельное общение", "Работа и общество", "Свободное владение"]),
    "en": dict(title="Lithuanian from zero to C1", lead="72 units and 18 checkpoints. Explained in English.",
               meta="A Lithuanian textbook for English speakers, levels A1 to C1. 72 units with dialogues, grammar, exercises, tests and answers, plus 18 checkpoints. Pick a unit in the contents to open it. Red ground with a woven sash pattern.",
               unit="Unit", exercise="Exercise", check="Check", show="Show the answer", gap="Gap", letters="check the letters", lt="Lithuanian letters", skip="Skip to the text", nopage="There is no such page.", sections="Sections", search="Search", find="A word or a grammar topic", none="Nothing found.", found="Found", go_on="Continue", finish="Mark as finished", finished="Finished", of="of", cp="Checkpoint", contents="Contents", hide="Hide", name="English", about="About the book and cookies", ok="Got it", more="Read more",
               note="This is a free, independent textbook made with the help of AI, so it may contain mistakes. Cookies only save your choice of language, theme and answers panel, and the units you have finished.", light="Light theme", dark="Dark theme", prev="Previous", next="Next",
               fail="This unit did not load. Reload the page.", start="Start with unit 1", answers="Answers", wait="Loading…",
               script="Show the audio text", heard="Listen\\b|Dictation", texts="Texts to read aloud",
               goal=["First conversations", "Everyday life", "Independent communication", "Work and society", "Full command"]),
}


def order():
    """(level, name) in study order: a checkpoint after every fourth unit."""
    out = []
    for n in range(1, 73):
        lv = LEVELS[next(i for i, last in enumerate([16, 32, 48, 64, 72]) if n <= last)]
        out.append((lv, f"u{n:02d}"))
        if n % 4 == 0:
            out.append((lv, f"cp{n // 4}"))
    return out


def add_scripts(body, t):
    """Put the text of every listening task, hidden, right under the task."""
    at = re.search(rf'<h2>{t["texts"]}', body).start()
    main, texts = body[:at], body[at:]
    rows = re.findall(r"<tr>\s*<td>(.*?)</td>\s*<td>(.*?)</td>\s*</tr>", texts[:texts.index("<h2>", 4)], re.S)
    rows += re.findall(r"<li>(\D+ \d+): (.*?)</li>", texts[:texts.index("<h2>", 4)], re.S)
    assert rows, "no audio texts"
    for key, script in rows:
        nums, parts = re.findall(r"\d+", key), [script]
        if len(nums) > 1:
            parts = script.split(" · ")
        assert len(nums) == len(parts), key
        for n, part in zip(nums, parts):
            box = f'<details class="audio"><summary>{t["script"]}</summary><p>{part}</p></details>'
            if key[0].isdigit():      # exercise
                pat = rf"(<p><strong>(?:\w+ {n}</strong>|{n}\. ).*?</p>)"
            elif re.match("Текст|Text", key):   # checkpoint
                pat = rf"(<p><strong>{key}\..*?</p>)"
            else:                     # test item: last table before the notes
                pat = rf"(<tr>\s*<td>{n}</td>\s*<td>(?:{t['heard']})[^<]*)(?=</td>)"
            main, k = re.subn(pat, lambda m: m[1] + box, main, flags=re.S)
            assert k == 1, (key, n, k)
    tasks = re.findall(rf"(?:<p><strong>(?:\w+ \d+</strong> \([^)]*\)\. |\d+\. )|<td>\d+</td>\s*<td>)(?:{t['heard']}).*?(?:</p>|</td>)(.{{0,30}})", main, re.S)
    boxes = main.count('class="audio"')
    assert boxes >= len(tasks), (boxes, len(tasks))
    t["n"] = t.get("n", 0) + boxes
    t["tasks"] = t.get("tasks", 0) + len(tasks)
    return main + texts


def convert(text, t):
    body = markdown.markdown(text, extensions=["tables", "sane_lists"])
    body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    body = labels(body)
    group = r'(?:<h3>[^\n]*</h3>|<p><strong>[^\n]*</strong></p>)\n<div class="scroll">(?:(?!</div>).)*</div>\n'
    words, rest = re.split(r"(?=<h2>[^<]* 1\. )", body, maxsplit=1) if re.search(r"<h2>[^<]* 1\. ", body) else ("", body)
    words = re.sub(rf"(?:{group}){{2,}}", lambda m: '<div class="groups">' + re.sub(group, r"<section>\g<0></section>", m[0], flags=re.S)
                   + "</div>\n", words, flags=re.S)          # word lists side by side on a wide screen
    body = add_scripts(words + rest, t)
    head = re.search(rf'<h2>{t["answers"]}</h2>', body)
    assert head, "no answers section"
    return [body[:head.start()], body[head.end():]]          # the page, its answers (side panel)


def slug(name):
    return ("unit-" + name[1:].lstrip("0") if name[0] == "u" else "checkpoint-" + name[2:]) + ".html"


def icon(d):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'


HOME = icon("M4 5a2 2 0 0 1 2-2h14v18H6a2 2 0 0 1-2-2zM4 18a2 2 0 0 1 2-2h14")
LIST = icon("M4 6h16M4 12h16M4 18h10")
LOOK = icon("M20 20l-4.5-4.5M11 17a6 6 0 1 0 0-12 6 6 0 0 0 0 12z")
MODE = """<script>{let m;try{m=document.cookie.match(/lt-book-mode=(\\w+)/)?.[1]??localStorage['lt-book-mode']}catch{}const r=document.documentElement;r.className='js';if(m)r.dataset.mode=m}</script>"""
ASSETS = ROOT / "tools/site_assets"
SEEN = ("unit", "cp", "light", "dark", "finish", "finished", "of", "go_on", "found", "none", "fail", "letters", "lt")      # texts the script needs


def page(ed, path, title, meta, body, data, up="../", index=True):
    """One HTML document. path is the address without the language, '' for the contents."""
    v = lambda f: up + f + "?v=" + hashlib.sha256((ASSETS / f).read_bytes()).hexdigest()[:8]
    links = "".join(f'<link rel="alternate" hreflang="{e}" href="{BASE}/{e}/{path}">\n' for e in T) + f'<link rel="alternate" hreflang="x-default" href="{BASE}/{"en/" + path if path else ""}">\n'
    head = f'<link rel="canonical" href="{BASE}/{ed}/{path}">\n{links}' if index else '<meta name="robots" content="noindex">\n'
    e = html.escape
    return f"""<!DOCTYPE html>
<html lang="{ed}"><head><meta charset="utf-8"><title>{e(title)}</title>
<meta name="description" content="{e(meta)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
{head}<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(meta)}"><meta property="og:type" content="website"><meta name="theme-color" content="#8d1527">
<link rel="icon" href="{up}icon.svg" type="image/svg+xml">
<link rel="preload" href="{up}fonts/noto-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{v("book.css")}">
{MODE}</head><body>
{body}
<script type="application/json" id="data">{json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")}</script><script src="{v("book.js")}"></script></body></html>
"""


def settings(t, ed, file):
    other = "en" if ed == "ru" else "ru"
    return (f'<div class="set"><a class="btn lang" href="../{other}/{file}" lang="{other}" hreflang="{other}" title="{T[other]["name"]}" aria-label="{T[other]["name"]}">{other.upper()}</a>'
            f'<button class="btn mode"></button></div>')


def notice(t, about):
    return f'<div id="note" role="region" aria-label="{t["about"]}" hidden><p>{t["note"]}</p><a href="{about}">{t["more"]}</a><button>{t["ok"]}</button></div>'


def main():
    out, plan, names = ROOT / "site", order(), {}
    legal = re.split(r"(?m)^\[(en|ru)\]\n", (ROOT / "tools/site_disclaimer.txt").read_text(encoding="utf-8"))
    legal = {ed: markdown.markdown(x.replace("{email}", f"[{EMAIL}](mailto:{EMAIL})")) for ed, x in zip(legal[1::2], legal[2::2])}
    out.mkdir(exist_ok=True)
    for f in out.iterdir():                    # the folder itself stays: it may be open in another program
        shutil.rmtree(f) if f.is_dir() else f.unlink()
    for f in ("book.css", "book.js", "icon.svg"):
        shutil.copy(ASSETS / f, out / f)
    shutil.copytree(ASSETS / "fonts", out / "fonts")
    write = lambda path, s: (out / path).write_text(s, encoding="utf-8", newline="\n")
    md = {(ed, name): (ROOT / lv / ed / f"{name}.md").read_text(encoding="utf-8") for ed in T for lv, name in plan}
    for (ed, name), s in md.items():
        names[ed, name] = s.splitlines()[0].split(": ", 1)[1].strip()
    linked = table_plan({n: s for (ed, n), s in md.items() if ed == "ru"})
    for ed, t in T.items():
        (out / ed).mkdir()
        store, tb = {}, TABLES[ed]
        label = lambda n: f'{t["unit"]} {int(n[1:])}' if n[0] == "u" else f'{t["cp"]} {n[2:]}'
        ui, found, tasks, checks, fields = {k: t[k] for k in SEEN}, [], 0, 0, 0
        for i, (lv, name) in enumerate(plan):
            uid, here = name.replace("u0", "u"), f"{label(name)}. {names[ed, name]}"
            body, key, n, k = shape(*convert(md[ed, name], t), t, lithuanian(md["ru", name], md["en", name]))
            body = connect(body, md[ed, name], linked.get(name, []), ed, store)
            tasks, checks, fields = tasks + n, checks + k, fields + body.count('class="gap"')
            found += [[plain(a), b, fold(a + " " + b), u, s] for a, b, u, s in index(body, uid)]
            heads = [html.unescape(re.sub("<[^>]+>", "", h)) for h in re.findall(r"<h2[^>]*>(.*?)</h2>", body, re.S)]
            side = "".join(f'<a href="#s{j}">{html.escape(". ".join(re.split(r"[.:] ", h)[:2]))}</a>' for j, h in enumerate(heads))

            def turn(j, word, a, b):
                if not 0 <= j < len(plan):
                    return ""
                m = plan[j][1]
                return f'<a class="btn" href="{slug(m)}" rel="{"prev" if a else "next"}" aria-label="{word}: {label(m)}" title="{html.escape(label(m) + ". " + names[ed, m])}">{a}<span class="w">{label(m)}</span>{b}</a>'
            nxt = f'<a class="btn" href="{slug(plan[i + 1][1])}">{label(plan[i + 1][1])}. {html.escape(names[ed, plan[i + 1][1]])} →</a>' if i + 1 < len(plan) else ""
            first = re.search(r"<p[^>]*>(.*?)</p>", body, re.S)[1]
            meta = " ".join(html.unescape(re.sub("<[^>]+>", "", first)).split())
            meta = meta if len(meta) <= 200 else meta[:197].rsplit(" ", 1)[0] + "…"
            s = f"""<a class="btn skip" href="#text">{t["skip"]}</a>
<nav class="bar" aria-label="{t["contents"]}">{turn(i - 1, t["prev"], "←", "")}<a class="btn" href="index.html" aria-label="{t["contents"]}" title="{t["contents"]}">{HOME}<span class="w">{t["contents"]}</span></a><button class="btn" id="menu" aria-controls="side" aria-expanded="false" aria-label="{t["sections"]}" title="{t["sections"]}">{LIST}<span class="w">{t["sections"]}</span></button><span class="here">{html.escape(here)}</span><a class="btn look" href="index.html#search" aria-label="{t["search"]}" title="{t["search"]}">{LOOK}</a><button class="btn" id="ans" aria-controls="key" aria-expanded="false">{t["answers"]}</button>{turn(i + 1, t["next"], "", "→")}{settings(t, ed, slug(name))}</nav>
<div class="page"><nav id="side" aria-label="{t["sections"]}">{side}<p class="all"><a href="tables.html">{tb["title"]} →</a></p>{settings(t, ed, slug(name))}</nav>
<main id="text"><article>{body}<div class="end"><button class="btn" id="done"></button>{nxt}</div><p class="foot"><a href="index.html#about">{t["about"]}</a></p></article></main>
<aside id="key" aria-label="{t["answers"]}" hidden><div><h2>{t["answers"]}</h2><button class="btn shut">{t["hide"]}</button></div>{key}</aside></div>
{notice(t, "index.html#about")}"""
            write(f"{ed}/{slug(name)}", page(ed, slug(name), f"{here} · {t['title']}", meta, s, {"lang": ed, "id": uid, "ui": ui}))
        side, body = tables_page(store, ed)
        s = f"""<a class="btn skip" href="#text">{t["skip"]}</a>
<nav class="bar" aria-label="{t["contents"]}"><a class="btn" href="index.html" aria-label="{t["contents"]}" title="{t["contents"]}">{HOME}<span class="w">{t["contents"]}</span></a><button class="btn" id="menu" aria-controls="side" aria-expanded="false" aria-label="{t["sections"]}" title="{t["sections"]}">{LIST}<span class="w">{t["sections"]}</span></button><span class="here">{tb["title"]}</span><a class="btn look" href="index.html#search" aria-label="{t["search"]}" title="{t["search"]}">{LOOK}</a>{settings(t, ed, "tables.html")}</nav>
<div class="page"><nav id="side" aria-label="{t["sections"]}">{side}{settings(t, ed, "tables.html")}</nav>
<main id="text"><article class="tables">{body}<p class="foot"><a href="index.html#about">{t["about"]}</a></p></article></main></div>
{notice(t, "index.html#about")}"""
        write(f"{ed}/tables.html", page(ed, "tables.html", f"{tb['title']} · {t['title']}", tb["lead"], s, {"lang": ed, "ui": ui, "tables": True}))
        rows = f"window.bookSearch={json.dumps(found, ensure_ascii=False)};\n"
        write(f"{ed}/search.js", rows)
        levels = ""
        topic = [row.split(" | ")[1 if ed == "ru" else 2].strip() for row in (ROOT / "plan/grammar_titles.txt").read_text(encoding="utf-8").splitlines()]
        assert len(topic) == 72, "one line per unit"
        two = lambda n: f'<span>{html.escape(names[ed, n])}<small>{html.escape(topic[int(n[1:]) - 1][0].upper() + topic[int(n[1:]) - 1][1:])}</small></span>'
        for g, lv in zip(t["goal"], LEVELS):
            li = "".join(f'<li data-id="{n.replace("u0", "u")}"{"" if n[0] == "u" else " class=cp"}><a href="{slug(n)}">' + (f"<b>{int(n[1:])}</b>{two(n)}" if n[0] == "u" else label(n)) + "</a></li>"
                         for l, n in plan if l == lv)
            levels += f'<section class="lv"><div><h2>{lv}</h2><p>{g}</p><p class="n"></p></div><ul>{li}</ul></section>\n'
        s = f"""<header id="cover"><div><h1>{t["title"]}</h1><p>{t["lead"]}</p><a class="go" href="unit-1.html">{t["start"]}</a>{settings(t, ed, "index.html")}</div>
{(ASSETS / "sash.svg").read_text(encoding="utf-8")}</header>
<main id="toc"><div class="find" role="search"><label for="q">{t["search"]}</label><input id="q" type="search" autocomplete="off" placeholder="{t["find"]}"><div id="hits"></div></div>
<p class="all"><a href="tables.html">{tb["title"]} →</a></p>
{levels}</main><footer id="about"><h2>{t["about"]}</h2>{legal[ed]}</footer>
{notice(t, "#about")}"""
        write(f"{ed}/index.html", page(ed, "", t["title"], t["meta"], s, {"lang": ed, "ui": ui, "search": "search.js?v=" + hashlib.sha256(rows.encode()).hexdigest()[:8]}))
        print(ed, len(plan), "pages;", tasks, "exercises,", checks, "answer blocks,", fields, "input fields,", len(found), "search rows;", t["n"], "audio texts")
    # the root sends the reader to a language, and old one-page links (#ru/u5/3) to the new pages
    both = " ".join(f'<a class="go" href="{ed}/index.html" lang="{ed}">{t["name"]}</a>' for ed, t in T.items())
    s = page("en", "", TITLE, " ".join(t["meta"] for t in T.values()), "", {}, up="")
    s = s[:s.index("<script type=\"application/json\"")].replace(f'href="{BASE}/en/">', f'href="{BASE}/">', 1).replace(MODE, """<script>{
const h=location.hash.match(/^#(?:(ru|en)\\/)?([a-z]*)(\\d*)\\/?(\\d*)$/)||[];let l=h[1];
try{l??=document.cookie.match(/lt-book-lang=(ru|en)/)?.[1]??localStorage['lt-book-lang']}catch{}
if(l!=='ru'&&l!=='en')l=navigator.language.startsWith('ru')?'ru':'en';
location.replace(l+'/'+(h[3]?(h[2]==='u'?'unit-':'checkpoint-')+h[3]+'.html'+(h[4]?'#s'+h[4]:''):'index.html'+(h[2]==='about'||h[2]==='search'?'#'+h[2]:'')))}</script>""")
    write("index.html", s + f'<header><div><h1>{TITLE}</h1><p>{both}</p></div></header></body></html>\n')
    s = page("en", "", T["en"]["nopage"], T["en"]["nopage"], "", {}, up="/", index=False)
    write("404.html", s[:s.index("<script type=\"application/json\"")] + "<header><div>" + "".join(f'<h1 lang="{ed}">{t["nopage"]}</h1><p><a class="go" href="/{ed}/" lang="{ed}">{t["contents"]}</a></p>' for ed, t in T.items()) + "</div></header></body></html>\n")
    urls = ["", "tables.html"] + [slug(n) for _, n in plan]
    alt = lambda u: "".join(f'<xhtml:link rel="alternate" hreflang="{e}" href="{BASE}/{e}/{u}"/>' for e in T)
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
          + "".join(f"<url><loc>{BASE}/{ed}/{u}</loc>{alt(u)}</url>\n" for ed in T for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")


main()
