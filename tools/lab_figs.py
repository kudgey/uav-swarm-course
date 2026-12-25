#!/usr/bin/env python3
"""Рисунки до теорії лабораторних: python3 tools/lab_figs.py [--pdf ТЕКА/figs] [--only l2]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from labfig import *  # noqa: E402,F403

M, G, TMAX = .027, 9.81, .596          # CF2X, як у методичці


def pid(kp, ki, kd, z0=.5, zt=1.5, extra=0., T=10., rate=20):
    """Канал висоти: фізика 1000 Гц, регулятор 50 Гц."""
    z, v, integ, u, out = z0, 0., 0., M * G, []
    for k in range(int(T * 1000)):
        if k % rate == 0:
            e = zt - z
            raw = M * G + kp * e + ki * integ - kd * v
            u = min(max(raw, 0), TMAX)
            if raw == u:
                integ += e * rate / 1000
        v += (u / (M + extra) - G) / 1000
        z += v / 1000
        out.append(z)
    return np.arange(len(out)) / 1000, np.array(out)


def drone(ax, x, y, s=1., tilt=0., c=INK):
    """Квадрокоптер збоку: промінь, два гвинти, корпус."""
    t = np.radians(tilt)
    rot = lambda px, py: (x + s * (px * np.cos(t) - py * np.sin(t)), y + s * (px * np.sin(t) + py * np.cos(t)))
    for a, b, lw in (((-.3, 0), (.3, 0), 3.2), ((-.3, 0), (-.3, .11), 1.8), ((.3, 0), (.3, .11), 1.8), ((-.46, .11), (-.14, .11), 1.8), ((.14, .11), (.46, .11), 1.8)):
        ax.plot(*zip(rot(*a), rot(*b)), color=c, lw=lw * s ** .5, solid_capstyle='round', zorder=5)
    ax.plot(*rot(0, 0), 's', color=c, ms=7 * s, zorder=5)


def l1_loop(m):
    if m:
        fig, ax = canvas(WM, 4.7)
        B = [('ПІД висоти', 'помилка e → тяга T', '50 Гц', VIOLET), ('Мотори', 'u = T / Tмакс', '', TEAL), ('Фізика', 'прискорення → висота z', '1000 Гц', AMBER)]
        note(ax, 1.55, 4.55, 'задана висота z*', INK, 9.5); arrow(ax, (1.55, 4.43), (1.55, 4.02))
        for i, (a, b, f, c) in enumerate(B):
            y = 3.3 - i * 1.15
            box(ax, .35, y, 2.4, .7, a, b, c)
            if i < 2:
                arrow(ax, (1.55, y - .01), (1.55, y - .43))
        path(ax, [(2.76, 1.35), (3.2, 1.35), (3.2, 3.65), (2.77, 3.65)], AMBER); note(ax, 3.4, 2.5, 'виміряна z', AMBER, 8.8, rotation=90)
        note(ax, 1.67, 3.06, '50 разів на секунду', ha='left'); note(ax, 1.55, .72, 'фізика: 1000 кроків на секунду,\nтобто 20 кроків на один виклик регулятора', SOFT, 8.6)
        return fig
    fig, ax = canvas(W, 2.55)
    note(ax, .4, 2.13, 'задана\nвисота z*', INK, 9.3); arrow(ax, (.8, 2.13), (1.2, 2.13))
    for x, a, b, c in ((1.22, 'ПІД висоти', 'помилка e → тяга T', VIOLET), (3.2, 'Мотори', 'u = T / Tмакс', TEAL), (5.0, 'Фізика', 'прискорення → z', AMBER)):
        box(ax, x, 1.78, 1.6 if x < 5 else 1.7, .7, a, b, c)
    arrow(ax, (2.83, 2.13), (3.19, 2.13)); arrow(ax, (4.81, 2.13), (4.99, 2.13))
    path(ax, [(5.85, 1.77), (5.85, 1.45), (2.02, 1.45), (2.02, 1.77)], AMBER); note(ax, 3.95, 1.32, 'виміряна висота z', AMBER)
    x0, x1 = 1.25, 6.65
    for y, t, n, c in ((.78, 'регулятор, 50 Гц', 3, VIOLET), (.3, 'фізика, 1000 Гц', 41, AMBER)):
        note(ax, x0 - .1, y, t, INK, 9, ha='right'); ax.plot((x0, x1), (y - .13, y - .13), color='#c3c4d0', lw=1)
        for q in np.linspace(x0, x1, n):
            ax.plot((q, q), (y - .13, y + .13), color=c, lw=2.4 if n < 10 else 1.3)
    note(ax, (x0 + x1) / 2, .02, '40 мс: два виклики регулятора, 20 кроків фізики між ними')
    return fig


def l1_step(m):
    """Відгук на стрибок 0,5 → 1,5 м: Kp = 0,25; Ki = 0; Kd = 0,06."""
    t, z = pid(.25, 0, .06, T=6)
    fig, a = plt.subplots(figsize=(WM, 3.0) if m else (W, 2.95), layout='constrained')
    a.axhspan(1.45, 1.55, color=TINT[GREEN], zorder=0); a.axhline(1.5, color=GREEN, lw=1.3, ls='--'); a.plot(t, z, color=VIOLET, lw=2.3)
    i = int(z.argmax()); out = np.nonzero(abs(z - 1.5) > .05)[0][-1]
    a.annotate('', (t[i], 1.5), (t[i], z[i]), arrowprops=dict(arrowstyle='<|-|>', color=RED, lw=1.5, shrinkA=0, shrinkB=0))
    a.annotate(f'перерегулювання σ = {(z[i] - 1.5) * 100:.0f} %', (t[i], z[i]), (t[i] + (.35 if not m else -.7), z[i] + .1), color=RED, fontsize=9.5)
    a.plot([t[out]] * 2, [.4, 1.5], color=AMBER, lw=1.5, ls=':'); a.annotate('', (0, .72), (t[out], .72), arrowprops=dict(arrowstyle='<|-|>', color=AMBER, lw=1.5, shrinkA=0, shrinkB=0))
    a.text(t[out] + .1, .7, f'час перехідного\nпроцесу {t[out]:.1f} с'.replace('.', ','), fontsize=9.5, va='center')
    a.text(5.95, 1.37, 'коридор ± 5 %', color=SOFT, fontsize=9, ha='right', va='center'); a.text(5.95, 1.61, 'завдання z*', color=SOFT, fontsize=9, ha='right', va='center')
    a.set(xlabel='час, с', ylabel='висота z, м', xlim=(0, 6), ylim=(.4, 1.98)); comma(a); a.grid(axis='y')
    return fig


def l1_load(m):
    """Зайві 5 г: без інтегральної складової лишається зсув m·g / Kp."""
    t, a0 = pid(.25, 0, .09, extra=.005, z0=1.5, T=10); _, a1 = pid(.25, .15, .09, extra=.005, z0=1.5, T=10)
    fig, a = plt.subplots(figsize=(WM, 2.6) if m else (W * .85, 2.4), layout='constrained')
    a.axhline(1.5, color=GREEN, lw=1.3, ls='--'); a.plot(t, a0, color=RED, ls='-'); a.plot(t, a1, color=VIOLET)
    e = .005 * G / .25
    a.annotate('', (8.6, 1.5), (8.6, 1.5 - e), arrowprops=dict(arrowstyle='<|-|>', color=INK, lw=1.3, shrinkA=0, shrinkB=0)); a.text(8.45, 1.5 - e / 2 - .005, f'{e:.2f} м'.replace('.', ','), ha='right', va='center', fontsize=9.5, weight='bold')
    a.text(9.9, 1.5 - e - .025, 'Kі = 0: зсув лишається', ha='right', fontsize=9.3); a.text(9.9, 1.515, 'Kі > 0: зсув зникає', ha='right', fontsize=9.3)
    a.set(xlabel='час, с', ylabel='висота z, м', xlim=(0, 10), ylim=(1.25, 1.56)); comma(a, ny=2); a.grid(axis='y')
    return fig


def l2_loop(m):
    B = [('Спостереження', '9 чисел: похибка\nвисоти, швидкості,\nкути, кут. швидкості', AMBER), ('Політика', 'мережа\n9 → 64 → 64 → 1', VIOLET), ('Дія', 'тяга u від 0 до 1,\nвисіння ≈ 0,44', TEAL), ('Симулятор', '20 мс польоту', GRAY)]
    if m:
        fig, ax = canvas(WM, 4.75)
        for i, (a, b, c) in enumerate(B):
            y = (3.75, 2.75, 1.8, 1.0)[i]; h = (.95, .7, .7, .58)[i]
            box(ax, .5, y, 2.4, h, a, b, c)
            if i:
                arrow(ax, (1.7, (3.75, 2.75, 1.8)[i - 1] - .01), (1.7, y + h + .02))
        path(ax, [(2.91, 1.29), (3.3, 1.29), (3.3, 4.2), (2.92, 4.2)]); note(ax, 3.46, 2.75, 'новий стан, 50 разів на с', rotation=90)
        box(ax, .02, .02, 3.36, .68, 'Винагорода r', 'близько до цілі, повільно, без ривків', GREEN); arrow(ax, (1.7, .99), (1.7, .72), GREEN)
        return fig
    fig, ax = canvas(W, 2.35)
    for i, (a, b, c) in enumerate(B):
        box(ax, .02 + i * 1.74, 1.33, 1.5, 1.0, a, b, c)
        if i < 3:
            arrow(ax, (1.53 + i * 1.74, 1.83), (1.75 + i * 1.74, 1.83))
    path(ax, [(6.3, 1.32), (6.3, 1.02), (.77, 1.02), (.77, 1.32)]); note(ax, 2.6, .88, 'новий стан, 50 разів на секунду')
    box(ax, 3.9, .02, 2.86, .62, 'Винагорода r', 'близько до цілі, повільно, без ривків', GREEN); arrow(ax, (5.7, 1.32), (5.7, .66), GREEN)
    return fig


def l2_phases(m):
    """Діапазони з таблиці методички."""
    R = [(0, 50, -8.25, -7.75, 'падає одразу', RED), (50, 200, -8, -3, 'тримається ≈ 1 с', RED), (200, 500, -1, -.4, '«пружинить» ± 25 см', AMBER), (500, 1000, 2, 4, 'тримає ± 8 см', TEAL), (1000, 2000, 4.25, 4.75, 'тримає ± 2…3 см', GREEN)]
    fig, a = plt.subplots(figsize=(WM, 3.0) if m else (W, 2.75), layout='constrained')
    a.axhline(5, color=SOFT, lw=1.2, ls='--'); a.text(20, 5.25, 'ідеальне висіння: +5', fontsize=9, color=SOFT)
    for x0, x1, y0, y1, t, c in R:
        a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=c, alpha=.75, ec='white', lw=1))
    for x, y, i, ha in ((225, -8.0, 0, 'left'), (225, -5.5, 1, 'left'), (525, -.7, 2, 'left'), (1030, 2.3, 3, 'left'), (1500, 3.6, 4, 'center')):
        a.text(x, y, R[i][4], fontsize=9.3, ha=ha, va='center')
    a.set(xlim=(0, 2000), ylim=(-9, 6.4), xticks=[0, 500, 1000, 1500, 2000], xticklabels=['0', '0,5', '1', '1,5', '2'], xlabel='кроки навчання, млн', ylabel='нормована віддача'); a.grid(axis='y'); comma(a, x=False)
    return fig


def l3_reward(m):
    fig, ax = canvas(WM, 4.1) if m else canvas(W, 2.75)
    dx, dy = (1.0, 2.35) if m else (2.0, 1.2)
    gx, gy = (3.0, 3.75) if m else (5.6, 2.3)
    ax.plot((.05, (WM if m else W) - .05), (.38, .38), color=INK, lw=1.5)
    for x in np.arange(.15, (WM if m else W) - .1, .2):
        ax.plot((x, x - .1), (.38, .28), color=GRAY, lw=.9)
    drone(ax, dx, dy, 1.25, -20)
    ax.plot(gx, gy, '*', color=GREEN, ms=20, zorder=5); note(ax, gx, gy - .27, 'ціль p*', INK, 9.5)
    k = .84
    arrow(ax, (dx + .35, dy + .32), (dx + (gx - dx) * k, dy + (gy - dy) * k + .02), GREEN)
    if m:
        note(ax, 1.55, 3.45, 'відстань: −1,00 · ‖p* − p‖', GREEN, 9.3)
    else:
        note(ax, 3.55, 2.13, 'відстань: −1,00 · ‖p* − p‖', GREEN, 9.3)
    ax.plot((dx - .75, dx + .95), (dy, dy), color=GRAY, lw=1, ls='--')
    a = np.radians(np.linspace(-20, 0, 20)); ax.plot(dx + .82 * np.cos(a), dy + .82 * np.sin(a), color=AMBER, lw=2)
    note(ax, dx + .95, dy - .2, 'нахил: −0,50 · (1 − R₃₃)', AMBER, 9.3, ha='left')
    a = np.radians(np.linspace(150, 235, 30)); ax.plot(dx + .78 * np.cos(a), dy + .78 * np.sin(a), color=VIOLET, lw=1.6)
    arrow(ax, (dx + .78 * np.cos(a[-2]), dy + .78 * np.sin(a[-2])), (dx + .78 * np.cos(a[-1]) + .04, dy + .78 * np.sin(a[-1]) - .03), VIOLET)
    note(ax, dx - (.85 if not m else .95), dy - (.02 if not m else .88), 'обертання:\n−0,05 · ‖ω‖' if not m else 'обертання: −0,05 · ‖ω‖', VIOLET, 9.3, ha='right' if not m else 'left')
    note(ax, 1.7 if m else 5.6, .95 if m else 1.3, 'ривок керування: −0,02 · ‖aₜ − aₜ₋₁‖' if m else 'ривок керування:\n−0,02 · ‖aₜ − aₜ₋₁‖', TEAL, 9.3)
    note(ax, (WM if m else W) / 2, .56, 'аварія: −10' if m else 'аварія: −10, тобто близько 100 кроків польоту', RED, 9.3)
    note(ax, (WM if m else W) / 2, .12, 'кожен крок у повітрі: +0,10', SOFT, 9.3)
    return fig


def l3_failures(m):
    """Форма кривих умовна: рисунок показує, на що дивитися."""
    x = np.linspace(0, 1, 100)
    fig, ax = plt.subplots(3, 1, figsize=(WM, 5.6), layout='constrained') if m else plt.subplots(1, 3, figsize=(W, 2.45), layout='constrained')
    sat = lambda k, h: h * (1 - np.exp(-k * x))
    ax[0].plot(x, sat(5, .9), '--', color=GRAY); ax[0].plot(x, sat(9, .4), color=RED); ax[0].text(.98, .3, 'застрягла на плато', ha='right', fontsize=9.2); ax[0].text(.98, .95, 'очікувана крива', ha='right', fontsize=9.2, color=SOFT); ax[0].set(title='Локальний оптимум', ylabel='сума винагород')
    ax[1].plot(x, .95 * np.exp(-3.2 * x) + .06, color=RED); ax[1].text(.98, .55, 'падає щораз раніше', ha='right', fontsize=9.2); ax[1].set(title='Уникання епізоду', ylabel='довжина епізоду')
    ax[2].plot(x, sat(4, .95), color=RED); ax[2].plot(x, .12 * np.exp(-3 * x) + .03, '--', color=TEAL); ax[2].text(.98, .75, 'сума росте', ha='right', fontsize=9.2); ax[2].text(.98, .13, 'цілей досягнуто', ha='right', fontsize=9.2); ax[2].set(title='Експлуатація щілини')
    for a in ax:
        a.set(xticks=[], yticks=[], ylim=(0, 1.08), xlabel='навчання →')
    return fig


def l4_neigh(m):
    """Дельти сусідів — із прикладу методички (0,80; −0,50; 0,10; −1,60 по осі x)."""
    fig, ax = canvas(WM, 4.8) if m else canvas(W, 2.95)
    ox, oy = (1.95, 3.45) if m else (1.75, 1.6)
    k = .8
    pts = {'Д2': (.8, .15), 'Д4': (-.5, -.8), 'Д3': (.1, 1.4), 'Д6': (-1.6, -.5)}
    ax.add_patch(Circle((ox, oy), 1.68 * k, fc=TINT[TEAL], ec=TEAL, ls='--', lw=1.1, alpha=.6))
    for n, (x, y) in pts.items():
        arrow(ax, (ox, oy), (ox + x * k * .88, oy + y * k * .88), TEAL)
        ax.plot(ox + x * k, oy + y * k, 'o', color=TEAL, ms=14, zorder=5); note(ax, ox + x * k, oy + y * k, n, 'white', 7.6, weight='bold')
    for x, y in ((1.55, 1.1), (1.75, -.95)) if not m else ((1.5, 1.3), (1.6, -1.1)):
        ax.plot(ox + x * k, oy + y * k, 'o', color='#c3c4d0', ms=14, zorder=5)
    ax.plot(ox, oy, 'o', color=VIOLET, ms=17, zorder=4.5); note(ax, ox, oy, 'Д1', 'white', 8.4, weight='bold')
    if m:
        box(ax, .02, 1.2, 1.62, .68, 'Кодувальник f', 'той самий для всіх', AMBER); box(ax, 1.95, 1.2, 1.6, .68, 'Зважена сума', 'e = Σ αⱼ · f(Δp, Δv)', AMBER)
        note(ax, 1.8, 2.04, 'від кожного з 4 сусідів: Δp, Δv — 6 чисел', SOFT, 8.7); arrow(ax, (1.65, 1.54), (1.94, 1.54)); arrow(ax, (2.75, 1.18), (2.75, .84))
        box(ax, .6, .1, 2.95, .72, 'Вхід політики', '18 чисел про себе + e', VIOLET)
        return fig
    note(ax, 1.75, .05, 'сірих апаратів Д1 не враховує: K = 4')
    box(ax, 3.65, 1.72, 1.4, .78, 'Кодувальник f', '6 чисел сусіда,\nодин для всіх', AMBER); box(ax, 5.35, 1.72, 1.43, .78, 'Зважена сума', 'e = Σ αⱼ · f\u2009(Δp, Δv)', AMBER, fs=9)
    arrow(ax, (3.18, 2.1), (3.64, 2.1), TEAL); arrow(ax, (5.06, 2.1), (5.34, 2.1)); arrow(ax, (6.06, 1.7), (6.06, 1.17))
    box(ax, 4.2, .4, 2.58, .76, 'Вхід політики', '18 чисел про себе + e:\nдовжина не залежить від N', VIOLET)
    return fig


def l4_why(m):
    N = np.array([6, 10, 20, 40, 80, 128])
    fig, ax = panels(2, m, 2.6, 2.4)
    a = ax[0]
    a.loglog(N, 18 * N, '-o', color=RED, ms=5); a.loglog(N, 0 * N + 42, '--s', color=GREEN, ms=5)
    a.text(100, 2500, '2304', ha='right', fontsize=9.5, weight='bold'); a.text(6.2, 160, '108', fontsize=9.5, weight='bold', ha='center'); a.text(17, 560, 'усі стани: 18N', ha='right', fontsize=9.2); a.text(128, 50, '4 сусіди: завжди 42', ha='right', fontsize=9.2)
    a.set(title='Розмір входу', xlabel='апаратів у рої, N', xticks=[6, 10, 20, 40, 128], xticklabels=['6', '10', '20', '40', '128'], yticks=[10, 100, 1000], yticklabels=['10', '100', '1000'], ylim=(20, 5000)); a.minorticks_off(); a.grid(axis='y')
    a = ax[1]
    w, dx = np.array([2, .5, -1, 1.5]), dict(Д2=.8, Д4=-.5, Д3=.1, Д6=-1.6)
    v = [w @ [dx[k] for k in o] for o in (('Д2', 'Д4', 'Д3', 'Д6'), ('Д3', 'Д6', 'Д2', 'Д4'))] + [np.mean(list(dx.values()))] * 2
    a.bar([0, 1, 2.6, 3.6], v, .82, color=[RED, RED, GREEN, GREEN])
    for x, q in zip((0, 1, 2.6, 3.6), v):
        a.text(x, q - .06, f'{q:.2f}'.replace('.', ',').replace('-', '−'), ha='center', va='top', fontsize=9.5, weight='bold')
    a.axhline(0, color=SOFT, lw=1); a.set(title='Ті самі сусіди, інший порядок', xticks=[.5, 3.1], xticklabels=['склеєний вектор', 'середнє'], ylim=(-2.55, .12), yticks=[]); a.spines[['left', 'bottom']].set_visible(False); a.tick_params(length=0, labelsize=9.3)
    return fig


def l4_attn(m):
    d, w = [.81, .95, 1.41, 1.68], [.55, .22, .15, .08]
    fig, a = plt.subplots(figsize=(WM, 2.3) if m else (W * .85, 2.1), layout='constrained')
    x = np.arange(4)
    a.bar(x, w, .6, color=VIOLET); a.axhline(.25, color=AMBER, lw=1.8, ls='--')
    for i, v in enumerate(w):
        a.text(i, v + (.05 if i == 1 else .015), f'{v:.2f}'.replace('.', ','), ha='center', fontsize=9.5, weight='bold')
    a.text(3.4, .275 if not m else .37, 'Deep Sets: усім по 1/K = 0,25', ha='right', fontsize=9.3)
    a.set(xticks=x, xticklabels=[f'{v:.2f} м'.replace('.', ',') for v in d], xlabel='відстань до сусіда', ylabel='вага α', ylim=(0, .66)); comma(a, x=False); a.grid(axis='y')
    return fig


def l5_levels(m):
    L = [('Місія', 'площа, час, критерій успіху', 'один раз', GRAY), ('Розподіл секторів', 'кому в який квадрант', '0,2–1 Гц', AMBER), ('Політика рою', 'куди летіти, як розійтися', '50 Гц', VIOLET), ('Позиційний контур', 'утримання траєкторії', '100 Гц', TEAL), ('Кутові швидкості', 'стабілізація апарата', '500 Гц', TEAL), ('Розподіл потужності', 'сигнали на чотири мотори', '1000 Гц', TEAL)]
    fig, ax = canvas(WM, 4.35) if m else canvas(W, 3.3)
    h, gap, top = (.56, .16, 4.33) if m else (.42, .125, 3.28)
    for i, (a, b, f, c) in enumerate(L):
        y = top - (i + 1) * h - i * gap
        if m:
            box(ax, .02, y, 2.6, h, a, b, c); note(ax, 3.58, y + h / 2, f, INK, 9.8, ha='right', weight='bold')
        else:
            x = 1.35 - i * .15; w = 2.65 + i * .3
            box(ax, x, y, w, h, '', '', c); note(ax, x + w / 2, y + h / 2, a, INK, 9.8, weight='bold')
            note(ax, 5.05, y + h / 2 + .09, f, INK, 9.8, ha='left', weight='bold'); note(ax, 5.05, y + h / 2 - .1, b, SOFT, 8.6, ha='left')
        if i < 5:
            arrow(ax, (1.3 if m else 2.675, y), (1.3 if m else 2.675, y - gap))
    return fig


def mission(sectors, T=180, n=20, N=6, seed=0):
    """6 апаратів, 2 комірки за секунду. Сектори — змійка у своїй смузі, інакше випадкове блукання."""
    rng = np.random.default_rng(seed)
    seen, cov, who = np.zeros((n, n), int) - 1, [], []
    if sectors:
        routes = []
        for i in range(N):
            rows = range(i // 3 * 10, i // 3 * 10 + 10)
            cols = [range(0, 7), range(7, 14), range(14, 20)][i % 3]
            routes.append([(r, c) for k, r in enumerate(rows) for c in (cols if k % 2 == 0 else reversed(cols))])
    p = [(5 + 10 * (i // 3), 3 + 7 * (i % 3)) for i in range(N)]; h = rng.integers(0, 4, N)
    for t in range(T * 2):
        for i in range(N):
            if sectors:
                p[i] = routes[i][min(t, len(routes[i]) - 1)]
            elif t:
                while True:
                    if rng.random() < .25:
                        h[i] = rng.integers(0, 4)
                    q = (p[i][0] + (0, 1, 0, -1)[h[i]], p[i][1] + (1, 0, -1, 0)[h[i]])
                    if 0 <= min(q) and max(q) < n:
                        p[i] = q
                        break
                    h[i] = rng.integers(0, 4)
            if seen[p[i]] < 0:
                seen[p[i]] = i
        cov.append((seen >= 0).mean() * 100)
        who.append((seen.copy(), list(p)))
    return np.array(cov), who


def l5_coverage(m):
    a1, w1 = mission(True); a2, w2 = mission(False, seed=1)
    fig, ax = plt.subplots(3, 1, figsize=(WM, 8.2), layout='constrained', height_ratios=(1.35, 1.35, 1)) if m else plt.subplots(1, 3, figsize=(W, 2.45), layout='constrained', width_ratios=(1, 1, 1.25))
    cm = matplotlib.colors.ListedColormap(['#ffffff', '#cfc7f5', '#f0d9ad', '#b5dfe8', '#b9e3c6', '#f3c3cc', '#d3d4de'])
    for a, w, c, t in ((ax[0], w1, a1, 'Сектори'), (ax[1], w2, a2, 'Навмання')):
        s, p = w[39]
        a.pcolormesh(s, cmap=cm, vmin=-1, vmax=5, edgecolor='#e3e4ec', lw=.4)
        a.plot([q[1] + .5 for q in p], [q[0] + .5 for q in p], 'o', color=INK, ms=6, mec='white')
        a.set(aspect='equal', xticks=[], yticks=[], title=f'{t}, 20-та с: {c[39]:.0f} %')
    a, t = ax[2], np.arange(1, 361) / 2
    a.plot(t, a1, color=VIOLET); a.plot(t, a2, color=AMBER, ls='-'); a.axhline(90, color=SOFT, lw=1.2, ls='--')
    a.text(178, 82, 'ціль 90 %', ha='right', fontsize=8.8, color=SOFT); a.text(45, 102.5, 'сектори', fontsize=9.2); a.text(82, 60, 'навмання', fontsize=9.2)
    a.set(title='Покриття, %', xlabel='час, с', xlim=(0, 180), ylim=(0, 113), yticks=range(0, 101, 20), xticks=[0, 60, 120, 180]); a.grid(axis='y')
    return fig


FIGS = [l1_loop, l1_step, l1_load, l2_loop, l2_phases, l3_reward, l3_failures, l4_neigh, l4_why, l4_attn, l5_levels, l5_coverage]
if __name__ == '__main__':
    main(FIGS, Path(__file__).resolve().parent.parent)
