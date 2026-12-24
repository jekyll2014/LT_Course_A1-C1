"""The grammar terms of the book, one wording for all units: native name + Lithuanian question + native question.
CASES, FORMS: labels for table cells, as they stand in the sources. GLOSSARY: the table of terms on tables.html.
python -X utf8 tools/terms.py      lists table cells that name a case in another way"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CASES = {     # Lithuanian name, Russian, English, question, Russian question, English question, what it is for
    "nom": ("vardininkas", "Именительный", "Nominative", "kas?", "кто? что?", "who? what?", "кто действует, что это||who acts, what it is"),
    "gen": ("kilmininkas", "Родительный", "Genitive", "ko?", "кого? чего?", "of whom? of what?", "чей, чего нет, сколько||whose, what is missing, how much"),
    "dat": ("naudininkas", "Дательный", "Dative", "kam?", "кому? чему?", "to whom? to what?", "кому, для кого||to whom, for whom"),
    "acc": ("galininkas", "Винительный", "Accusative", "ką?", "кого? что?", "whom? what?", "что вижу, беру; когда||what I see or take; when"),
    "ins": ("įnagininkas", "Творительный", "Instrumental", "kuo?", "кем? чем?", "by whom? with what?", "чем, на чём, кем работаю; **su kuo?** с кем, с чем||by means of what, as what; **su kuo?** with whom, with what"),
    "loc": ("vietininkas", "Местный", "Locative", "kur?", "где?", "where?", "место без предлога||a place, with no preposition"),
}


def case(c, number="", lt=None, ru=None, en=None):
    """The label of a case; number: sg, pl or ''; another question if given."""
    _, r, e, q, qr, qe, _ = CASES[c]
    more = {"": ("", ""), "sg": (", единственное число", " singular"), "pl": (", множественное число", " plural")}[number]
    return "{%s%s||%s%s} **%s** {(%s)||(%s)}" % (r, more[0], e, more[1], lt or q, ru or qr, en or qe)


JIS, JI = "**jis** {(он, мужской род)||(he, masculine)}", "**ji** {(она, женский род)||(she, feminine)}"
JIE, JOS = "**jie** {(они, мужской род)||(they, masculine)}", "**jos** {(они, женский род)||(they, feminine)}"
PERSONS = {
    "**aš**": "**aš** {(я)||(I)}", "**tu**": "**tu** {(ты)||(you, one person)}", "**mes**": "**mes** {(мы)||(we)}", "**jūs**": "**jūs** {(вы)||(you, several or polite)}",
    "**jis**": "**jis** {(он)||(he)}", "**ji**": "**ji** {(она)||(she)}", "**jie**": "**jie** {(они)||(they)}", "**jos**": "**jos** {(они, только женщины)||(they, women only)}",
    "**jis, ji**": "**jis, ji** {(он, она)||(he, she)}", "**jie, jos**": "**jie, jos** {(они)||(they)}", "**jis, ji, jie, jos**": "**jis, ji, jie, jos** {(он, она, они)||(he, she, they)}",
}
GLOSSARY = [     # heading, column names, rows
    ("Падежи||Cases", "По-русски||English | По-литовски||Lithuanian | Вопрос||Question | Для чего||What for",
     [f"{r}||{e} | *{n}* | **{q}** {{({qr})||({qe})}} | {{{use}}}" for n, r, e, q, qr, qe, use in CASES.values()]
     + ["Звательный||Vocative | *šauksmininkas* | {нет вопроса||no question} | {зовём по имени: **Jonai!**||calling someone: **Jonai!**}"]),
    ("Лицо||Persons", "По-литовски||Lithuanian | По-русски||English | Когда||When",
     ["**aš** | {я||I} | {первое лицо, единственное число||first person singular}", "**tu** | {ты||you} | {второе лицо; один человек, свой||second person; one person you know well}",
      "**jis, ji** | {он, она||he, she} | {третье лицо, единственное число||third person singular}", "**mes** | {мы||we} | {первое лицо, множественное число||first person plural}",
      "**jūs** | {вы||you} | {второе лицо; несколько человек или вежливо||second person; several people or polite}",
      "**jie, jos** | {они||they} | {третье лицо; **jie** мужчины или все вместе, **jos** только женщины. У глагола одна форма для **jis, ji, jie, jos**||third person; **jie** men or a mixed group, **jos** women only. The verb has one form for **jis, ji, jie, jos**}"]),
    ("Род и число||Gender and number", "По-русски||English | По-литовски||Lithuanian | Пример||Example",
     ["Мужской род||Masculine | *vyriškoji giminė* | **jis, jie; geras draugas**", "Женский род||Feminine | *moteriškoji giminė* | **ji, jos; gera draugė**",
      "Единственное число (один)||Singular (one) | *vienaskaita* | **draugas**", "Множественное число (много)||Plural (more than one) | *daugiskaita* | **draugai**"]),
    ("Глагол||The verb", "По-русски||English | По-литовски||Lithuanian | Вопрос||Question | Пример||Example",
     ["Инфинитив||Infinitive | *bendratis* | **ką daryti?** {(что делать?)||(to do what?)} | **dirbti**",
      "Настоящее время||Present tense | *esamasis laikas* | **ką daro?** {(что делает?)||(what does he do?)} | **dirba**",
      "Прошедшее однократное время||Simple past tense | *būtasis kartinis laikas* | **ką darė?** {(что делал, сделал?)||(what did he do?)} | **dirbo**",
      "Прошедшее многократное время||Past frequentative tense | *būtasis dažninis laikas* | **ką darydavo?** {(что делал часто?)||(what did he use to do?)} | **dirbdavo**",
      "Будущее время||Future tense | *būsimasis laikas* | **ką darys?** {(что будет делать?)||(what will he do?)} | **dirbs**",
      "Сослагательное наклонение («бы»)||Conditional mood (would) | *tariamoji nuosaka* | **ką darytų?** {(что делал бы?)||(what would he do?)} | **dirbtų**",
      "Повелительное наклонение||Imperative mood | *liepiamoji nuosaka* | | **dirbk! dirbkite!**"]),
    ("Главные формы глагола||The main forms of a verb", "Форма||Form | Пример||Example | Что от неё строим||What it builds",
     ["Первая: инфинитив||First: infinitive | **dirbti** | {прошедшее многократное, будущее, повелительное, сослагательное||past frequentative, future, imperative, conditional}",
      "Вторая: настоящее время, он||Second: present, he | **dirba** | {настоящее время||present}", "Третья: прошедшее время, он||Third: past, he | **dirbo** | {прошедшее однократное||simple past}"]),
]


def glossary():
    """[(heading, markdown table)] in both languages at once ({ru||en})."""
    out = []
    for name, head, rows in GLOSSARY:
        cells = lambda row: " | ".join("{%s}" % c if "||" in c and "{" not in c else c for c in re.split(r" \| ", row))
        n = head.count(" | ") + 1
        out.append(("{%s}" % name, "\n".join(["| " + cells(head) + " |", "|" + "---|" * n] + ["| " + cells(r) + " |" for r in rows])))
    return out


def check():
    names = "|".join(f"{r}|{e}" for _, r, e, *_ in CASES.values())
    bad = 0
    for f in sorted(ROOT.glob("*/source/*.txt")):
        step = ""
        for i, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            step = line if line.startswith("## ") else step
            if not line.startswith("|") or not re.search(r"Шаг [23]", step):
                continue
            for cell in re.split(r"(?<!\|)\|(?!\|)", line)[1:-1]:
                cell = cell.strip()
                alone = re.fullmatch(rf"\{{(?:{names})\|\|[^{{}}]*\}}", cell, re.I)          # a case with no question
                short = re.search(r"\{[^{}]*(?<![а-яё])(?:им|род|дат|вин|тв|твор|местн|мест)\.[^{}]*\|\|", cell, re.I)
                only = re.fullmatch(r"\{(?:Кто|Что|Кого|Чего|Кому|С кем|С чем|Чем|Где)\?[^{}]*\}", cell, re.I)     # a question with no Lithuanian
                if alone or short or only:
                    bad += 1
                    print(f.stem, i, cell)
    print("cells to fix:", bad)


if __name__ == "__main__":
    check()
