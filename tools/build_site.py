"""Build the readable book (one web page, Russian and English) from the built .md files.

python -X utf8 tools/build_site.py      -> site/index.html + site/units/ru|en/*.js + site/fonts (.js so that the book also opens from disk)
The .md files stay the source of truth; never edit site/ by hand.
"""
import html, json, pathlib, re, shutil
import markdown
from site_layout import fold, index, lithuanian, plain, shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEVELS = ["A1", "A2", "B1", "B2", "C1"]
EMAIL = "kalugin.office@gmail.com"          # the public contact address of LtTrainer
TITLE = "Литовский · Lithuanian A1–C1"
T = {
    "ru": dict(title="Литовский с нуля до C1", lead="72 урока и 18 контрольных работ. Объяснения на русском.",
               meta="Учебник литовского языка для говорящих по-русски, уровни A1–C1. 72 урока с диалогами, грамматикой, упражнениями, тестами и ответами, 18 контрольных работ. Выберите урок в оглавлении, чтобы открыть его. Красное поле с узором тканого пояса.",
               unit="Урок", exercise="Упражнение", check="Проверить", sections="Разделы", search="Поиск", find="Слово или тема грамматики", none="Ничего не найдено.", found="Найдено", go_on="Продолжить", finish="Отметить пройденным", finished="Пройдено", of="из", cp="Контрольная", contents="Оглавление", hide="Скрыть", name="Русский", about="Об учебнике и cookie", ok="Понятно", more="Подробнее",
               note="Это бесплатный независимый учебник, созданный с помощью ИИ, поэтому в нём могут быть ошибки. Файлы cookie сохраняют только ваш выбор языка, темы и панели ответов, а также пройденные уроки.", light="Светлая тема", dark="Тёмная тема", prev="Назад", next="Дальше",
               fail="Урок не загрузился. Обновите страницу.", start="Начать с урока 1", answers="Ответы", wait="Загружаю…",
               script="Показать текст аудио", heard="Послушайте|Диктант", texts="Тексты для чтения вслух",
               goal=["Первые разговоры", "Повседневная жизнь", "Самостоятельное общение", "Работа и общество", "Свободное владение"]),
    "en": dict(title="Lithuanian from zero to C1", lead="72 units and 18 checkpoints. Explained in English.",
               meta="A Lithuanian textbook for English speakers, levels A1 to C1. 72 units with dialogues, grammar, exercises, tests and answers, plus 18 checkpoints. Pick a unit in the contents to open it. Red ground with a woven sash pattern.",
               unit="Unit", exercise="Exercise", check="Check", sections="Sections", search="Search", find="A word or a grammar topic", none="Nothing found.", found="Found", go_on="Continue", finish="Mark as finished", finished="Finished", of="of", cp="Checkpoint", contents="Contents", hide="Hide", name="English", about="About the book and cookies", ok="Got it", more="Read more",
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
    group = r'(?:<h3>[^\n]*</h3>|<p><strong>[^\n]*</strong></p>)\n<div class="scroll">(?:(?!</div>).)*</div>\n'
    words, rest = re.split(r"(?=<h2>[^<]* 1\. )", body, maxsplit=1) if re.search(r"<h2>[^<]* 1\. ", body) else ("", body)
    words = re.sub(rf"(?:{group}){{2,}}", lambda m: '<div class="groups">' + re.sub(group, r"<section>\g<0></section>", m[0], flags=re.S)
                   + "</div>\n", words, flags=re.S)          # word lists side by side on a wide screen
    body = add_scripts(words + rest, t)
    head = re.search(rf'<h2>{t["answers"]}</h2>', body)
    assert head, "no answers section"
    return [body[:head.start()], body[head.end():]]          # the page, its answers (side panel)


def main():
    out = ROOT / "site"
    shutil.rmtree(out, ignore_errors=True)
    toc = [[lv, name.replace("u0", "u"), f"{i // 5 * 4 + 1:02d}-{i // 5 * 4 + 4:02d}", {}] for i, (lv, name) in enumerate(order())]
    for ed, t in T.items():
        (out / "units" / ed).mkdir(parents=True)
        blocks, found, tasks, checks = {}, [], 0, 0     # one file per four units + checkpoint
        for row, (lv, name) in zip(toc, order()):
            md = (ROOT / lv / ed / f"{name}.md").read_text(encoding="utf-8")
            row[3][ed] = md.splitlines()[0].split(": ", 1)[1].strip()
            pair = [(ROOT / lv / e / f"{name}.md").read_text(encoding="utf-8") for e in ("ru", "en")]
            body, key, n, k = shape(*convert(md, t), t, lithuanian(*pair))
            tasks, checks = tasks + n, checks + k
            found += [[plain(a), b, fold(a + " " + b), u, s] for a, b, u, s in index(body, row[1])]
            blocks[row[2]] = blocks.get(row[2], "") + f"book.{ed}.{row[1]}={json.dumps([body, key], ensure_ascii=False)};\n"
        for block, body in blocks.items():
            (out / "units" / ed / f"{block}.js").write_text(body, encoding="utf-8", newline="\n")
        (out / "units" / ed / "search.js").write_text(f"book.{ed}.find={json.dumps(found, ensure_ascii=False)};\n", encoding="utf-8", newline="\n")
        print(ed, tasks, "exercises,", checks, "answer blocks,", len(found), "search rows")
        print(ed, len(toc), "units and checkpoints in", len(blocks), "files;", t["n"], "audio texts under", t["tasks"], "listening tasks + checkpoint texts")
    keys = ("title", "lead", "start", "unit", "cp", "prev", "next", "fail", "goal", "contents", "wait", "answers", "hide", "name", "light", "dark", "about", "ok", "more", "note", "sections", "search", "find", "none", "found", "go_on", "finish", "finished", "of")
    uis = {ed: {k: t[k] for k in keys} for ed, t in T.items()}
    texts = re.split(r"(?m)^\[(en|ru)\]\n", (ROOT / "tools/site_disclaimer.txt").read_text(encoding="utf-8"))
    for ed, text in zip(texts[1::2], texts[2::2]):
        uis[ed]["legal"] = markdown.markdown(text.replace("{email}", f"[{EMAIL}](mailto:{EMAIL})"))
    shutil.copytree(ROOT / "tools/fonts", out / "fonts")
    s = (ROOT / "tools/site_template.html").read_text(encoding="utf-8")
    s = s.replace("@DATA@", json.dumps({"toc": toc, "uis": uis}, ensure_ascii=False)).replace("@TITLE@", TITLE)
    s = s.replace("@SEARCH@", html.escape(" ".join(t["meta"] for t in T.values())))
    (out / "index.html").write_text(s, encoding="utf-8", newline="\n")


main()
