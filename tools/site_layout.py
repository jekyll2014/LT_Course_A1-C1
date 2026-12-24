"""Turns the plain HTML of one unit into the page layout: marks Lithuanian, wraps exercises and dialogues in blocks,
puts each answer under its exercise. Used by build_site.py."""
import re, unicodedata
from bs4 import BeautifulSoup, NavigableString

CYR = re.compile("[а-яё]", re.I)
WORD = re.compile(r"[^\W\d_]+")


def fold(s):
    """Lower case without stress marks and Lithuanian letter marks, for search."""
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


def plain(s):
    """Without stress marks, Lithuanian letters kept."""
    s = "".join(c for c in unicodedata.normalize("NFD", s) if c not in "\u0300\u0301\u0303")
    return unicodedata.normalize("NFC", s)


def lithuanian(ru_md, en_md):
    """What is Lithuanian in a unit: bold text without Cyrillic in the Russian edition. Returns (words, hints in brackets)."""
    bold = [b for b in re.findall(r"\*\*(.+?)\*\*", ru_md) if not CYR.search(b) and re.search(r"[^\W\d_]", b) and not re.fullmatch(r"\(?E\d*\)?", b)]
    both = set(re.findall(r"\((\w[^()\n]*)\)", ru_md)) & set(re.findall(r"\((\w[^()\n]*)\)", en_md))
    return {w for b in bold for w in WORD.findall(b.lower())}, {h for h in both if not CYR.search(h) and re.search(r"[a-zžėšųįąęčū]{2}", h) and not re.search(r"\d", h)}


def is_lt(text, words):
    if CYR.search(text) or re.fullmatch(r"\(?E\d*\)?", text.strip()):
        return False
    w = WORD.findall(text.lower())
    return bool(w) and sum(x in words for x in w) * 2 > len(w)


def mark(soup, lt):
    words, hints = lt
    for b in soup.find_all("strong"):
        if is_lt(b.get_text(), words):
            b.name, b["lang"] = "b", "lt"
    for li in soup.find_all(["li", "td"]):
        if not li.find("b"):
            continue
        for node in [n for n in li.children if isinstance(n, NavigableString)]:
            m = re.search(r"\((\w[^()]*)\)", node)
            if m and m[1] in hints:
                span = soup.new_tag("span", lang="lt")
                span.string = m[1]
                node.replace_with(node[:m.start(1)], span, node[m.end(1):])
    for p in soup.find_all(["p", "li", "td", "th"]):           # wholly Lithuanian text is plain reading text
        bs = [c for c in p.children if getattr(c, "name", None) == "b"]
        rest = "".join(c for c in p.children if isinstance(c, NavigableString))
        if bs and not re.search(r"[^\W\d_]", rest) and not p.find(["em", "strong"]):
            p["class"] = p.get("class", []) + ["t"]
    for th in soup.find_all("th"):
        th["scope"] = "col"


def answers(soup):
    """{key in the first column: answer HTML}, notes [(exercise numbers, html)]"""
    out = {}
    table = soup.find("table")
    for tr in table.find_all("tr")[1:]:
        k, v = tr.find_all("td")[:2]
        h = v.decode_contents().strip()
        parts = h.split(" · ")
        if len(parts) > 1 and all(re.match(r"(?:<b[^>]*>)?\d+", p) for p in parts):
            h = "".join(f"<span>{p}</span>" for p in parts)
        out[k.get_text(strip=True)] = h
    notes = []
    for p in soup.find_all("p"):
        nums = re.findall(r"\d+", p.get_text())
        if nums and not p.find("b"):
            notes.append((nums, str(p)))
    return out, notes


def variants(s):
    """'kitaip (antraip)' -> kitaip|antraip; 'ruginė (rugių) duona' -> ruginė duona|rugių duona"""
    m = re.fullmatch(r"(.*?)(\S+) \(([^)]+)\)(.*)", s)
    return "|".join([m[1] + m[2] + m[4], m[1] + m[3] + m[4], s]) if m else s


def gaps(B, lists, answer, x, t):
    """Input fields where a numbered line has one gap and the answers give one Lithuanian form for it."""
    got = {}
    for s in answer.select("span"):
        m = re.fullmatch(r'(\d+)\)? <b lang="lt">([^<]*)</b>', s.decode_contents())
        if m:
            got[int(m[1])] = m[2]
    n = 0
    for ol in lists:
        for i, li in enumerate(ol.find_all("li", recursive=False), int(ol.get("start", 1))):
            nodes = [s for s in li.find_all(string=re.compile("…"))]
            if i not in got or len(nodes) != 1 or nodes[0].count("…") != 1:
                continue
            a, b = nodes[0].split("…")
            field = B.new_tag("input", attrs={"class": "gap", "data-x": x, "data-a": variants(got[i]), "lang": "lt", "aria-label": f'{t["gap"]} {i}',
                                              "autocomplete": "off", "autocapitalize": "off", "spellcheck": "false"})
            nodes[0].replace_with(a, field, B.new_tag("span", attrs={"class": "say", "role": "status"}), b)
            n += 1
    return BeautifulSoup(f'<div class="try" data-x="{x}"><button type="button" class="btn">{t["check"]}</button><output></output></div>', "html.parser") if n else None


def shape(body, key, t, lt):
    """HTML of the page and of the answers -> (page, answers, count of exercises, count with an answer)."""
    B, K = BeautifulSoup(body, "html.parser"), BeautifulSoup(key, "html.parser")
    mark(B, lt), mark(K, lt)
    ans, notes = answers(K)

    def check(k):
        extra = "".join(h for nums, h in notes if k in nums)
        return BeautifulSoup(f'<details class="check"><summary>{t["show"]}</summary><div>{ans[k]}{extra}</div></details>', "html.parser")

    def title(p, tag="h3"):
        h = B.new_tag(tag)
        h.extend([c.extract() for c in list(p.contents)])
        for s in h.find_all("strong"):
            s.unwrap()
        p.replace_with(h)
        return h

    for sec in B.select(".groups section"):
        p = sec.find("p", recursive=False)
        if p:
            title(p)
    cur, total, done = None, 0, 0

    def close():
        nonlocal cur, done
        if cur is not None and cur["data-n"] in ans:
            c = check(cur["data-n"])
            box = gaps(B, cur.find_all("ol"), c, cur["data-n"], t)
            if box:
                cur.append(box)
            cur.append(c)
            done += 1
        cur = None

    for el in [c for c in B.contents if getattr(c, "name", None)]:
        first = next((c for c in el.contents if str(c).strip()), None) if el.name == "p" else None
        lead = first.get_text() if getattr(first, "name", None) == "strong" else ""
        m = re.match(r"(?:(?:Упражнение|Exercise) (\d+)$|(\d+)\. (.+))", lead)
        if el.name in ("h2", "h3"):
            close()
        elif m:
            close()
            total += 1
            n = m[1] or m[2]
            cur = B.new_tag("section", attrs={"class": "ex", "data-n": n})
            el.insert_before(cur)
            head = B.new_tag("h3")
            head.string = f'{t["exercise"]} {n}'
            first.extract()
            if m[3]:
                el.insert(0, m[3] + " ")
            html = re.sub(r"\s*<em>(\([^<]*\))</em>", r" \1", el.decode_contents()).strip()
            r = re.search(r"\(((?:ступень|rung)[^)]*)\)\.?\s*", html)
            if r:
                tag = B.new_tag("span", attrs={"class": "rung"})
                tag.string = r[1]
                head.append(" "), head.append(tag)
                html = html[:r.start()] + html[r.end():]
            el.clear()
            el.append(BeautifulSoup(html.strip(), "html.parser"))
            cur.append(head), cur.append(el.extract())
        elif lead and re.fullmatch(r"\s*(\(\d+\))?\s*", "".join(str(c) for c in el.contents[el.contents.index(first) + 1:])):
            close()
            title(el)
        elif lead.startswith(("Step result", "Итог шага")):
            close()
            el["class"] = ["result"]
        elif cur is not None:
            cur.append(el.extract())
    close()
    for h in B.find_all("h3", recursive=False):                 # dialogues as conversations
        ul = h.find_next_sibling()
        if re.match("Диалог|Dialogue", h.get_text()) and ul is not None and ul.name == "ul":
            sec = B.new_tag("section", attrs={"class": "dlg"})
            h.insert_before(sec)
            sec.append(h.extract()), sec.append(ul.extract())
    for cls in ("ex", "dlg"):                                    # neighbours side by side on a wide screen
        for sec in B.find_all("section", class_=cls, recursive=False):
            if sec.parent is not B:
                continue
            box = B.new_tag("div", attrs={"class": "cards"})
            sec.insert_before(box)
            nxt = sec
            while nxt is not None and nxt.name == "section" and nxt.get("class") == [cls]:
                follow = nxt.find_next_sibling()
                box.append(nxt.extract())
                nxt = follow
    heads = B.find_all("h2", recursive=False)
    for h in heads:                                              # unit test and checkpoint parts: one answer block per section
        s = h.get_text()
        k = next((k for k in ans if re.fullmatch("Тест|Test", k)), None) if re.match(r"(Шаг|Step) \d+.*(тест|test)", s, re.I) else (re.match(r"(?:Часть|Part) (\w)\.", s) or [0, None])[1]
        if k and k not in ans:                                   # letters of the parts are Latin in the answers
            k = {"А": "A", "В": "B", "С": "C", "Е": "E"}.get(k)
        if k in ans:
            nxt = h.find_next_sibling("h2")
            c, lists = check(k), []
            for x in h.find_next_siblings():
                if x.name == "h2":
                    break
                lists += [x] if x.name == "ol" else []
            box = gaps(B, lists, c, k, t)
            for ol in lists:
                ol["class"] = ["part"]
            for x in [box, c]:
                if x:
                    nxt.insert_before(x) if nxt else B.append(x)
            done += 1
    for i, h in enumerate(heads):
        h["id"] = f"s{i}"
    return str(B), str(K), total, done


def index(body, name):
    """Rows for the search: [text, folded text, translation, section]"""
    B, rows = BeautifulSoup(body, "html.parser"), []
    k = -1
    for el in B.contents:
        tag = getattr(el, "name", None)
        if tag == "h2":
            k += 1
            words = bool(re.match(r"\d+ ", el.get_text()))
        if k < 0 or not tag:
            continue
        for tr in el.select("tr") if words else []:
            c = [td.get_text(" ", strip=True) for td in tr.find_all("td")]
            if len(c) >= 2 and c[0]:
                rows.append([c[0], c[1], name, k])
        for h in ([el] if tag == "h3" else []):
            rows.append([h.get_text(), "", name, k])
    return rows
