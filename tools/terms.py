"""The grammar terms of the book, one wording for all units, Lithuanian first: *Kilmininkas* (Родительный) **ko? kieno?** (кого? чего? чей?)
In the sources a Lithuanian term is in *italics* (it is not a word to learn), Lithuanian words and questions are **bold**.
CASES, TERMS: labels for table cells. GLOSSARY: the table of terms on tables.html.
python -X utf8 tools/terms.py      lists table cells and topic titles that name a case in another way"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
CASES = {     # Lithuanian, Russian, English, questions, in Russian, in English, what it is for
    "nom": ("Vardininkas", "Именительный", "Nominative", "kas?", "кто? что?", "who? what?", "кто действует, что это||who acts, what it is"),
    "gen": ("Kilmininkas", "Родительный", "Genitive", "ko? kieno?", "кого? чего? чей?", "of whom? of what? whose?", "чей, чего нет, сколько чего; после **iš, be, nuo, prie, iki**||whose, what is missing, how much of what; after **iš, be, nuo, prie, iki**"),
    "dat": ("Naudininkas", "Дательный", "Dative", "kam?", "кому? чему?", "to whom? to what?", "кому, для кого; срок: **kuriam laikui?** (на какой срок?)||to whom, for whom; a time limit: **kuriam laikui?** (for how long?)"),
    "acc": ("Galininkas", "Винительный", "Accusative", "ką?", "кого? что?", "whom? what?", "что вижу, беру; время: **kada?** (когда?), **kiek laiko?** (как долго?); после **į, pas, per, apie, pro**||what I see or take; time: **kada?** (when?), **kiek laiko?** (how long?); after **į, pas, per, apie, pro**"),
    "ins": ("Įnagininkas", "Творительный", "Instrumental", "kuo? su kuo?", "кем? чем? с кем? с чем?", "by what? as what? with whom?", "чем, на чём, кем работаю; после **su**||by means of what, as what; after **su**"),
    "loc": ("Vietininkas", "Местный", "Locative", "kur? kame?", "где? в ком? в чём?", "where? in whom? in what?", "место без предлога||a place, with no preposition"),
}
WHICH = {     # the questions to an adjective
    "nom": ("koks? kokia?", "какой? какая?", "what kind?", "kokie? kokios?", "какие?"), "gen": ("kokio? kokios?", "какого? какой?", "of what kind?", "kokių?", "каких?"),
    "dat": ("kokiam? kokiai?", "какому? какой?", "to what kind?", "kokiems? kokioms?", "каким?"), "acc": ("kokį? kokią?", "какого? какой? какую?", "what kind?", "kokius? kokias?", "каких? какие?"),
    "ins": ("kokiu? kokia?", "каким? какой?", "with what kind?", "kokiais? kokiomis?", "какими?"), "loc": ("kokiame? kokioje?", "в каком? в какой?", "in what kind?", "kokiuose? kokiose?", "в каких?"),
}


def case(c, more=("", ""), questions=None):
    """The label of a case; more: a note like (", множественное число", ", plural"); questions: (lt, ru, en) if not the usual ones."""
    name, r, e, *usual = CASES[c][:6]
    q, qr, qe = questions or usual
    return "*%s* {(%s%s)||(%s%s)} **%s** {(%s)||(%s)}" % (name, r, more[0], e, more[1], q, qr, qe)


def which(c, plural=False, more=("", "")):
    s, ru, en, p, pru = WHICH[c]
    return case(c, more, (p, pru, en) if plural else (s, ru, en))


JIS, JI = "**jis** {(он, мужской род)||(he, masculine)}", "**ji** {(она, женский род)||(she, feminine)}"
JIE, JOS = "**jie** {(они, мужской род)||(they, masculine)}", "**jos** {(они, женский род)||(they, feminine)}"
PERSONS = {
    "**aš**": "**aš** {(я)||(I)}", "**tu**": "**tu** {(ты)||(you, one person)}", "**mes**": "**mes** {(мы)||(we)}", "**jūs**": "**jūs** {(вы)||(you, several or polite)}",
    "**jis**": "**jis** {(он)||(he)}", "**ji**": "**ji** {(она)||(she)}", "**jie**": "**jie** {(они)||(they)}", "**jos**": "**jos** {(они, только женщины)||(they, women only)}",
    "**jis, ji**": "**jis, ji** {(он, она)||(he, she)}", "**jie, jos**": "**jie, jos** {(они)||(they)}", "**jis, ji, jie, jos**": "**jis, ji, jie, jos** {(он, она, они)||(he, she, they)}",
}
TERMS = {     # other terms in the tables: native name (ru, en) -> Lithuanian
    ("Падеж", "Case"): "Linksnis", ("Глагол", "Verb"): "Veiksmažodis", ("Предлог", "Preposition"): "Prielinksnis", ("Союз", "Conjunction"): "Jungtukas",
    ("Приставка", "Prefix"): "Priešdėlis", ("Суффикс", "Suffix"): "Priesaga", ("Частица", "Particle"): "Dalelytė", ("Причастие", "Participle"): "Dalyvis", ("Окончание", "Ending"): "Galūnė",
    ("Род", "Gender"): "Giminė", ("Мужской род", "Masculine"): "Vyriškoji giminė", ("Женский род", "Feminine"): "Moteriškoji giminė",
    ("Единственное число, один", "Singular, one"): "Vienaskaita", ("Множественное число, много", "Plural, many"): "Daugiskaita", ("Множественное число", "Plural"): "Daugiskaita",
    ("Инфинитив", "Infinitive"): "Bendratis", ("Настоящее время", "Present tense"): "Esamasis laikas", ("Прошедшее однократное время", "Simple past tense"): "Būtasis kartinis laikas",
    ("Прошедшее многократное время, раньше часто", "Past frequentative tense, used to"): "Būtasis dažninis laikas", ("Будущее время", "Future tense"): "Būsimasis laikas",
    ("Повелительное наклонение", "Imperative mood"): "Liepiamoji nuosaka", ("Сослагательное наклонение, «бы»", "Conditional mood, would"): "Tariamoji nuosaka",
    ("Сравнительная степень, более", "Comparative, more"): "Aukštesnysis laipsnis", ("Превосходная степень, самый", "Superlative, most"): "Aukščiausiasis laipsnis",
    ("Местоимение", "Pronoun"): "Įvardis",
}


def term(lt):
    ru, en = next(k for k, v in TERMS.items() if v == lt)
    return f"*{lt}* {{({ru})||({en})}}"


def questions(c):
    _, _, _, q, qr, qe, _ = CASES[c]
    s, sr, se, *_ = WHICH[c]
    return f"**{q}** {{({qr})||({qe})}} | **{s}** {{({sr})||({se})}}"


GLOSSARY = [     # heading, column names, rows
    ("*Linksniai* {(Падежи)||(Cases)}", "{Падеж||Case} | {Кто, что||Noun} | {Какой||Adjective} | {Для чего||What for}",
     [f"*{n}* {{({r})||({e})}} | {questions(c)} | {{{use}}}" for c, (n, r, e, *_, use) in CASES.items()]
     + ["*Šauksmininkas* {(Звательный)||(Vocative)} | {нет вопроса||no question} | | {зовём по имени: **Jonai!**||calling someone: **Jonai!**}"]),
    ("*Asmenys* {(Лица)||(Persons)}", "{Местоимение||Pronoun} | {Лицо и число||Person and number} | {Когда||When}",
     [f"{PERSONS[p]} | {{{who}}} | {{{when}}}" for p, who, when in [
         ("**aš**", "первое, единственное||first, singular", "говорю о себе||I speak about myself"), ("**tu**", "второе, единственное||second, singular", "один человек, свой||one person I know well"),
         ("**jis, ji**", "третье, единственное||third, singular", "**jis** мужчина или слово мужского рода, **ji** женщина или слово женского рода||**jis** a man or a masculine noun, **ji** a woman or a feminine noun"),
         ("**mes**", "первое, множественное||first, plural", "я и другие||I and others"), ("**jūs**", "второе, множественное||second, plural", "несколько человек или вежливо к одному||several people, or one person politely"),
         ("**jie, jos**", "третье, множественное||third, plural", "**jie** мужчины или все вместе, **jos** только женщины; у глагола одна форма для **jis, ji, jie, jos**||**jie** men or a mixed group, **jos** women only; the verb has one form for **jis, ji, jie, jos**")]]),
    ("*Giminė ir skaičius* {(Род и число)||(Gender and number)}", "{Название||Term} | {Пример||Example}",
     [f"{term(a)} | {b}" for a, b in [("Vyriškoji giminė", "**jis, jie; geras draugas**"), ("Moteriškoji giminė", "**ji, jos; gera draugė**"), ("Vienaskaita", "**draugas**"), ("Daugiskaita", "**draugai**")]]),
    ("*Veiksmažodis* {(Глагол)||(The verb)}", "{Название||Term} | {Вопрос||Question} | {Пример||Example}",
     [f"{term(a)} | {b} | {c}" for a, b, c in [
         ("Bendratis", "**ką daryti?** {(что делать?)||(to do what?)}", "**dirbti**"), ("Esamasis laikas", "**ką daro?** {(что делает?)||(what does he do?)}", "**dirba**"),
         ("Būtasis kartinis laikas", "**ką darė?** {(что делал, сделал?)||(what did he do?)}", "**dirbo**"), ("Būtasis dažninis laikas", "**ką darydavo?** {(что делал часто?)||(what did he use to do?)}", "**dirbdavo**"),
         ("Būsimasis laikas", "**ką darys?** {(что будет делать?)||(what will he do?)}", "**dirbs**"), ("Tariamoji nuosaka", "**ką darytų?** {(что делал бы?)||(what would he do?)}", "**dirbtų**"),
         ("Liepiamoji nuosaka", "", "**dirbk! dirbkite!**")]]),
    ("*Pagrindinės formos* {(Главные формы глагола)||(The main forms of a verb)}", "{Форма||Form} | {Пример||Example} | {Что от неё строим||What it builds}",
     ["{Первая: инфинитив||First: infinitive} | **dirbti** | {прошедшее многократное, будущее, повелительное, сослагательное||past frequentative, future, imperative, conditional}",
      "{Вторая: настоящее время, он||Second: present, he} | **dirba** | {настоящее время||present}", "{Третья: прошедшее время, он||Third: past, he} | **dirbo** | {прошедшее однократное||simple past}"]),
]


def glossary():
    """[(heading, markdown table)] in both languages at once ({ru||en})."""
    return [(name, "\n".join([f"| {head} |", "|" + "---|" * (head.count(" | ") + 1)] + [f"| {r} |" for r in rows])) for name, head, rows in GLOSSARY]


def check():
    names = "|".join(f"{r}|{e}" for _, r, e, *_ in CASES.values())
    known = "|".join(r for r, _ in TERMS)
    bad = 0
    for f in sorted(ROOT.glob("*/source/*.txt")):
        step = ""
        for i, line in enumerate(f.read_text(encoding="utf-8").split("\n"), 1):
            step = line if line.startswith("## ") else step
            if "Шаг 3" in step and line.startswith("### {") and re.search(rf"^### \{{(?:{names})[^|]* падеж(?! после)", line):
                bad += 1
                print(f.stem, i, line)
            if not line.startswith("|") or not re.search(r"Шаг [23]", step):
                continue
            for cell in re.split(r"(?<!\|)\|(?!\|)", line)[1:-1]:
                cell = cell.strip()
                other = re.match(rf"\{{(?:{known})(?:\|\||,)", cell)          # a term with no Lithuanian
                native = re.match(rf"\{{(?:{names})[^{{}}]*\}} (?:\*\*|$)", cell)
                alone = re.fullmatch(rf"\{{(?:{names})\|\|[^{{}}]*\}}", cell, re.I)          # a case with no question
                short = re.search(r"\{[^{}]*(?<![а-яё])(?:им|род|дат|вин|тв|твор|местн|мест)\.[^{}]*\|\|", cell, re.I)
                only = re.fullmatch(r"\{(?:Кто|Что|Кого|Чего|Кому|С кем|С чем|Чем|Где)\?[^{}]*\}", cell, re.I)     # a question with no Lithuanian
                if alone or short or only or other or native:
                    bad += 1
                    print(f.stem, i, cell)
    print("cells to fix:", bad)


if __name__ == "__main__":
    check()
