#!/usr/bin/env python3
"""Повноекранна презентація лекції: gamma_course/slides/NN.md → uav-site/slides/NN.md + перевірка джерела.

    python3 tools/build_slides.py            # усі, для яких є джерело
    python3 tools/build_slides.py 09         # один модуль

Джерело — екрани, що починаються рядком «@@ вид назва | Заголовок | параметри»:

    @@ title | Підзаголовок                  титул: назва модуля — із decks_new/modNN.md
    @@ part | Крок 2 · Бачимо сусідів        не екран: малий рядок над заголовками наступних екранів
    @@ chain | підпис                        не екран: ланцюжок результатів лекції, рядки «> крок | число»
    @@ idea | Заголовок | chain=2            «!bad …» — проблема, «!good …» — ідея; chain=k — скільки результатів уже є
    @@ pic mod09-task | Заголовок            рисунок чи анімація (figs/deck, own, ext) і пояснення; side / under — примусово
    @@ text | Заголовок | cols=5:7           markdown; ||| ділить на колонки
    @@ table | Заголовок | small             markdown-таблиця і речення під нею
    @@ terms | Заголовок                     рядки «Термін | англ. | означення» (2–5)
    @@ formula | Заголовок | wide            $$…$$, далі «= $x$ | що це» — розшифровка, решта — пояснення
    @@ flow | Заголовок                      «> блок | пояснення | роль» (3–6), стрілки — між блоками
    @@ plan | Заголовок                      «1. **Тема** — що в ній» у два стовпці
    @@ code початок назви | Заголовок | lines=1-4,9   код лекції дослівно і його збережений вивід
    @@ widget SwarmLab | Заголовок | zoom=1.3

Рядки всередині екрана:
    !tile enc | Заголовок | текст | big=6 400        плитки в один ряд
    !chain 3                                         ланцюжок результатів
    !bar Д3 | 3,90 | out                             горизонтальні стовпчики; масштаб спільний на весь екран
    !note дрібний рядок (джерело, застереження)

Правила (користувач, 24.12.2026, через сесію imd-course-html): без тестів, без покрокової появи, без повторів;
між картинками — означення, формули з розшифровкою, таблиці. Помилка зупиняє збірку: число, якого немає в
лекції; невідомий рисунок, віджет чи блок коду; запозичений рисунок без «Джерело» з посиланням; голос лектора.
Решта — зауваження: забагато слів, п'ять візуальних екранів поспіль, те саме число на трьох екранах.
"""
import html
import json
import pathlib
import re
import sys

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from build_site import block_hash, code_blocks  # noqa: E402

SITE = pathlib.Path(__file__).resolve().parents[1]
COURSE = SITE.parent / "gamma_course"
FIGS = SITE / "public/figs"
STAGE_W, BODY_H, SIDE_W, PAD = 1168, 576, 370, 28      # px сцени 1280 × 720; PAD — поля білої картки рисунка
ROLES = {"enc", "train", "out", "unc", "cyan", "pink", "frozen"}
BAN = r"слайд|картк|на цьому екрані|зараз ми|давайте|подивімося|як бачите|розглянемо|важливо зазначити"
ICONS = {"bad": '<path d="M12 4L2.8 19.5h18.4z"/><path d="M12 10v4.4"/><circle class="f" cx="12" cy="17" r="1.1"/>',
         "good": '<path d="M9 17.2c0-2-3-3.4-3-7.2a6 6 0 0112 0c0 3.8-3 5.2-3 7.2z"/><path d="M9.8 20.6h4.4"/>'}
NUM = re.compile(r"(?<![\w.,])\d[\d  ]*(?:,\d+)?")


def norm(t):
    return re.sub(r"[  ]|\\,", "", t.replace("{,}", ","))


def numbers(t):
    """Числа, які має підтвердити лекція: десяткові або від 13; дрібні цілі — номери й кількості."""
    t = re.sub(r"https?://\S+|`[^`]*`|\b(?:zoom|cols|lines|chain|big)=", " ", t).replace("{,}", ",").replace("\\,", "")
    found = (norm(m.group(0)).strip() for m in NUM.finditer(t))
    return {s for s in found if "," in s or int(s) >= 13}


def corpus(num):
    t = (COURSE / f"decks_new/mod{num}.md").read_text(encoding="utf-8")
    out = SITE / f".vitepress/outputs/{num}.json"
    if out.exists():
        t += "\n".join(v.get("out", "") for v in json.loads(out.read_text(encoding="utf-8")).values())
    names = set(re.findall(r"RAWBASE/([\w.-]+)", t))
    t += "\n".join(v for k, v in ALTS.items() if k in names)
    t = t.replace("{,}", ",").replace("\\,", "")
    t += "\n" + re.sub(r"(?<=\d)\.(?=\d)", ",", t)
    return {norm(m.group(0)) for r in (r"\d[\d  ]*(?:,\d+)?", r"\d+(?:,\d+)?") for m in re.finditer(r, t)}


def words(t):
    t = re.sub(r"\$\$.*?\$\$|\$[^$]*\$|<[^>]+>|\]\([^)]*\)|big=[^|\n]*|(?m:^![a-z]+(?: (?:" + "|".join(ROLES) + r")\b)?)", " ", t, flags=re.S)
    return len(re.findall(r"[^\W\d_][\w'’-]*", t))


def cell(cls, t, tag="div"):
    return [f'<{tag} class="{cls}">', "", t, "", f"</{tag}>"]


class Deck:
    def __init__(self, num):
        self.num, self.err, self.warn, self.chain, self.cap, self.compact = num, [], [], [], "", False
        self.lecture = (COURSE / f"decks_new/mod{num}.md").read_text(encoding="utf-8")

    # --- складники екрана
    def chain_row(self, k, where):
        if not self.chain or not 0 <= k <= len(self.chain):
            self.err.append(f"{where}: немає ланцюжка «@@ chain» або chain={k} поза ним")
            return []
        out = ['<div class="dk-chain">']
        for i, (label, val) in enumerate(self.chain, 1):
            cls = " ".join(c for c, on in (("done", i <= k), ("now", i == k), ("goal", i == len(self.chain) and i <= k)) if on)
            out.append(f'<div class="{cls}"><b>{val if i <= k else "?"}</b>{label}</div>')
        return ["", *out, "</div>", "", f'<p class="dk-chain-cap">{self.cap}</p>', ""]

    def body(self, lines, where):
        out, i = [], 0
        while i < len(lines):
            s = lines[i]
            if s.startswith("!tile "):
                row = [x for x in lines if x.startswith("!tile ")]
                bigs = [re.search(r"big=([^|]*)", x).group(1).strip() for x in row if "big=" in x]
                nums = len(bigs) == len(row)          # самі числа: крупно, без плиток
                size = min([64 if self.compact else 128, *(((STAGE_W - 44 * (len(row) - 1)) / len(row)) / (0.62 * len(b)) for b in bigs)]) if nums else 0
                out += ["", f'<div class="dk-tiles nums" style="--bs:{size:.0f}px">' if nums else '<div class="dk-tiles">', ""]
                while i < len(lines) and lines[i].startswith("!tile "):
                    a = [x.strip() for x in lines[i][6:].split("|")]
                    big = next((x[4:] for x in a if x.startswith("big=")), None)
                    a = [x for x in a if not x.startswith("big=")] + ["", ""]
                    if a[0] not in ROLES:
                        self.err.append(f"{where}: невідома роль «{a[0]}»")
                    out += [f'<div class="dk-tile role-{a[0]}">', ""]
                    out += cell("big", big) if big else []
                    out += cell("head", a[1]) if a[1] else []
                    out += ["", a[2], "", "</div>", ""]
                    i += 1
                out += ["</div>", ""]
                continue
            if s.startswith("!bar "):
                val = lambda x: float(x.split("|")[1].replace(",", ".").replace("+", ""))  # noqa: E731
                top = max(val(x) for x in lines if x.startswith("!bar "))
                out += ["", '<div class="dk-bars">']
                while i < len(lines) and lines[i].startswith("!bar "):
                    a = [x.strip() for x in lines[i][5:].split("|")]
                    out.append(f'<div class="role-{a[2]}"><span>{a[0]}</span><i style="width:{max(0.4, 100 * val(lines[i]) / top):.1f}%"></i><b>{a[1]}</b></div>')
                    i += 1
                out += ["</div>", ""]
                continue
            if s.startswith("!chain "):
                out += self.chain_row(int(s[7:]), where)
            elif s.startswith("!note "):
                out += ["", *cell("dk-note", s[6:]), ""]
            else:
                out.append(s)
            i += 1
        return out

    # --- види екранів: кожен повертає (рядки, атрибути Slide)
    def title(self, arg, title, lines, opt, where):
        name = re.search(r"^# Модуль \d+ · (.+)$", self.lecture, re.M).group(1)
        from_part = f"<p class=\"dk-mod\">Модуль {self.num}</p>"
        return [from_part, "", f"<h1>{html.escape(name)}</h1>", "", title, "", *self.body(lines, where)], ""

    def idea(self, arg, title, lines, opt, where):
        pair = {"bad": [], "good": []}
        cur, rest = None, []
        for s in lines:
            m = re.match(r"!(bad|good) (.*)", s)
            if m:
                cur = m.group(1)
                pair[cur].append(m.group(2))
            elif s.startswith("!") or cur is None:
                rest.append(s)
            else:
                pair[cur].append(s)
        if not pair["bad"] or not pair["good"]:
            self.err.append(f"{where}: потрібні «!bad …» і «!good …»")
        out = self.chain_row(int(opt["chain"]), where) if "chain" in opt else []
        out += ['<div class="dk-pair">']
        for key, role, lbl in (("bad", "pink", "Проблема"), ("good", "unc", "Ідея")):
            out += [f'<div class="role-{role}">', f'<div class="lbl"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24">{ICONS[key]}</svg></span>{lbl}</div>', "", *pair[key], "", "</div>"]
        return [*out, "</div>", "", *self.body(rest, where)], ""

    def pic(self, arg, title, lines, opt, where):
        f = next((q for d in ("deck", "own", "ext") for q in sorted((FIGS / d).glob(arg + ".*"))), None)
        if f is None:
            self.err.append(f"{where}: немає рисунка {arg}")
            return [], ""
        name = next((k for k in re.findall(r"RAWBASE/([\w.-]+)", self.lecture) if k.rsplit(".", 1)[0] == arg), None)
        if name is None:
            self.err.append(f"{where}: рисунка {arg} немає в лекції")
        text = "\n".join(lines)
        if list((FIGS / "ext").glob(arg + ".*")) and not re.search(r"Джерело.*\]\(http", text):
            self.err.append(f"{where}: запозичений рисунок без «Джерело» з посиланням")
        w, h = Image.open(f).size
        note = 24 + 34 * -(-len(re.sub(r"\]\([^)]*\)|\*\*", "", text)) // 92) if text.strip() else 0
        under = min(STAGE_W, (BODY_H - note - PAD) * w / h + PAD)
        beside = min(STAGE_W - SIDE_W - 34, (BODY_H - PAD) * w / h + PAD)
        side = "side" in opt or ("under" not in opt and beside > 0.9 * under)      # збоку, якщо рисунок від цього не менший
        k = beside if side else under
        if k / w * 2180 < 640 and f.parent.name == "deck":
            self.warn.append(f"{where}: рисунок лише {k:.0f} px завширшки")
        alt = html.escape(ALTS.get(name, title), quote=True)
        img = f'<img class="dk-fig" src="/figs/{f.parent.name}/{f.name}" alt="{alt}">'
        return [img, "", '<div class="dk-say">', "", *self.body(lines, where), "", "</div>"], f' :w="{int(k)}"' + (" side" if side else "")

    def text(self, arg, title, lines, opt, where):
        b = self.body(lines, where)
        if "|||" in b:
            cols = "\n".join(b).split("\n|||\n")
            r = opt.get("cols", ":".join("1" * len(cols))).split(":")
            foot = cols.pop() if len(cols) == 3 and "cols" not in opt else ""       # третя частина — під двома колонками
            r = r[:len(cols)]
            b = [f'<div class="dk-cols" style="grid-template-columns:{" ".join(f"minmax(0,{x}fr)" for x in r)}">']
            for c in cols:
                b += ["<div>", "", c, "", "</div>"]
            b.append("</div>")
            b += ["", foot]
        return (['<div class="dk-small">', "", *b, "", "</div>"] if "small" in opt else b), ""

    table = text

    def terms(self, arg, title, lines, opt, where):
        rows = [[a.strip() for a in s.split("|")] for s in lines if "|" in s and not s.startswith("!")]
        if not 2 <= len(rows) <= 5 or any(len(a) != 3 for a in rows):
            self.err.append(f"{where}: 2–5 рядків «Термін | англ. | означення» (є {len(rows)})")
            return [], ""
        out = ['<div class="dk-terms">']
        for t, en, d in rows:
            out += ["<div>", *cell("t", f"**{t}**" + (f"<small>{html.escape(en)}</small>" if en else "")), *cell("d", d), "</div>"]
        return [*out, "</div>", "", *self.body([s for s in lines if s.startswith("!")], where)], " many" if len(rows) > 4 else ""

    def formula(self, arg, title, lines, opt, where):
        raw = "\n".join(lines)
        fs = re.findall(r"\$\$.*?\$\$", raw, re.S)
        keys = [[a.strip() for a in s[2:].split(" | ", 1)] for s in lines if s.startswith("= ")]
        if not fs or not keys:
            self.err.append(f"{where}: потрібні $$формула$$ і розшифровка «= $x$ | що це»")
        rest = re.sub(r"\$\$.*?\$\$|(?m:^= [^\n]*$)", "", raw, flags=re.S).split("\n")
        out = [f'<div class="dk-formula{" wide" if "wide" in opt else ""}">', '<div class="f">', "", *[x for q in fs for x in (q, "")], "</div>", '<div class="w">', ""]
        for a in keys:
            out += ["<div>", *cell("s", a[0], "span"), *cell("m", a[-1], "span"), "</div>"]
        return [*out, "</div>", "</div>", "", *self.body(rest, where)], ""

    def flow(self, arg, title, lines, opt, where):
        boxes = [[a.strip() for a in s[2:].split("|")] + ["enc"] for s in lines if s.startswith("> ")]
        if not 3 <= len(boxes) <= 6 or any(len(b) < 3 or b[2] not in ROLES for b in boxes):
            self.err.append(f"{where}: 3–6 рядків «> блок | пояснення | роль»")
            return [], ""
        out = ['<div class="dk-flow">']
        for h, d, role, *_ in boxes:
            out += [f'<div class="role-{role}">', *cell("h", h), *cell("d", d), "</div>"]
        return [*out, "</div>", "", *self.body([s for s in lines if not s.startswith("> ")], where)], ""

    def plan(self, arg, title, lines, opt, where):
        items = [s for s in lines if re.match(r"\d+\. ", s)]
        rest = [s for s in lines if s not in items]
        if not 4 <= len(items) <= 8:
            self.err.append(f"{where}: пунктів {len(items)}, має бути 4–8")
        return [f'<div class="dk-plan" style="--r:{-(-len(items) // 2)}">', "", *items, "", "</div>", "", *self.body(rest, where)], ""

    def code(self, arg, title, lines, opt, where):
        hits = [b for b in code_blocks(self.lecture) if (b[4] or "").startswith(arg)]
        if len(hits) != 1:
            self.err.append(f"{where}: блоків коду «{arg}…» у лекції {len(hits)}, має бути один")
            return [], ""
        src = hits[0][1].split("\n")
        rec = json.loads((SITE / f".vitepress/outputs/{self.num}.json").read_text(encoding="utf-8")).get(block_hash(hits[0][1]))
        if not rec:
            self.err.append(f"{where}: немає збереженого виводу, запустіть run_examples.py {self.num}")
            return [], ""
        keep = src
        if "lines" in opt:
            keep, last = [], 0
            for part in opt["lines"].split(","):
                a, _, b = part.partition("-")
                if any(s.strip() for s in src[last:int(a) - 1]):
                    keep.append("# …")
                elif keep:
                    keep.append("")
                last = int(b or a)
                keep += src[int(a) - 1:last]
        while keep and not keep[-1].strip():
            keep.pop()
        if len(keep) > 17:
            self.err.append(f"{where}: {len(keep)} рядків коду (> 17), виберіть lines=")
        o = rec["out"].rstrip()
        out = ["```python:no-line-numbers", *keep, "```", "", f'<pre class="dk-outp" v-pre>{html.escape(o)}</pre>', "", *self.body(lines, where)]
        high = len(keep) * 27.9 + (o.count("\n") + 1) * 29.5 + 88 + 45 * sum(bool(s.strip()) for s in lines)
        return out, " dense" if high > 560 else ""

    def widget(self, arg, title, lines, opt, where):
        if not (SITE / f".vitepress/theme/components/{arg}.vue").exists() or f"<{arg}" not in (SITE / f"lectures/{self.num}.md").read_text(encoding="utf-8"):
            self.err.append(f"{where}: немає віджета {arg} на сторінці лекції")
        return [*self.body(lines, where), "", f'<div class="dk-zoom nd" style="--z:{opt.get("zoom", "1.2")}"><{arg} /></div>'], " lazy"

    # --- збірка
    def build(self):
        src = (COURSE / f"slides/{self.num}.md").read_text(encoding="utf-8")
        known, part, meta, page, screens = corpus(self.num), "", [], [], []
        for c in re.split(r"(?m)^@@ ", src)[1:]:
            head, _, rest = c.partition("\n")
            f = [x.strip() for x in head.split("|")]
            kind, _, arg = f[0].partition(" ")
            title = f[1] if len(f) > 1 else ""
            opt = dict(x.partition("=")[::2] for x in " ".join(f[2:]).split())
            lines = [s for s in rest.strip("\n").split("\n")] if rest.strip() else []
            raw = "\n".join(lines)
            where = f"екран {len(meta) + 1} «{title}»" if kind not in ("part", "chain") else f"@@ {kind}"
            for x in sorted(numbers(title + "\n" + raw) - known):
                self.err.append(f"{where}: числа {x} немає в лекції")
            m = re.search(BAN, title + " " + raw, re.I)
            if m:
                self.err.append(f"{where}: «{m.group(0)}» — голос лектора або службове слово")
            if kind == "part":
                part = title
                continue
            if kind == "chain":
                self.cap = title
                self.chain = [tuple(a.strip() for a in s[2:].split("|")) for s in lines if s.startswith("> ")]
                continue
            if kind not in ("title", "idea", "pic", "text", "table", "terms", "formula", "flow", "plan", "code", "widget"):
                self.err.append(f"{where}: невідомий вид «{kind}»")
                continue
            self.compact = kind != "text"                             # поруч із формулою чи таблицею числа менші
            inner, attrs = getattr(self, kind)(arg, title, lines, opt, where)
            limit = {"text": 60, "pic": 60, "idea": 75, "table": 110, "code": 45}.get(kind, 100)
            if kind == "table" and sum(s.startswith("|") for s in lines) <= 7:
                attrs += " roomy"
            if words(raw) > limit:
                self.warn.append(f"{where}: {words(raw)} слів (> {limit})")
            n = len(meta) + 1
            t = title if kind != "title" else re.search(r"^# (Модуль \d+ · .+)$", self.lecture, re.M).group(1)
            meta.append(dict(t=t, part="" if kind == "title" else part, kind=kind))
            screens.append(title + "\n" + raw)
            if kind != "code":                                        # тире не починає рядок
                inner = [re.sub(r"(?<=\d) (?=(?:м|с|г|кг|Н|Гц|кГц|МГц|см|мм|км|мс|хв|год|тис|млн|%)(?![\w']))", "\u00a0", s.replace(" — ", "\u00a0— ")) for s in inner]
            page += ["", f'<Slide :n="{n}" :total="TOTAL" kind="{kind}" t="{html.escape(t)}" part="{html.escape(meta[-1]["part"])}"{attrs}>', "", *inner, "", "</Slide>"]
        run = 0
        for i, m in enumerate(meta, 1):
            run = run + 1 if m["kind"] in ("pic", "widget", "title") else 0
            if run == 5:
                self.warn.append(f"екрани {i - 4}–{i}: п'ять картинок поспіль, без означення, формули чи таблиці")
        where = {}
        for k, t in enumerate(screens, 1):
            for x in {x for x in numbers(t) if "," in x}:
                where.setdefault(x, []).append(k)
        self.warn += [f"повтор: число {x} на екранах {', '.join(map(str, ks))}" for x, ks in sorted(where.items()) if len(ks) >= 4]
        fm = ["---", "layout: deck", f"title: {json.dumps('Презентація · ' + meta[0]['t'], ensure_ascii=False)}", f'lecture: "{self.num}"', "search: false", "sidebar: false",
              "slides: " + json.dumps(meta, ensure_ascii=False), "---", ""]
        out = SITE / f"slides/{self.num}.md"
        out.parent.mkdir(exist_ok=True)
        if not self.err:
            out.write_text("\n".join(fm + page).replace("TOTAL", str(len(meta))) + "\n", encoding="utf-8")
        vis = sum(m["kind"] in ("pic", "widget") or "!bar " in t for m, t in zip(meta, screens, strict=True))
        print(f"  {self.num} {'✗ не записано' if self.err else '✓'} екранів {len(meta)}, з них із рисунком чи віджетом {vis}")
        for e in self.err:
            print("       ✗", e)
        for e in self.warn:
            print("       ·", e)
        return not self.err


ALTS = json.loads((SITE / ".vitepress/alts.json").read_text(encoding="utf-8"))

if __name__ == "__main__":
    todo = sys.argv[1:] or sorted(p.stem for p in (COURSE / "slides").glob("[0-9][0-9].md"))
    sys.exit(0 if all([Deck(n).build() for n in todo]) else 1)
