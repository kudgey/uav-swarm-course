"""Спільний стиль рисунків до лабораторних. Файл однаковий у курсах AI, ML і UAV.

Рисунок — це функція f(m), яка повертає matplotlib-фігуру: m=False — широка версія
(сайт і методичка PDF), m=True — вузька для телефона. Потрібні matplotlib, numpy, Pillow
і шрифт IBM Plex Sans (пакет fonts-ibm-plex).
"""
import argparse
import io
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: F401
from matplotlib.transforms import Bbox
from PIL import Image, ImageChops, ImageOps

INK, SOFT, GRID = '#1b1b2b', '#55566b', '#e3e4ec'
VIOLET, AMBER, TEAL, RED, GREEN, GRAY = '#6246d8', '#b8790a', '#0e8aa8', '#c0344d', '#0e8a3f', '#7a7b8f'
TINT = {VIOLET: '#eae6fb', AMBER: '#f8edd9', TEAL: '#dcf0f4', RED: '#fae3e7', GREEN: '#ddf1e4', GRAY: '#f2f2f6'}
W, WM = 6.8, 3.6          # ширина в дюймах: стовпець сторінки й телефон, тому кегль однаковий

plt.rcParams.update({
    'font.family': ['IBM Plex Sans', 'DejaVu Sans'], 'font.size': 9.5, 'text.color': INK,
    'mathtext.fontset': 'dejavusans',
    'axes.edgecolor': '#9a9bab', 'axes.labelcolor': SOFT, 'axes.linewidth': .8, 'axes.titlesize': 10,
    'axes.titleweight': 'bold', 'axes.titlelocation': 'left', 'axes.titlepad': 8,
    'axes.spines.top': False, 'axes.spines.right': False, 'axes.axisbelow': True,
    'xtick.color': SOFT, 'ytick.color': SOFT, 'xtick.labelsize': 8.5, 'ytick.labelsize': 8.5,
    'grid.color': GRID, 'grid.linewidth': .8, 'lines.linewidth': 2, 'legend.frameon': False, 'legend.fontsize': 8.5,
    'pdf.fonttype': 42, 'figure.dpi': 100,
})


def comma(ax, x=True, y=True, nx=None, ny=None):
    """Десяткова кома на осях."""
    def fmt(n):
        return lambda v, _: (f'{v:.{n}f}' if n is not None else f'{v:g}').replace('.', ',').replace('-', '−')
    if x:
        ax.xaxis.set_major_formatter(fmt(nx))
    if y:
        ax.yaxis.set_major_formatter(fmt(ny))


def canvas(w, h):
    """Полотно для схем: координати в дюймах, (0, 0) — лівий нижній кут."""
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set(xlim=(0, w), ylim=(0, h))
    ax.axis('off')
    return fig, ax


def box(ax, x, y, w, h, title='', sub='', c=GRAY, dash=False, fs=9.5, ls=1.32, fill=None):
    """Прямокутник із жирним заголовком і сірим поясненням, центр тексту — центр блока."""
    ax.add_patch(FancyBboxPatch((x + .07, y + .07), w - .14, h - .14, boxstyle='round,pad=.07,rounding_size=.09',
                                fc=fill or TINT[c], ec=c, lw=1.3, ls='--' if dash else '-', zorder=2))
    t, s = title.split('\n') if title else [], sub.split('\n') if sub else []
    step = fs * ls / 72
    top = y + h / 2 + (len(t) + len(s) - 1) * step / 2
    for i, line in enumerate(t + s):
        ax.text(x + w / 2, top - i * step, line, ha='center', va='center_baseline', zorder=3,
                fontsize=fs if i < len(t) else fs - .7, weight='bold' if i < len(t) else 'normal', color=INK if i < len(t) else SOFT)


def arrow(ax, a, b, c=SOFT, rad=0, dash=False, both=False, lw=1.4):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle='<|-|>' if both else '-|>', mutation_scale=11, lw=lw, color=c, shrinkA=1, shrinkB=1,
                                 connectionstyle=f'arc3,rad={rad}', ls='--' if dash else '-', zorder=4))


def path(ax, pts, c=SOFT, dash=False):
    """Ламана стрілка по точках."""
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot(*zip(a, b), color=c, lw=1.4, ls='--' if dash else '-', zorder=1.5, solid_capstyle='round')
    arrow(ax, pts[-2], pts[-1], c, dash=dash)


def note(ax, x, y, s, c=SOFT, fs=8.8, ha='center', va='center', **k):
    ax.text(x, y, s, color=c, fontsize=fs, ha=ha, va=va, zorder=5, **k)


def panels(n, m, h=2.6, hm=2.3, **k):
    """n графіків: у ряд на широкому, стовпчиком на телефоні."""
    fig, ax = plt.subplots(n if m else 1, 1 if m else n, figsize=(WM, hm * n) if m else (W, h), layout='constrained', squeeze=False, **k)
    return fig, list(ax.flat)


def ink(fig):
    """Прямокутник із вмістом, у дюймах: порожні поля полотна зрізаються."""
    buf = io.BytesIO()
    fig.savefig(buf, dpi=100, bbox_inches=fig.bbox_inches.padded(.3))
    im = Image.open(buf).convert('RGB')
    x0, y0, x1, y1 = ImageChops.difference(im, Image.new('RGB', im.size, 'white')).getbbox()
    return Bbox([[x0 / 100 - .33, (im.height - y1) / 100 - .33], [x1 / 100 - .27, (im.height - y0) / 100 - .27]])


def main(figs, root):
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf', type=Path, help='тека figs/ поруч із .tex: туди лягають версії для методички')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    out = root / 'public/figs/labs'
    out.mkdir(parents=True, exist_ok=True)
    for f in figs:
        if a.only and a.only not in f.__name__:
            continue
        for m in (False, True):
            fig = f(m)
            fig.canvas.draw()                    # розкладку зафіксовано: обрізання її не зсуне
            fig.set_layout_engine('none')
            clip = ink(fig)
            if a.pdf and not m:
                a.pdf.mkdir(parents=True, exist_ok=True)
                fig.savefig(a.pdf / f'{f.__name__}.pdf', bbox_inches=clip, metadata={'CreationDate': None})
            buf = io.BytesIO()
            fig.savefig(buf, dpi=235 if not m else 250, bbox_inches=clip)
            plt.close(fig)
            im = ImageOps.expand(Image.open(buf).convert('RGB'), 14, 'white')
            im.save(out / f'{f.__name__}{"-m" if m else ""}.webp', quality=88, method=6)
        print(f.__name__)
