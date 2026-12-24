"""Кольори модулів → .vitepress/theme/look.css (новий вигляд, 24.12.2026).

Кожен модуль має пару кольорів (--tc, --tc2) за блоком курсу: A — сині, B — індиго, C — фіолетові, D — зелені.
Колір тексту --tct підбирається з першого кольору так, щоб контраст був ≥ 4,6:1 на тлі сторінки, на картці
й на підсвіченому пункті меню — у світлій і темній темах. Значки модулів — у .vitepress/look.ts.

  python3 tools/gen_look.py
"""
from pathlib import Path

C = {"home": ("#0a7cf0", "#6a4ce2"), "labs": ("#e8743a", "#d9487a"),
     # A · Рій як система
     "01": ("#0a7cf0", "#3f5be8"), "02": ("#1593e6", "#0a6fd6"), "03": ("#0a8fc4", "#0a6fd6"),
     # B · Навчання з підкріпленням
     "04": ("#4557e6", "#6a45dc"), "05": ("#5b4fe0", "#7a45dc"), "06": ("#6a4ce2", "#8a46e0"),
     "07": ("#7a4fe8", "#5b3fd6"),
     # C · Рій, що навчається
     "08": ("#8a46e0", "#a63fd0"), "09": ("#a642d2", "#7d3fd8"), "10": ("#b03fc4", "#7f45e0"),
     "11": ("#c03fb4", "#8a3cd2"),
     # D · Надійність і реалізація
     "12": ("#12a150", "#0c8f7c"), "13": ("#0c9a8c", "#0a7fb0")}
WARM = {"labs": "#bd4a12"}  # теплі: просте затемнення дає коричневий


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hx(c):
    return "#" + "".join(f"{round(v):02x}" for v in c)


def mix(a, b, t):
    return tuple(x * (1 - t) + y * t for x, y in zip(a, b))


def lum(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def cr(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


def text(to, grounds, start):
    c = rgb(start)
    for t in range(100):
        cand = hx(mix(c, to, t / 100))
        if all(cr(rgb(cand), g) >= 4.6 for g in grounds):
            return cand
    raise ValueError(start)


out = ["/* Згенеровано tools/gen_look.py — не правити руками. */"]
for k, (a, b) in C.items():
    light = text((0, 0, 0), [rgb("#f5f5f7"), mix(rgb("#ffffff"), rgb(a), .15)], WARM.get(k, a))
    dark = text((255, 255, 255), [rgb("#222227"), mix(rgb("#18181c"), rgb(a), .2)], a)
    sel = f":root, .t-{k}" if k == "home" else f".t-{k}"
    dsel = f".dark, .dark .t-{k}" if k == "home" else f".dark .t-{k}"
    out.append(f"{sel} {{ --tc: {a}; --tc2: {b}; --tct: {light}; }} {dsel} {{ --tct: {dark}; }}")
path = Path(__file__).resolve().parent.parent / ".vitepress/theme/look.css"
path.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[1:]))
