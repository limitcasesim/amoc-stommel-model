"""All scenes for episode 1. Each scene: f(cv, t, d, X) with local time t in [0, d)."""
from __future__ import annotations

import math
import os
import sys

import numpy as np

from engine import *  # noqa: F401,F403

MD = os.path.join(ROOT, "build", "model")
V = np.load(os.path.join(MD, "validation.npz"))
E1 = np.load(os.path.join(MD, "exp1.npz"))
ENS = np.load(os.path.join(MD, "ensemble.npz"))
NUD = np.load(os.path.join(MD, "nudge.npz"))
SV0 = 17.0
Q0 = 1.3027756377319946
TIP = 1.2201153171955244

def sv(q):
    return SV0 * np.asarray(q) / Q0

# experiment 1 split into up / down paths (in dial space)
_up = E1["t"] <= float(E1["t_up"])
UP_D, UP_S = E1["dial"][_up], E1["sv"][_up]
DN_D, DN_S = E1["dial"][~_up], E1["sv"][~_up]

# ---------------------------------------------------------------- shared drawings
def boxes(cv, cx, cy, flow, t, fresh=0.0, drip=0.0, sc=1.0, a=1.0, labels=True, salt=0.0):
    """Two-box model. flow in [-1, 1] (1 = today's strong flow)."""
    bw, bh, gap = 330 * sc, 250 * sc, 300 * sc
    lx, rx = cx - gap / 2 - bw, cx + gap / 2
    ty = cy - bh / 2
    north_col = CYAN if fresh < 0.5 else ICE
    rrect(cv, lx, ty, bw, bh, 22 * sc, ORANGE, 0.16 * a)
    rrect(cv, lx, ty, bw, bh, 22 * sc, ORANGE, 0.9 * a, 3 * sc)
    rrect(cv, rx, ty, bw, bh, 22 * sc, north_col, 0.10 + 0.18 * fresh * a)
    rrect(cv, rx, ty, bw, bh, 22 * sc, north_col, 0.9 * a, 3 * sc)
    if labels:
        text(cv, "TROPICS", lx + bw / 2, ty + bh + 48 * sc, 28 * sc, ORANGE, a, bold=True, letter=3)
        text(cv, "warm, salty", lx + bw / 2, ty + bh + 82 * sc, 22 * sc, MUTED, a)
        text(cv, "NORTH", rx + bw / 2, ty + bh + 48 * sc, 28 * sc, CYAN, a, bold=True, letter=3)
        text(cv, "cold", rx + bw / 2, ty + bh + 82 * sc, 22 * sc, MUTED, a)
    # pipes
    top = [(lx + bw, ty + 55 * sc), (rx, ty + 55 * sc)]
    bot = [(rx, ty + bh - 55 * sc), (lx + bw, ty + bh - 55 * sc)]
    cv.drawLine(*top[0], *top[1], paint(DIM, a, 26 * sc))
    cv.drawLine(*bot[0], *bot[1], paint(DIM, a, 26 * sc))
    if abs(flow) > 0.01:
        spd = 160 * sc * flow
        if flow > 0:
            flow_dashes(cv, top, t, ORANGE, 9 * sc, a, speed=abs(spd), dash=24 * sc, gap=20 * sc)
            flow_dashes(cv, bot, t, CYAN, 9 * sc, a, speed=abs(spd), dash=24 * sc, gap=20 * sc)
        else:
            flow_dashes(cv, top[::-1], t, CYAN, 9 * sc, a, speed=abs(spd), dash=24 * sc, gap=20 * sc)
            flow_dashes(cv, bot[::-1], t, ORANGE, 9 * sc, a, speed=abs(spd), dash=24 * sc, gap=20 * sc)
        # sinking arrow in the north box
        sx = rx + bw * 0.5
        h = (bh - 110 * sc)
        y0 = ty + 55 * sc
        frac = (t * abs(flow) * 0.9) % 1.0
        for k in range(3):
            ff = (frac + k / 3) % 1.0
            yy = y0 + ff * h if flow > 0 else y0 + (1 - ff) * h
            cv.drawCircle(sx, yy, 6 * sc, paint(CYAN if flow > 0 else ORANGE, a * math.sin(ff * math.pi)))
    # salt particles riding the top pipe
    if salt > 0:
        n = int(10 * salt * max(0.15, abs(flow)))
        for k in range(n):
            ff = (t * 0.25 * max(0.1, flow) + k / max(1, n)) % 1.0
            x = lerp(top[0][0], top[1][0], ff)
            cv.drawCircle(x, top[0][1] - 26 * sc, 5 * sc, paint(WHITE, a * 0.8))
    # freshwater drip
    if drip > 0:
        dx = rx + bw * 0.72
        for k in range(4):
            ff = (t * 1.3 + k / 4) % 1.0
            cv.drawCircle(dx, ty - 120 * sc + ff * 150 * sc, 7 * sc, paint(ICE, drip * a * (1 - ff * 0.5)))
        text(cv, "fresh water", dx, ty - 140 * sc, 22 * sc, ICE, drip * a)


def exp1_axes(a=1.0):
    return Axes(250, 230, 1150, 640, (0.0, 1.5), (-4.0, 19.0))


def draw_exp1_frame(cv, ax, a=1.0):
    ax.draw(cv, a, xlabel="freshwater dial  →", ylabel="flow (Sv)", xticks=(0, 0.5, 1.0, 1.5),
            yticks=(0, 5, 10, 15), zero=True, fmt=lambda v: f"{v:g}")


def sv_at_dial_up(d):
    i = np.searchsorted(UP_D, d)
    return float(UP_S[min(i, len(UP_S) - 1)])


# ---------------------------------------------------------------- scenes
def s_hook_model(cv, t, d, X):
    bg(cv)
    boxes(cv, W / 2, H / 2 - 20, 1.0, t, drip=fade(t, X.at("pouring"), 0.5), salt=0.6)
    # code overlay flicker after "in code"
    tc = X.at("in code")
    if tc <= t < tc + 2.4:
        al = fade(t, tc, 0.2) * (1 - prog(t, tc + 2.0, 0.4))
        rrect(cv, 0, 0, W, H, 0, BG, 0.92 * al)
        lines = ["def rhs(T, S, eta2):", "    q = T - S", "    dT = eta1 - T * (1 + abs(q))",
                 "    dS = eta2 - S * (eta3 + abs(q))", "    return dT, dS", "", "# Stommel (1961)"]
        for i, ln in enumerate(lines):
            text(cv, ln, 520, 330 + i * 62 - (t - tc) * 30, 40, ORANGE if i == 0 else WHITE, al, align="left")
    gauge(cv, 17.0, a=fade(t, 0.3))


def s_hook_collapse(cv, t, d, X):
    bg(cv)
    ax = Axes(260, 200, 1100, 640, (0.0, 1.5), (-4, 19))
    draw_exp1_frame(cv, ax, fade(t, 0, 0.3))
    tc = X.at("collapsed")
    f = clamp(t / max(0.1, tc - 0.2))  # slide up to the cliff
    dial = lerp(0, TIP, ease_in_out(f) * 0.995)
    if t > tc - 0.2:
        dial = lerp(TIP, 1.45, ease_out(prog(t, tc - 0.2, 1.4)))
    m = UP_D <= dial
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 6, glow=True)
    gauge(cv, sv_at_dial_up(dial))


def s_hook_hyst(cv, t, d, X):
    bg(cv)
    ax = Axes(260, 200, 1100, 640, (0.0, 1.5), (-4, 19))
    draw_exp1_frame(cv, ax)
    polyline(cv, ax.pts(UP_D, UP_S), ORANGE, 5, 0.8)
    tb = X.at("turned the water back down")
    f = ease_in_out(prog(t, tb, max(1.0, d - (tb) - 1.0)))
    n_stop = int(np.argmax(DN_D < 0.97))
    n = int(n_stop * f)
    if n > 1:
        polyline(cv, ax.pts(DN_D[:n], DN_S[:n]), CYAN, 6, glow=True)
        gauge(cv, float(DN_S[n - 1]))
    else:
        gauge(cv, float(UP_S[-1]))
    tn = X.at("NOT")
    title_card(cv, "Turned down. Still broken.", t, tn, size=54, y=150, color=ICE)


HOOK_VIEW = MapView(5, 52, 52)
HOOK_CITIES = [(-0.13, 51.5), (2.35, 48.86), (10.75, 59.9), (-3.19, 55.95), (13.4, 52.5), (4.9, 52.37), (-6.26, 53.35), (12.57, 55.68)]


def s_hook_cloud(cv, t, d, X):
    bg(cv)
    tr, td = ens_tr()
    tm = X.at("five thousand")
    tx = tm + 1.8  # lines dissolve away here, map comes back to full strength
    dim = 1 - 0.75 * fade(t, tm - 0.9, 0.5) * (1 - fade(t, tx, 0.6))
    cold = fade(t, X.at("how cold"), 1.2)
    draw_map(cv, HOOK_VIEW, fade(t, 0, 0.5) * dim, tint=CYAN, tint_a=0.25 * cold * (1 - fade(t, tx, 0.8)))
    for i, (lo, la) in enumerate(HOOK_CITIES):
        city(cv, HOOK_VIEW, lo, la, "", t, 0.6 + i * 0.15, ICE, a=dim)
    title_card(cv, "How cold do your winters get?", t, X.at("how cold"), size=46, y=150,
               a=1 - fade(t, tm - 0.9, 0.4))
    out = 1 - prog(t, tx, 0.6)
    if out > 0 and t > tm - 0.9:
        ax = Axes(260, 200, 1400, 640, (0, 2.4), (-1.05, 1.05))
        n = int(clamp(prog(t, max(0, tm - 0.8), 2.2)) * tr.shape[1])
        for k in range(n):
            polyline(cv, ax.pts(td, tr[:, k]), ORANGE, 2, 0.12 * out)
        title_card(cv, "5,000 runs", t, tm, size=72, y=160, a=out)
def s_paradox_map(cv, t, d, X):
    bg(cv)
    v1 = MapView(-28, 50, 95)
    v2 = MapView(-28, 49, 80)
    tl = X.at("London")
    tp = 3.2  # one slow camera move from the hook's Europe view out over the Atlantic
    if t < tp:
        v = MapView.blend(HOOK_VIEW, v1, prog(t, 0.5, tp - 0.5))
    else:
        v = MapView.blend(v1, v2, prog(t, tp, max(1.0, d - tp)))
    draw_map(cv, v)
    for lo, la in HOOK_CITIES[1:]:
        city(cv, v, lo, la, "", t, -1.0, ICE, a=1 - prog(t, 0.4, 1.6))
    city(cv, v, -0.13, 51.5, "", t, -1.0, ICE, a=1 - prog(t, tl, 0.4))
    city(cv, v, -0.13, 51.5, "London", t, tl, ORANGE)
    tw = X.at("straight west")
    f = ease_in_out(prog(t, tw, 2.5))
    if f > 0:
        lon = lerp(-0.13, -55.6, f)
        x0, y0 = v.xy(-0.13, 51.5)
        x1, y1 = v.xy(lon, 51.45)
        cv.drawLine(x0, y0, x1, y1, paint(WHITE, 0.6, 2.5))
        text(cv, "51.5° N", (x0 + x1) / 2, y0 - 22, 26, MUTED, fade(t, tw + 0.5))
    city(cv, v, -55.6, 51.37, "St. Anthony", t, X.at("you hit"), CYAN, label_side="left")


def s_paradox_temps(cv, t, d, X):
    bg(cv)
    v = MapView(-28, 49, 80)
    draw_map(cv, v, 0.55)
    city(cv, v, -0.13, 51.5, "", t, 0, ORANGE)
    city(cv, v, -55.6, 51.37, "", t, 0, CYAN)
    badge(cv, "+5°C", "London, January average", W * 0.68, 470, ORANGE, t, X.at("London averages"), 130)
    badge(cv, "−10°C", "St. Anthony, January average", W * 0.30, 470, CYAN, t, X.at("averages about minus"), 130)
    tg = X.at("Fifteen degrees")
    al = fade(t, tg)
    if al > 0:
        cv.drawLine(W * 0.38, 640, W * 0.60, 640, paint(WHITE, al, 3))
        text(cv, "15°C apart", W / 2, 700, 44, WHITE, al, bold=True)
    for i, w in enumerate(["Same latitude.", "Same sun."]):
        text(cv, w, W / 2, 860 + i * 52, 34, MUTED, fade(t, X.at(w.split()[1].rstrip("."))))
    source_card(cv, "Met Office & Environment Canada 1991–2020 averages", t, 0.5)


CURRENT_N = [(-88, 24), (-80, 26), (-76, 33), (-68, 39), (-55, 42), (-42, 46), (-30, 51), (-20, 56), (-12, 61), (-6, 65)]
CURRENT_SINK = [(-6, 65), (-15, 66), (-25, 64), (-35, 61)]
CURRENT_DEEP = [(-35, 61), (-45, 55), (-52, 45), (-62, 36), (-70, 28), (-60, 15), (-45, 2)]


def s_current(cv, t, d, X):
    bg(cv)
    v = MapView(-40, 44, 105)
    draw_map(cv, v)
    n = [v.xy(*p) for p in CURRENT_N]
    s = [v.xy(*p) for p in CURRENT_SINK]
    dp = [v.xy(*p) for p in CURRENT_DEEP]
    f1 = ease_in_out(prog(t, 0.3, 3.0))
    polyline(cv, n, ORANGE, 10, 0.35, upto=f1)
    if f1 > 0.1:
        flow_dashes(cv, n, t, ORANGE, 8, upto=f1)
    tg = X.at("Greenland")
    f2 = ease_in_out(prog(t, tg, 1.5))
    polyline(cv, s, CYAN, 8, 0.8, upto=f2)
    ts = X.at("sinks")
    if t > ts:
        x, y = v.xy(-30, 63)
        for k in range(4):
            ff = ((t - ts) * 0.8 + k / 4) % 1
            cv.drawCircle(x, y + ff * 60, 7, paint(CYAN, math.sin(ff * math.pi)))
        text(cv, "sinks", x + 40, y + 40, 28, CYAN, fade(t, ts), bold=True, align="left")
    tb = X.at("flows back south")
    f3 = ease_in_out(prog(t, tb, 2.5))
    if f3 > 0:
        polyline(cv, dp, CYAN, 6, 0.3, upto=f3)
        flow_dashes(cv, dp, t, CYAN, 5, 0.7, upto=f3, dash=14, gap=18)
        text(cv, "deep return flow", *v.xy(-66, 22), 26, CYAN, fade(t, tb + 0.6))
    text(cv, "warm, salty water flows north", *v.xy(-60, 31), 28, ORANGE, fade(t, 0.8), bold=True)


def s_acronym(cv, t, d, X):
    bg(cv)
    words = ["Atlantic", "Meridional", "Overturning", "Circulation"]
    ta = X.at("Atlantic")
    tc = X.at("just call it")
    if t < tc:
        for i, w in enumerate(words):
            al = fade(t, ta + i * 0.55)
            text(cv, w[0], 640, 330 + i * 120, 96, ORANGE, al, bold=True, align="right")
            text(cv, w[1:], 645, 330 + i * 120, 96, WHITE, al * 0.85, align="left")
        title_card(cv, "AMOC", t, max(0.0, ta - 1.2), size=60, y=150, color=ORANGE)
    else:
        title_card(cv, "the current", t, tc, size=110, color=WHITE)


def s_drain(cv, t, d, X):
    bg(cv)
    cx, cy = W * 0.5, H * 0.52
    text(cv, "SOUTH", cx - 520, cy + 10, 30, MUTED, 1, bold=True, letter=3)
    text(cv, "NORTH", cx + 520, cy + 10, 30, MUTED, 1, bold=True, letter=3)
    rrect(cv, cx - 420, cy - 170, 840, 340, 40, BG2, 0.9)
    rrect(cv, cx - 420, cy - 170, 840, 340, 40, DIM, 1, 3)
    hx, hy = cx + 300, cy
    clog = fade(t, X.at("lighter"), 1.6)
    speed = 1.0 - 0.8 * clog
    for k in range(9):
        ph = (t * 0.35 * speed + k / 9) % 1.0
        rx_ = lerp(330, 8, ph)
        ang = ph * 8 + k
        x = hx - (1 - ph) * 330 + math.cos(ang) * rx_
        y = hy + math.sin(ang) * lerp(380, 8, ph) * 0.35
        cv.drawCircle(x, y, 7, paint(ORANGE if ph < 0.6 else CYAN, 0.9 * (1 - ph * 0.4)))
    cv.drawCircle(hx, hy, 26, paint(BG, 1))
    cv.drawCircle(hx, hy, 26, paint(CYAN, 1, 3))
    title_card(cv, "The pull is in the north.", t, X.at("The pull"), size=50, y=200)
    if clog > 0:
        cv.drawCircle(hx, hy, 120 * clog, paint(ICE, 0.35 * clog, blur=30))
        text(cv, "fresh water", hx, hy - 150, 28, ICE, clog, bold=True)
    text(cv, "a drain, not a conveyor belt", cx, cy + 260, 30, MUTED, fade(t, X.at("drain is closer")))


def s_caveat(cv, t, d, X):
    bg(cv)
    tl = X.at("A lot colder")
    tbig = X.at("in the big climate models")
    if t < tbig:
        title_card(cv, "Where does Europe's mild winter come from?", t, 0.2, size=46, y=260)
        hs = fade(t, X.at("2002"), 0.6)
        for i, (lab, col) in enumerate([("the ocean current", ORANGE), ("the winds", ICE)]):
            x = W / 2 + (i * 2 - 1) * 300
            al = fade(t, 0.8 + i * 0.4) * ((1 - 0.6 * hs) if i == 0 else 1)
            if i == 1 and hs > 0:
                glow_rect(cv, x - 230, 400, 460, 260, 30, ICE, 0.22 * hs * (0.8 + 0.2 * math.sin(t * 4)), 20)
                text(cv, "Seager 2002: mostly the winds", x, 700, 28, ICE, hs, bold=True)
            rrect(cv, x - 210, 420, 420, 220, 24, col, 0.12 * al)
            rrect(cv, x - 210, 420, 420, 220, 24, col, al, 3)
            text(cv, lab, x, 545, 38, col, al, bold=True)
        text(cv, "?", W / 2, 560, 80, WHITE, fade(t, 1.6), bold=True)
        source_card(cv, "Seager et al. 2002, Q. J. R. Meteorol. Soc.", t, X.at("2002"))
    else:
        v = MapView(5, 54, 50)
        cool = fade(t, tl, 0.8)
        draw_map(cv, v, tint=CYAN, tint_a=0.55 * cool)
        title_card(cv, "Current off → northern Europe cools", t, tbig + 0.1, size=46, y=150)
        source_card(cv, "e.g. van Westen et al. 2024, Sci. Adv.", t, tbig + 0.3)


def s_rapid(cv, t, d, X):
    bg(cv)
    v = MapView(-50, 30, 80)
    draw_map(cv, v)
    tr = X.at("RAPID")
    f = ease_out(prog(t, tr - 0.6, 1.6))
    lons = np.linspace(-80, -14, 18)
    for i, lo in enumerate(lons):
        if f > 0 and i / len(lons) <= f:
            x, y = v.xy(lo, 26.5)
            glow_dot(cv, x, y, 5 + math.sin(t * 5 + i) * 1.2, ORANGE)
    if f > 0:
        x0, y = v.xy(-80, 26.5); x1, _ = v.xy(-14, 26.5)
        cv.drawLine(x0, y, x0 + (x1 - x0) * f, y, paint(ORANGE, 0.5, 2))
        text(cv, "RAPID array, 26.5° N, since 2004", (x0 + x1) / 2, y + 60, 30, WHITE, fade(t, tr), bold=True)
    tsv = X.at("Sverdrup is")
    al = fade(t, tsv)
    rrect(cv, W / 2 - 330, 120, 660, 110, 18, BG2, 0.9 * al)
    text(cv, "1 Sverdrup = 1,000,000 m³ per second", W / 2, 188, 36, WHITE, al, bold=True)
    badge(cv, "17 Sv", "measured average", W - 330, 760, ORANGE, t, X.at("seventeen"), 110)
    source_card(cv, "RAPID / Johns et al. 2023, Phil. Trans. R. Soc. A", t, tr)


def s_scale(cv, t, d, X):
    bg(cv)
    th = X.at("petawatts")
    if t < th - 0.3:
        title_card(cv, "≈ 80 Amazon Rivers", t, 0.1, size=60, y=170)
        for i in range(80):
            al = fade(t, 0.3 + i * 0.02, 0.2)
            x = 360 + (i % 16) * 76
            y = 330 + (i // 16) * 110
            p = skia.Path()
            p.moveTo(x, y)
            for k in range(1, 6):
                p.lineTo(x + 12 * math.sin(k + i), y + k * 14)
            cv.drawPath(p, paint(CYAN, al, 5))
        source_card(cv, "Amazon mean discharge ≈ 0.21 Sv", t, 0.6)
    else:
        title_card(cv, "1.2 petawatts of heat, northward", t, th - 0.3, size=54, y=230)
        f = ease_out(prog(t, th, 1.5))
        rrect(cv, 300, 420, 1320 * f, 90, 14, ORANGE, 0.9)
        text(cv, "the current's heat", 320, 485, 34, BG, fade(t, th + 0.7, 0.3), bold=True, align="left")
        te = X.at("energy humans use")
        g = ease_out(prog(t, te - 0.5, 0.8))
        rrect(cv, 300, 600, max(2, 22 * g), 90, 6, WHITE, 0.95 * g)
        text(cv, "all human energy use (≈ 1/60)", 345, 665, 32, WHITE, g, align="left")
        source_card(cv, "Heat: Moat/NOC (RAPID). Energy: Energy Institute 2024", t, th)


def s_gauge_intro(cv, t, d, X):
    bg(cv)
    f = ease_in_out(prog(t, d - 1.6, 1.4))
    x = lerp(W / 2, W - 230, f); y = lerp(H / 2 - 40, 150, f); r = lerp(230, 92, f)
    cv.save()
    sc = r / 92
    cv.translate(x, y); cv.scale(sc, sc); cv.translate(-(W - 230), -150)
    gauge(cv, 17.0, a=fade(t, 0.1))
    cv.restore()
    text(cv, "the one number to follow", W / 2, H - 160, 34, MUTED, fade(t, 0.8) * (1 - f))


def s_two_box(cv, t, d, X):
    bg(cv)
    tb = X.at("two boxes")
    tc = X.at("Cold makes")
    tf = X.at("Fresh water makes")
    flow = 1.0
    if t > tc:
        flow = lerp(1.0, 1.35, ease_out(prog(t, tc, 1.2)))
    if t > tf:
        flow = lerp(1.35, 0.55, ease_out(prog(t, tf, 1.5)))
    if t > X.at("I scaled the model"):
        flow = lerp(0.55, 1.0, ease_out(prog(t, X.at("I scaled the model"), 1.2)))
    if t < tb - 0.2:
        v = MapView(-40, 44, 105)
        draw_map(cv, v, 1 - fade(t, tb - 1.0, 0.8))
        source_card(cv, "Stommel 1961, Tellus", t, X.at("Henry Stommel"))
        text(cv, "the whole ocean won't fit on my desk", W / 2, 180, 40, MUTED,
             fade(t, 0.3) * (1 - fade(t, X.at("Henry Stommel") - 0.4, 0.3)))
        text(cv, "Henry Stommel, 1961", W / 2, 180, 50, WHITE, fade(t, X.at("Henry Stommel")), bold=True)
    else:
        boxes(cv, W / 2, H / 2 - 30, flow, t, drip=fade(t, tf, 0.4) * (1 - fade(t, X.at("I scaled the model"))), a=fade(t, tb - 0.2))
        # light up each box as it is named, then the pipes for "the difference in weight"
        bw, bh, gap = 330, 250, 300
        lx, rx, ty = W / 2 - gap / 2 - bw, W / 2 + gap / 2, H / 2 - 30 - bh / 2
        for x0, key, col in [(lx, "salty tropics", ORANGE), (rx, "cold north", CYAN)]:
            ta = X.at(key)
            hl = fade(t, ta - 0.2, 0.3) * (1 - fade(t, ta + 1.6, 0.5))
            if hl > 0:
                glow_rect(cv, x0 - 10, ty - 10, bw + 20, bh + 20, 28, col, 0.35 * hl, 18)
        tw_ = X.at("difference in weight")
        hp = fade(t, tw_, 0.3) * (1 - fade(t, tw_ + 2.0, 0.5))
        if hp > 0:
            glow_rect(cv, lx + bw, ty + 20, gap, bh - 40, 20, WHITE, 0.10 * hp, 16)
        source_card(cv, "Stommel 1961, Tellus", t, tb)
        title_card(cv, "Heavier north → stronger flow", t, tc, size=40, y=150, a=1 - fade(t, tf))
        title_card(cv, "Lighter north → weaker flow", t, tf, size=40, y=150, a=1 - fade(t, X.at("I scaled the model")))
    tsc = X.at("I scaled the model")
    gauge(cv, sv(Q0 * flow), a=1.0)
    text(cv, "starting flow scaled to RAPID's 17 Sv", W - 230, 330, 18, MUTED, fade(t, tsc))


def s_salt_loop(cv, t, d, X):
    bg(cv)
    k = ease_in_out(prog(t, X.at("if the flow weakens"), 6.0))
    flow = 1.0 - 0.7 * k
    g = ease_in_out(prog(t, 0.0, 0.8))  # glide from the two-box scene's size and position
    boxes(cv, W / 2, lerp(H / 2 - 30, H / 2 + 60, g), flow, t, fresh=k, salt=1.0, sc=lerp(1.0, 0.8, g))
    source_card(cv, "Stommel 1961, Tellus", t, -1.0, a=1 - fade(t, 0.6, 0.5))
    text(cv, "salt", W / 2, H / 2 - 90, 26, WHITE, fade(t, X.at("carries salt")), bold=True)
    tl = X.at("A loop")
    al = fade(t, tl)
    if al > 0:
        cx, cy, r = W / 2, 170, 70
        cv.drawArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), 0, 300, False, paint(ORANGE, al, 6))
        arrow_head(cv, cx + r * math.cos(math.radians(300)), cy + r * math.sin(math.radians(300)), math.radians(30), 16, ORANGE, al)
        text(cv, "less flow → less salt → less flow", W / 2, 290, 34, WHITE, al, bold=True)
    gauge(cv, sv(Q0 * flow))


def s_two_states(cv, t, d, X):
    bg(cv)
    pre = 0.6 * fade(t, 0.0, 0.5)  # recap of the model while "two boxes and one loop" is said
    boxes(cv, W * 0.27, H / 2, 1.0, t, sc=0.55, a=max(pre, fade(t, X.at("runs strong"))))
    boxes(cv, W * 0.73, H / 2, -0.12, t, sc=0.55, fresh=1.0, a=max(pre, fade(t, X.at("barely runs"))))
    text(cv, "STRONG", W * 0.27, 300, 40, ORANGE, fade(t, X.at("runs strong")), bold=True, letter=4)
    text(cv, "WEAK, REVERSED", W * 0.73, 300, 40, CYAN, fade(t, X.at("barely runs")), bold=True, letter=4)
    title_card(cv, "Two stable states", t, X.at("two stable states"), size=56, y=170)


def theory_axes():
    return Axes(300, 200, 1150, 650, (0.0, 1.6), (-8.0, 19.0))


def draw_theory(cv, ax, upto, a=1.0):
    q, e = V["q_curve"], V["e_curve"]
    m = (e >= 0) & (e <= 1.6)
    pts = ax.pts(e[m], sv(q[m]))
    # draw dashed by drawing short segments
    n = int(len(pts) * upto)
    for i in range(0, n - 1, 14):
        polyline(cv, pts[i:i + 8], WHITE, 3, 0.8 * a)


def s_theory(cv, t, d, X):
    bg(cv)
    ax = theory_axes()
    ax.draw(cv, fade(t, 0), xlabel="freshwater dial  →", ylabel="steady flow (Sv)", xticks=(0, 0.5, 1.0, 1.5),
            yticks=(-5, 0, 5, 10, 15), zero=True, fmt=lambda v: f"{v:g}")
    draw_theory(cv, ax, ease_in_out(prog(t, 0.5, d * 0.7)))
    for lab, key, xy in [("strong state", "strong state", (0.35, 16.5)), ("weak state", "weak state", (1.3, -5.5))]:
        x, y = ax.xy(*xy)
        text(cv, lab, x, y, 28, ORANGE if "strong" in lab else CYAN, fade(t, X.at(key)), bold=True)
    tf = X.at("And a fold")
    x, y = ax.xy(TIP, sv(0.392))
    al = fade(t, tf)
    cv.drawCircle(x, y, 18, paint(RED, al, 3))
    text(cv, "the fold", x + 30, y - 24, 30, RED, al, bold=True, align="left")
    source_card(cv, "Stommel 1961; Cessi 1994, J. Phys. Oceanogr.", t, 0.4)


def s_validation(cv, t, d, X):
    bg(cv)
    tb = X.at("Now let's break it")
    ax = theory_axes()
    ax.draw(cv, 1, xlabel="freshwater dial  →", ylabel="steady flow (Sv)", xticks=(0, 0.5, 1.0, 1.5),
            yticks=(-5, 0, 5, 10, 15), zero=True, fmt=lambda v: f"{v:g}")
    draw_theory(cv, ax, 1.0)
    tc = X.at("here's my code")
    pts = np.vstack([V["strong"], V["weak"]])
    order = np.argsort(pts[:, 0])
    for i, j in enumerate(order):
        e, q = pts[j]
        al = fade(t, tc + i * 0.06, 0.2)
        x, y = ax.xy(e, sv(q))
        cv.drawCircle(x, y, 9, paint(ORANGE, al))
    tm = X.at("Thirty-nine")
    title_card(cv, "39 of 39 on the curve  ✓", t, tm, size=44, y=150, color=ORANGE)
    text(cv, "theory (dashed)   ·   my code (dots)", W / 2, 1000, 26, MUTED, fade(t, tc))
    if t > tb - 0.25:
        rrect(cv, 0, 0, W, H, 0, BG, 0.85 * fade(t, tb - 0.25, 0.4))
        title_card(cv, "Now let's break it.", t, tb, size=64, color=ORANGE)


def s_exp1_intro(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax, fade(t, 0.6))
    title_card(cv, "EXPERIMENT 1", t, 0, size=40, y=130, color=MUTED)
    title_card(cv, "add meltwater, slowly", t, 0.3, size=56, y=190)
    x, y = ax.xy(0, 17)
    glow_dot(cv, x, y, 8, ORANGE, fade(t, X.at("full strength")))
    gauge(cv, 17.0)
    dial_icon_small(cv, 1600, 760, 0.0, a=fade(t, X.at("Greenland")))


def s_exp1_slide(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax)
    marks = [("Sixteen", 16.0), ("Fifteen", 15.0), ("Thirteen", 13.0), ("Eleven", 11.0)]
    # map spoken values to dial positions on the up path
    def dial_for(svv):
        i = np.argmax(UP_S <= svv)
        return float(UP_D[i])
    keys = [(0.0, 0.0)]
    for w, v in marks:  # arrive on the spoken value, hold while its label is up
        keys += [(X.at(w), dial_for(v)), (X.at(w) + 0.6, dial_for(v))]
    keys += [(d, dial_for(9.0))]
    dial = 0.0
    for (t0, d0), (t1, d1) in zip(keys[:-1], keys[1:]):
        if t0 <= t < t1:
            dial = lerp(d0, d1, ease_in_out((t - t0) / max(0.05, t1 - t0)))
    if t >= keys[-1][0]:
        dial = keys[-1][1]
    m = UP_D <= dial
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 6, glow=True)
    x, y = ax.xy(dial, sv_at_dial_up(dial))
    glow_dot(cv, x, y, 8, ORANGE)
    for w, v in marks:
        tw = X.at(w)
        al = fade(t, tw, 0.15) * (1 - prog(t, tw + 0.55, 0.2))
        text(cv, f"{v:g}", x + 44, y - 44, 48, WHITE, al, bold=True, align="left")
    title_card(cv, "weaker, but smooth", t, X.at("getting weaker"), size=40, y=150, color=MUTED)
    dial_icon_small(cv, 1600, 760, dial / TIP)
    gauge(cv, sv_at_dial_up(dial))


def s_rehook(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    dial = UP_D[np.argmax(UP_S <= 9.0)]
    z = 1 + 0.6 * ease_in_out(prog(t, 0.1, d - 0.2))
    x, y = ax.xy(dial, 9.0)
    cv.save()
    cv.translate(x, y); cv.scale(z, z); cv.translate(-x, -y)
    draw_exp1_frame(cv, ax)
    m = UP_D <= dial
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 6, glow=True)
    glow_dot(cv, x, y, 8, ORANGE)
    cv.restore()
    gauge(cv, 9.0)


def s_cliff(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax)
    d9 = UP_D[np.argmax(UP_S <= 9.0)]
    tf = X.at("It falls")
    # approach the tip, then collapse slowly over ~4.5 s
    if t < tf:
        dial = lerp(d9, TIP, ease_in_out(prog(t, 0, tf)))
        m = UP_D <= dial
    else:
        f = ease_in_out(prog(t, tf, 4.5))
        idx_tip = np.argmax(UP_D >= TIP)
        idx_end = np.argmax(UP_S < -1.5) + 30
        k = int(lerp(idx_tip, idx_end, f))
        if t > tf + 4.5:  # keep turning the dial up to the end of the ramp
            k = int(lerp(idx_end, len(UP_D) - 1, ease_in_out(prog(t, tf + 4.5, max(1.0, d - tf - 5.0)))))
        m = np.arange(len(UP_D)) <= k
        dial = UP_D[k]
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 6, glow=True)
    i_last = np.nonzero(m)[0][-1]
    x, y = ax.xy(UP_D[i_last], UP_S[i_last])
    glow_dot(cv, x, y, 9, RED if t > tf else ORANGE)
    xt, yt = ax.xy(TIP, sv(0.392))
    text(cv, "1.2 on the dial", xt + 150, yt - 90, 30, WHITE, fade(t, X.at("one point two")), bold=True)
    tb = X.at("backwards")
    title_card(cv, "running weakly backwards", t, tb, size=44, y=150, color=CYAN)
    gauge(cv, float(UP_S[i_last]))


def s_why(cv, t, d, X):
    bg(cv)
    k = ease_in_out(prog(t, 0.3, d * 0.7))
    flow = lerp(0.3, -0.1, k)
    boxes(cv, W / 2, H / 2 + 60, flow, t, fresh=0.6 + 0.4 * k, salt=1.0 * (1 - k), sc=0.8)
    al = 1.0
    cx, cy, r = W / 2, 170, 70
    spin = t * (1 + 4 * k)
    cv.save(); cv.translate(cx, cy); cv.rotate(math.degrees(spin)); cv.translate(-cx, -cy)
    cv.drawArc(skia.Rect(cx - r, cy - r, cx + r, cy + r), 0, 300, False, paint(RED, al, 6))
    arrow_head(cv, cx + r * math.cos(math.radians(300)), cy + r * math.sin(math.radians(300)), math.radians(30), 16, RED, al)
    cv.restore()
    text(cv, "the loop took over", W / 2, 290, 36, WHITE, fade(t, X.at("Less salt")), bold=True)
    title_card(cv, "The drain clogged.", t, X.at("The drain clogged"), size=44, y=H - 90, color=ICE)
    gauge(cv, float(UP_S[-1]))


def dial_icon_small(cv, cx, cy, frac, a=1.0):
    """Corner dial used through experiment 1 (frac 1 = the cliff)."""
    if a <= 0:
        return
    frac = clamp(frac * 0.8)
    cv.drawCircle(cx, cy, 64, paint(DIM, a, 9))
    cv.drawArc(skia.Rect(cx - 64, cy - 64, cx + 64, cy + 64), 135, 270 * frac, False, paint(ICE, a, 9))
    ang = math.radians(135 + 270 * frac)
    cv.drawLine(cx, cy, cx + math.cos(ang) * 48, cy + math.sin(ang) * 48, paint(WHITE, a, 6))
    text(cv, "freshwater dial", cx, cy + 108, 24, ICE, a)


def dial_icon(cv, cx, cy, frac, a=1.0, label="freshwater dial"):
    cv.drawCircle(cx, cy, 90, paint(DIM, a, 12))
    cv.drawArc(skia.Rect(cx - 90, cy - 90, cx + 90, cy + 90), 135, 270 * clamp(frac), False, paint(ICE, a, 12))
    ang = math.radians(135 + 270 * clamp(frac))
    cv.drawLine(cx, cy, cx + math.cos(ang) * 70, cy + math.sin(ang) * 70, paint(WHITE, a, 8))
    text(cv, label, cx, cy + 140, 28, ICE, a)


def s_undo(cv, t, d, X):
    bg(cv)
    f = 0.95 - 0.25 * ease_in_out(prog(t, 0.6, d))
    dial_icon(cv, W / 2, H / 2, f)
    title_card(cv, "turn it back down", t, 0.2, size=48, y=200)
    gauge(cv, float(UP_S[-1]))


def s_return(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax)
    polyline(cv, ax.pts(UP_D, UP_S), ORANGE, 5, 0.7)
    # down path: animate from start of ramp-down through recovery
    i_rec = np.argmax((DN_S > 5) & (DN_D < 1.0))
    i_end = min(len(DN_D) - 1, i_rec + 60)
    tz = X.at("zero point nine")
    if t < tz:
        f = ease_in_out(prog(t, 0.3, tz - 0.3))
        k = int(lerp(1, i_rec - 3, f))
    else:
        k = int(lerp(i_rec - 3, i_end, ease_out(prog(t, tz, 1.2))))
    polyline(cv, ax.pts(DN_D[:k], DN_S[:k]), CYAN, 6, glow=True)
    x, y = ax.xy(DN_D[k - 1], DN_S[k - 1])
    glow_dot(cv, x, y, 9, CYAN)
    for w in ["Nothing", "Still nothing"]:
        tw = X.at(w)
        al = fade(t, tw, 0.15) * (1 - prog(t, tw + 1.0, 0.3))
        text(cv, w + ".", W / 2, 170, 54, WHITE, al, bold=True)
    xc, yc = ax.xy(TIP, sv(0.392))
    text(cv, "broke here", xc - 24, yc - 40, 26, ORANGE, fade(t, 0.5), align="right")
    xr, yr = ax.xy(0.9, 4)
    text(cv, "comes back at 0.9", xr - 24, yr, 30, CYAN, fade(t, tz), bold=True, align="right")
    gauge(cv, float(DN_S[k - 1]))


def s_hysteresis(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax)
    xa, _ = ax.xy(0.9, 0); xb, _ = ax.xy(TIP, 0)
    al = fade(t, X.at("aren't the same road"))
    rrect(cv, xa, ax.y0, xb - xa, ax.h, 0, ICE, 0.10 * al)
    polyline(cv, ax.pts(DN_D, DN_S), CYAN, 6, glow=True)
    polyline(cv, ax.pts(UP_D, UP_S), ORANGE, 6, glow=True)
    title_card(cv, "HYSTERESIS", t, 0.1, size=72, y=150, color=WHITE)
    x, y = ax.xy(0.55, 15.5)
    text(cv, "way down", x, y - 40, 30, ORANGE, fade(t, X.at("way down")), bold=True)
    x, y = ax.xy(1.15, -2.5)
    text(cv, "way back", x, y + 60, 30, CYAN, fade(t, X.at("way back up")), bold=True)
    text(cv, "cut ≈ 27% to recover", (xa + xb) / 2, ax.y0 + 40, 26, ICE, fade(t, X.at("about a quarter")), bold=True)


def s_nahosmip(cv, t, d, X):
    bg(cv)
    tm = X.at("eight major climate models")
    tb_ = X.at("big models show")
    if t < tb_:
        title_card(cv, "Two boxes can't count tonnes of ice.", t, 0.3, size=50, y=230)
        boxes(cv, W / 2, H / 2 + 120, 0.6, t, drip=fade(t, X.at("real meltwater"), 0.6), sc=0.7, a=fade(t, 0.5))
        text(cv, "?", W / 2 + 430, H / 2 + 160, 90, ICE, fade(t, X.at("how many"), 0.4), bold=True)
        return
    if t < tm - 0.3:
        title_card(cv, "...but the big models show the same shape", t, tb_, size=46)
        return
    title_card(cv, "8 climate models, one big dose of fresh water", t, tm - 0.3, size=40, y=150)
    toff = X.at("switched off")
    trec = X.at("Half of them recovered")
    for i in range(8):
        x = 300 + i * 190
        level = 1.0
        if t > tm:
            level = lerp(1.0, 0.25, ease_out(prog(t, tm + 0.5, 1.5)))
        if t > trec and i % 2 == 0:
            level = lerp(0.25, 0.9, ease_out(prog(t, trec, 1.2)))
        col = ORANGE if (t > trec and i % 2 == 0) else (CYAN if t > tm + 1 else ORANGE)
        rrect(cv, x - 50, 760 - 380 * level, 100, 380 * level, 10, col, 0.85)
        text(cv, f"model {i + 1}", x, 810, 22, MUTED, 1)
    text(cv, "fresh water switched off", W / 2, 900, 30, ICE, fade(t, toff))
    text(cv, "4 recovered  ·  4 stayed weak", W / 2, 960, 40, WHITE, fade(t, X.at("other half")), bold=True)
    source_card(cv, "Jackson et al. 2023, Geosci. Model Dev. (NAHosMIP)", t, tm)


def s_sliders(cv, t, d, X):
    bg(cv)
    title_card(cv, "EXPERIMENT 2", t, 0, size=40, y=130, color=MUTED)
    title_card(cv, "5,000 runs, uncertain physics", t, 0.3, size=54, y=190)
    labels = [("How hard the air cools the north", "air cools"), ("How much cooling makes water heavier", "cooling makes"),
              ("How fast salt differences even out", "salt differences")]
    for i, (lab, key) in enumerate(labels):
        y = 400 + i * 170
        al = max(0.25 * fade(t, 0.8), fade(t, X.at(key)))
        text(cv, lab, 360, y, 32, WHITE, al, align="left")
        cv.drawLine(360, y + 50, 1560, y + 50, paint(DIM, al, 6))
        pos = 0.5 + 0.35 * math.sin(t * (1.7 + i * 0.6) + i)
        cv.drawLine(360 + 1200 * 0.15, y + 50, 360 + 1200 * 0.85, y + 50, paint(ORANGE, al * 0.5, 6))
        cv.drawCircle(360 + 1200 * pos, y + 50, 16, paint(ORANGE, al))


def ens_tr():
    td = ENS["trace_dial"]; m = td <= 2.4
    return ENS["traces"][m], td[m]


def ens_axes():
    return Axes(260, 220, 1400, 620, (0.0, 2.4), (-1.05, 1.05))


def s_cloud(cv, t, d, X):
    bg(cv)
    ax = ens_axes()
    ax.draw(cv, 1, xlabel="freshwater dial  →", ylabel="flow (share of start)", xticks=(0, 0.5, 1.0, 1.5, 2.0),
            yticks=(-1.0, -0.5, 0, 0.5, 1.0), zero=True, fmt=lambda v: f"{v:g}")
    tr, td = ens_tr()
    ns = tr.shape[1]
    f = prog(t, 0.6, d - 1.0)
    n = int(ns * (f ** 1.6))
    for k in range(n):
        polyline(cv, ax.pts(td, tr[:, k]), ORANGE, 2, 0.16)
    runs = int(5000 * (f ** 1.6))
    counter_label(cv, f"RUN {max(1, runs):,} / 5,000", t, 0.4)


def s_hist(cv, t, d, X):
    bg(cv)
    tip = ENS["tip"]
    ax = Axes(260, 220, 1400, 560, (0.0, 2.4), (0, 1))
    bins = np.linspace(0.5, 2.4, 39)
    h, _ = np.histogram(tip, bins)
    hmax = h.max()
    f = ease_out(prog(t, 0.2, 2.5))
    for i in range(len(h)):
        x0, _ = ax.xy(bins[i], 0); x1, _ = ax.xy(bins[i + 1], 0)
        hh = ax.h * 0.9 * h[i] / hmax * clamp(f * 1.4 - i / len(h) * 0.4)
        rrect(cv, x0 + 2, ax.y0 + ax.h - hh, x1 - x0 - 4, hh, 3, ORANGE, 0.85)
    ax.draw(cv, 1, xlabel="dial value where the current broke", xticks=(0.5, 1.0, 1.5, 2.0), fmt=lambda v: f"{v:g}")
    p25, p75 = np.percentile(tip, [25, 75])
    xa, _ = ax.xy(p25, 0); xb, _ = ax.xy(p75, 0)
    al = fade(t, X.at("middle half"))
    rrect(cv, xa, ax.y0, xb - xa, ax.h, 0, ICE, 0.12 * al)
    text(cv, "middle half: 1.1 – 1.5", (xa + xb) / 2, ax.y0 - 20, 34, ICE, al, bold=True)
    xb0, _ = ax.xy(TIP, 0)
    cv.drawLine(xb0, ax.y0, xb0, ax.y0 + ax.h, paint(WHITE, 0.6 * fade(t, X.at("my first run")), 2))
    text(cv, "my first run", xb0, ax.y0 + ax.h + 120, 24, WHITE, fade(t, X.at("my first run")))
    for key, val, lab in [("earliest", tip.min(), "≈ half"), ("latest", tip.max(), "≈ twice")]:
        x, _ = ax.xy(val, 0)
        text(cv, lab, x, ax.y0 + ax.h - 40, 30, WHITE, fade(t, X.at(key)), bold=True)
    title_card(cv, "Where the cliff came, 5,000 runs", t, 0.1, size=40, y=140)


def s_same_shape(cv, t, d, X):
    bg(cv)
    tcal = X.at("no calendar")
    if t < tcal - 0.2:
        ax = ens_axes()
        ax.draw(cv, 1, xlabel="freshwater dial  →", ylabel="flow (share of start)", xticks=(0, 0.5, 1.0, 1.5, 2.0),
                yticks=(-1.0, -0.5, 0, 0.5, 1.0), zero=True, fmt=lambda v: f"{v:g}")
        tr, td = ens_tr()
        for j, k in enumerate(range(0, tr.shape[1], 10)):
            al = fade(t, 0.2 + j * 0.08, 0.3)
            polyline(cv, ax.pts(td, tr[:, k]), ORANGE if j % 2 else ICE, 3, 0.7 * al)
        title_card(cv, "Same shape. Different place.", t, X.at("same shape"), size=48, y=150)
    else:
        al = fade(t, tcal - 0.2)
        rrect(cv, W / 2 - 220, 300, 440, 420, 24, BG2, al)
        rrect(cv, W / 2 - 220, 300, 440, 90, 24, RED, 0.85 * al)
        for i in range(5):
            for j in range(7):
                cv.drawCircle(W / 2 - 170 + j * 57, 440 + i * 56, 6, paint(DIM, al))
        text(cv, "?", W / 2, 640, 200, WHITE, al, bold=True)
        text(cv, "two boxes, no calendar", W / 2, 800, 34, MUTED, fade(t, X.at("It has two boxes")))


TL = Axes(200, 500, 1520, 10, (2020, 2310), (0, 1))


def draw_timeline(cv, a=1.0, upto=2310):
    x0, y = TL.xy(2020, 0); x1, _ = TL.xy(upto, 0)
    cv.drawLine(x0, y, x1, y, paint(MUTED, a, 3))
    for yr in (2025, 2050, 2075, 2100, 2150, 2200, 2250, 2300):
        if yr <= upto:
            x, _ = TL.xy(yr, 0)
            cv.drawLine(x, y - 10, x, y + 10, paint(MUTED, a, 2))
            text(cv, str(yr), x, y + 50, 24, MUTED, a)


def s_experts_intro(cv, t, d, X):
    bg(cv)
    up = lerp(2020, 2310, ease_in_out(prog(t, 0.3, 2.0)))
    draw_timeline(cv, 1, up)
    title_card(cv, "When? The researchers disagree.", t, 0.1, size=48, y=240)


def s_ditlevsen(cv, t, d, X):
    bg(cv); draw_timeline(cv)
    f = ease_out(prog(t, X.at("between 2025"), 1.2))
    xa, y = TL.xy(2025, 0); xb, _ = TL.xy(2095, 0)
    rrect(cv, xa, y - 70, (xb - xa) * f, 40, 10, ORANGE, 0.75)
    xm, _ = TL.xy(2057, 0)
    glow_dot(cv, xm, y - 50, 9, ORANGE, fade(t, X.at("middle of the century")))
    text(cv, "collapse 2025–2095 (95% range)", (xa + xb) / 2, y - 100, 30, ORANGE, f, bold=True)
    title_card(cv, "Ditlevsen & Ditlevsen 2023", t, 0, size=46, y=240)
    text(cv, "sea temperatures since 1870", W / 2, 300, 30, MUTED, fade(t, X.at("1870")))
    source_card(cv, "Ditlevsen & Ditlevsen 2023, Nature Communications", t, 0.3)


def s_vanwesten(cv, t, d, X):
    bg(cv); draw_timeline(cv)
    xa, y = TL.xy(2025, 0); xb, _ = TL.xy(2095, 0)
    rrect(cv, xa, y - 70, xb - xa, 40, 10, ORANGE, 0.3)
    title_card(cv, "van Westen et al. 2024", t, 0, size=46, y=240)
    text(cv, "physics-based warning sign: on course to tip", W / 2, 300, 30, MUTED, fade(t, X.at("on course")))
    t63 = X.at("2063")
    x, _ = TL.xy(2063, 0)
    al = fade(t, t63)
    cv.drawLine(x, y - 10, x, y + 120, paint(ICE, al, 4))
    text(cv, "onset as early as 2063", x, y + 160, 30, ICE, al, bold=True)
    text(cv, "(medium emissions, 2025 follow-up)", x, y + 198, 24, MUTED, al)
    source_card(cv, "van Westen et al. 2024, Sci. Adv.; 2025, JGR Oceans", t, 0.3)


def s_baker(cv, t, d, X):
    bg(cv)
    title_card(cv, "Baker et al. 2025 (Met Office)", t, 0, size=46, y=190)
    tw = X.at("weakened in all")
    for i in range(34):
        x = 330 + (i % 17) * 74
        y = 380 + (i // 17) * 200
        lvl = 1 - 0.55 * ease_out(prog(t, tw - 0.5, 1.5))
        rrect(cv, x - 24, y + 140 - 140 * lvl, 48, 140 * lvl, 8, ORANGE, 0.8 * fade(t, 0.5 + i * 0.03, 0.2))
    text(cv, "34 models  ·  all weakened  ·  0 collapsed", W / 2, 860, 40, WHITE, fade(t, X.at("collapsed in none")), bold=True)
    text(cv, "kept going by Southern Ocean winds", W / 2, 920, 30, ICE, fade(t, X.at("Southern Ocean")))
    source_card(cv, "Baker et al. 2025, Nature", t, 0.3)


def s_drijfhout(cv, t, d, X):
    bg(cv); draw_timeline(cv)
    title_card(cv, "Drijfhout et al. 2025", t, 0, size=46, y=240)
    t70 = X.at("seventy percent")
    f = ease_out(prog(t, t70 - 0.3, 1.2))
    for i in range(10):
        on = i < 7 and f * 10 > i
        cx_ = W / 2 - 405 + i * 90
        rrect(cv, cx_ - 30, 680, 60, 100, 12, CYAN if on else DIM, 0.9 if on else 0.6)
    text(cv, "7 in 10 high-emission runs: northern shutdown by 2300", W / 2, 850, 32, WHITE, f, bold=True)
    x, y = TL.xy(2300, 0)
    glow_dot(cv, x, y, 9, CYAN, fade(t, X.at("2300")))
    source_card(cv, "Drijfhout et al. 2025, Environ. Res. Lett. (corrigendum)", t, 0.3)


TABLE = [("Ditlevsen & Ditlevsen 2023", "collapse 2025–2095", "sea-temperature warning signs"),
         ("van Westen et al. 2024–25", "on course to tip; from ~2063", "climate model + physics indicator"),
         ("Baker et al. 2025", "weakens, no collapse", "34 climate models"),
         ("Drijfhout et al. 2025", "70% shut down by 2300 (high em.)", "models run past 2100"),
         ("IPCC AR6 (2021)", "very likely weakens; no abrupt collapse before 2100 (medium conf.)", "assessment")]


def s_table(cv, t, d, X):
    bg(cv)
    text(cv, "STUDY", 140, 220, 24, MUTED, 1, bold=True, align="left", letter=2)
    text(cv, "ESTIMATE", 720, 220, 24, MUTED, 1, bold=True, align="left", letter=2)
    for i, (a_, b_, c_) in enumerate(TABLE):
        y = 310 + i * 120
        al = fade(t, 0.1 + i * 0.35 + (0.6 if i == 4 else 0))
        rrect(cv, 110, y - 55, 1700, 100, 14, BG2, 0.9 * al)
        hl = (i == 4) * fade(t, 0.2)
        text(cv, a_, 140, y + 8, 30, WHITE, al, bold=True, align="left")
        text(cv, b_, 720, y + 8, 28, ORANGE if i == 4 else ICE, al, align="left")
        text(cv, c_, 1780, y + 8, 22, MUTED, al * 0.9, align="right")
    source_card(cv, "IPCC AR6 WG1, ch. 4 & 9", t, 0.3)


def s_rightnow(cv, t, d, X):
    bg(cv)
    tt = X.at("heat leaving the ocean")
    slide = ease_in_out(prog(t, tt - 0.8, 1.0))
    ox = lerp(310, 0, slide)  # chart sits centred until the second study comes in
    ax = Axes(300 + ox, 260, 700, 520, (0, 2), (0, 20))
    ax.draw(cv, 1, ylabel="Sv", yticks=(0, 5, 10, 15, 20), fmt=lambda v: f"{v:g}")
    for i, (lab, lo, hi, key) in enumerate([("2004–08", 18, 19, "first years"), ("2011–20", 15, 17, "2010s")]):
        f = ease_out(prog(t, X.at(key) - 0.3, 1.0))
        x, _ = ax.xy(0.5 + i, 0)
        _, ylo = ax.xy(0, lo); _, yhi = ax.xy(0, hi)
        y0 = ax.y0 + ax.h
        rrect(cv, x - 80, y0 - (y0 - yhi) * f, 160, (y0 - yhi) * f, 8, ORANGE if i == 0 else RED, 0.35)
        rrect(cv, x - 80, yhi, 160, ylo - yhi, 6, ORANGE if i == 0 else RED, 0.95 * f)
        text(cv, f"{lo}–{hi} Sv", x, yhi - 20, 30, WHITE, f, bold=True)
        text(cv, lab, x, y0 + 40, 26, MUTED, f)
    text(cv, "RAPID, measured at 26.5° N", 650 + ox, 220, 30, WHITE, 1, bold=True)
    al = fade(t, tt - 0.2)
    if al > 0:
        rrect(cv, 1130, 300, 640, 420, 24, BG2, 0.95 * al)
        text(cv, "Terhaar et al. 2025", 1450, 380, 34, WHITE, al, bold=True)
        text(cv, "heat leaving the ocean, 1963–2017", 1450, 430, 26, MUTED, al)
        text(cv, "no decline", 1450, 560, 72, ICE, fade(t, tt + 0.6), bold=True)
        text(cv, "in the overturning since the 1960s", 1450, 620, 26, ICE, fade(t, tt + 0.6))
    source_card(cv, "Johns et al. 2023; Terhaar et al. 2025, Nat. Commun.", t, 0.3)
    tw_ = X.at("Twenty years")
    title_card(cv, "20 years of direct data is a short record", t, tw_, size=36, y=900, color=WHITE)
def s_verdict(cv, t, d, X):
    bg(cv)
    title_card(cv, "Where the science stands", t, 0.0, size=40, y=150, color=MUTED)
    title_card(cv, "Weakening: likely", t, X.at("Weakening is likely"), size=58, y=260, color=ORANGE)
    al = fade(t, X.at("possible"))
    text(cv, "Collapse this century: disputed", W / 2, 400, 50, WHITE, al, bold=True)
    tr = X.at("run from likely")
    a2 = fade(t, tr - 0.3)
    cv.drawLine(360, 620, 1560, 620, paint(MUTED, a2, 4))
    text(cv, "very unlikely", 360, 680, 28, MUTED, a2)
    text(cv, "likely", 1560, 680, 28, MUTED, a2)
    for i, (lab, pos) in enumerate([("Baker 2025", 0.08), ("IPCC", 0.3), ("van Westen", 0.78), ("Ditlevsen", 0.9)]):
        x = 360 + 1200 * pos
        al3 = fade(t, tr + (3 - i) * 0.3)
        glow_dot(cv, x, 620, 9, ORANGE if pos > 0.5 else ICE, al3)
        text(cv, lab, x, 580 - (i % 2) * 36, 24, WHITE, al3, bold=True)


EU = MapView(8, 53, 46)
CITIES = {"London": (-0.13, 51.5), "Edinburgh": (-3.19, 55.95), "Oslo": (10.75, 59.91), "Paris": (2.35, 48.86),
          "Berlin": (13.4, 52.52), "Dublin": (-6.26, 53.35), "Copenhagen": (12.57, 55.68), "Amsterdam": (4.9, 52.37)}


def s_whatchanges(cv, t, d, X):
    bg(cv)
    draw_map(cv, EU, fade(t, 0, 0.3))
    for i, (n, (lo, la)) in enumerate(CITIES.items()):
        city(cv, EU, lo, la, "", t, 0.3 + i * 0.15, ICE)
    rrect(cv, 0, 70, W, 140, 0, BG, 0.8 * fade(t, 0.2))
    title_card(cv, "What changes where you live?", t, 0.2, size=52, y=150)


SCEN = "Scenario: van Westen & Baatsen 2025, GRL · +2°C world, collapsed AMOC, after centuries"


def s_scenario(cv, t, d, X):
    bg(cv)
    zoom = MapView.blend(EU, MapView(2, 54, 30), prog(t, 0, d))
    draw_map(cv, zoom, 0.45, tint=CYAN, tint_a=0.5 * prog(t, X.at("current collapsed") - 0.5, 4.0))
    al = fade(t, X.at("one published study"))
    rrect(cv, 260, 330, 1400, 360, 26, BG2, 0.92 * al)
    text(cv, "van Westen & Baatsen 2025", W / 2, 430, 56, WHITE, al, bold=True)
    text(cv, "Geophysical Research Letters", W / 2, 490, 30, MUTED, al)
    text(cv, "+2°C world  ·  current collapsed  ·  climate settled for centuries", W / 2, 570, 30, ICE, fade(t, X.at("two degrees")))
    text(cv, "pushed hard with fresh water", W / 2, 625, 28, MUTED, fade(t, X.at("push their model")))
    title_card(cv, "SCENARIO, NOT A FORECAST", t, X.at("scenario, not a forecast"), size=44, y=820, color=ORANGE)
    text(cv, "My two boxes have no cities.", W / 2, 220, 40, MUTED, fade(t, 0.2) * (1 - fade(t, X.at("one published study"))))


def region_frame(cv, t, d, X, view0, view1, n, cool=0.4):
    v = MapView.blend(view0, view1, prog(t, 0, 1.6))
    draw_map(cv, v, tint=CYAN, tint_a=cool)
    source_card(cv, SCEN, t, 0.0)
    counter_label(cv, f"REGION {n} OF 5", t, 0.1)
    return v


def s_region1(cv, t, d, X):
    bg(cv)
    v = region_frame(cv, t, d, X, EU, MapView(-3, 54, 16), 1)
    city(cv, v, -0.13, 51.5, "London", t, 0.6, label_side="left")
    city(cv, v, -3.19, 55.95, "Edinburgh", t, X.at("Edinburgh"))
    badge(cv, "1.9°C", "London, average winter", 1620, 330, ICE, t, X.at("one point nine"), 100)
    badge(cv, "−19°C", "London, once a decade", 1620, 610, CYAN, t, X.at("minus nineteen"), 100)
    badge(cv, "−30°C", "Edinburgh, once a decade", 1620, 890, CYAN, t, X.at("minus thirty"), 100)


def s_region2(cv, t, d, X):
    bg(cv)
    ts_ = X.at("sea ice")
    v1_ = MapView(10, 61, 30)
    if t < ts_ - 0.5:
        v = region_frame(cv, t, d, X, MapView(-3, 54, 16), v1_, 2, cool=0.45)
    else:  # widen so Britain is in frame for the sea-ice line
        v = region_frame(cv, 99, d, X, MapView.blend(v1_, MapView(2, 59, 40), prog(t, ts_ - 0.5, 1.6)),
                         MapView.blend(v1_, MapView(2, 59, 40), prog(t, ts_ - 0.5, 1.6)), 2, cool=0.45)
    city(cv, v, 10.75, 59.91, "Oslo", t, 0.6)
    badge(cv, "−16.5°C", "Oslo, average winter", 1450, 380, ICE, t, X.at("minus sixteen"), 96, a=1 - fade(t, ts_ - 0.6, 0.5))
    badge(cv, "−48°C", "Oslo, once a decade", 1450, 680, CYAN, t, X.at("forty-eight"), 96, a=1 - fade(t, ts_ - 0.6, 0.5))
    ts = X.at("sea ice")
    f = ease_out(prog(t, ts, 2.0))
    if f > 0:
        for lo, la in [(4.5, 60), (5, 62), (7, 63.5), (10, 65), (13, 67.5), (16, 69), (-1.5, 57), (-2, 55), (1.6, 52.8), (-5.5, 58.5)]:
            x, y = v.xy(lo, la)
            cv.drawCircle(x, y, 38 * f, paint(WHITE, 0.25 * f, blur=14))
        text(cv, "sea ice on the coast in February", W / 2, 140, 34, WHITE, f, bold=True)


def s_region3(cv, t, d, X):
    bg(cv)
    v = region_frame(cv, t, d, X, MapView(2, 59, 40), MapView(4, 49, 26), 3, cool=0.35)
    city(cv, v, 2.35, 48.86, "Paris", t, 1.8)
    badge(cv, "−18°C", "Paris, once a decade", 1420, 560, CYAN, t, X.at("minus eighteen"), 110)


def s_plus4(cv, t, d, X):
    bg(cv)
    tw = X.at("four degrees")
    f = fade(t, tw, 1.2)
    v = MapView.blend(MapView(4, 49, 26), EU, prog(t, 0, 2.4))
    draw_map(cv, v, tint=CYAN if f < 0.5 else ORANGE, tint_a=0.4 * abs(1 - 2 * f) + 0.05)
    rrect(cv, W / 2 - 400, 80, 800, 150, 22, BG, 0.78 * fade(t, 0.2))
    text(cv, "Same study, +4°C world", W / 2, 140, 44, WHITE, fade(t, 0.2), bold=True)
    text(cv, "collapse, but no big cooling", W / 2, 200, 34, ORANGE, fade(t, X.at("warming wins")))
    rrect(cv, W / 2 - 160, 820, 320, 70, 35, DIM, 1)
    rrect(cv, W / 2 - 160 + 160 * f, 820, 160, 70, 35, ORANGE if f > 0.5 else CYAN, 1)
    text(cv, "+2°C", W / 2 - 80, 866, 28, WHITE, 1, bold=True)
    text(cv, "+4°C", W / 2 + 80, 866, 28, WHITE, 1, bold=True)
    source_card(cv, SCEN if t < tw + 0.6 else SCEN.replace("+2°C world", "+4°C world"), t, 0.0)


def s_region4(cv, t, d, X):
    bg(cv)
    v = MapView.blend(EU, MapView(-72, 41.5, 16), prog(t, 0, 2.4))
    draw_map(cv, v)
    counter_label(cv, "REGION 4 OF 5", t, 0.1)
    city(cv, v, -74.0, 40.71, "New York", t, 2.0)
    city(cv, v, -71.06, 42.36, "Boston", t, 2.2)
    tm = X.at("hundred and twenty-eight")
    f = ease_out(prog(t, tm - 0.8, 2.0))
    ga = fade(t, 2.4, 0.5)
    if ga <= 0:
        return
    cv.saveLayerAlpha(None, int(255 * ga))
    text(cv, "sea level, mm", 1545, 230, 24, MUTED, 1)
    rrect(cv, 1500, 300, 90, 600, 10, BG2, 1)
    rrect(cv, 1500, 900 - 560 * f, 90, 560 * f, 10, CYAN, 0.85)
    for k in range(0, 140, 20):
        y = 900 - 560 * k / 128
        if k <= 128:
            cv.drawLine(1590, y, 1610, y, paint(MUTED, 1, 2))
            text(cv, f"{k}", 1625, y + 8, 22, MUTED, 1, align="left")
    text(cv, f"+{int(128 * f)} mm", 1545, 280, 44, WHITE, f, bold=True)
    text(cv, "in 2 years (2009–10)", 1545, 960, 26, MUTED, f)
    text(cv, "current dipped ≈ 30%", 560, 180, 36, WHITE, fade(t, X.at("thirty percent")), bold=True)
    source_card(cv, "Goddard et al. 2015, Nature Communications", t, X.at("2009"))
    cv.restore()


def s_region5(cv, t, d, X):
    bg(cv)
    t29 = X.at("twenty-nine")
    t19 = X.at("nineteen")
    ti = min(t29 + 1.2, t19 - 2.0)  # start the move to India after -29% has been read
    va, vi = MapView(0, 12, 50), MapView(80, 21, 45)
    if t < ti:
        v = MapView.blend(MapView(-72, 41.5, 16), va, prog(t, 0, 2.2))
    else:
        v = MapView.blend(va, vi, prog(t, ti, 1.4))
    draw_map(cv, v)
    counter_label(cv, "REGION 5 OF 5", t, 0.1)
    india = t >= ti + 1.0
    lab, val, tk = ("Indian summer monsoon rain", 19, t19) if india else ("West African monsoon rain", 29, t29)
    ba = fade(t, 2.0, 0.4) * (1 - fade(t, ti + 0.5, 0.3)) if not india else fade(t, ti + 1.0, 0.3)
    if ba > 0:
        f = ease_out(prog(t, tk - 0.3, 1.0))
        rrect(cv, 1380, 300, 140, 560, 14, CYAN, 0.25 * ba)
        rrect(cv, 1380, 300 + 560 * val / 100 * f, 140, 560 * (1 - val / 100 * f), 14, CYAN, 0.9 * ba)
        text(cv, f"−{val}%", 1450, 270, 56, WHITE, f * ba, bold=True)
        text(cv, lab, 1450, 920, 28, WHITE, ba)
    source_card(cv, "Ben-Yami et al. 2024, Earth's Future (multi-model mean)", t, 0.4)
def s_back_runs(cv, t, d, X):
    bg(cv)
    ax = ens_axes()
    tr, td = ens_tr()
    for k in range(tr.shape[1]):
        polyline(cv, ax.pts(td, tr[:, k]), ORANGE, 2, 0.12 * fade(t, 0) * (1 - prog(t, d - 0.9, 0.7)))
    title_card(cv, "something I didn't go looking for", t, X.at("didn't go looking"), size=42, y=150, color=MUTED)
    gauge(cv, 17.0, a=fade(t, 0.5))


def s_replay(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax)
    dial = lerp(0, TIP * 0.985, ease_in_out(prog(t, 0.2, d - 0.6)))
    m = UP_D <= dial
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 6, glow=True)
    title_card(cv, "Nothing here says: cliff ahead", t, X.at("Nothing in that number"), size=44, y=150)
    gauge(cv, sv_at_dial_up(dial))


def bowl(cv, cx, cy, depth, ball_off, a=1.0, col=ORANGE):
    p = skia.Path()
    for i in range(61):
        x = -220 + i * 440 / 60
        y = depth * (x / 220) ** 2
        (p.moveTo if i == 0 else p.lineTo)(cx + x, cy - y)
    cv.drawPath(p, paint(WHITE, 0.8 * a, 4))
    bx = ball_off * 220
    by = depth * (ball_off) ** 2
    cv.drawCircle(cx + bx, cy - by - 22, 20, paint(col, a))


def s_nudge(cv, t, d, X):
    bg(cv)
    tn = X.at("small shove")
    tF, tN = X.at("Far from the cliff"), X.at("Right before the cliff")
    tf, df = NUD["t_far"], NUD["d_far"]
    tnr, dn = NUD["t_near"], NUD["d_near"]
    def val(tt, dd, t0):
        if t < t0:
            return 0.0
        i = min(len(tt) - 1, np.searchsorted(tt, (t - t0) * 3.0))  # model time units per second of video
        return dd[i] / (abs(dd).max() + 1e-12)
    vf = val(tf, df, tF)
    vn = val(tnr, dn, tN)
    for cx_, t0, tt, dd in [(W * 0.28, tF, tf, df), (W * 0.72, tN, tnr, dn)]:
        if t > t0:  # stopwatch under each bowl: time for the nudge to fade to 1/e (the model's recovery time)
            big = np.nonzero(np.abs(dd) >= np.exp(-1) * np.abs(dd).max())[0]
            settle = float(tt[big[-1]])
            el = min((t - t0) * 3.0, settle)
            done = (t - t0) * 3.0 >= settle
            text(cv, f"{el:.2f}", cx_, 760, 40, WHITE if done else MUTED, fade(t, t0), bold=True)
            text(cv, "fade time (model units)", cx_, 800, 22, MUTED, fade(t, t0))
    text(cv, "far from the cliff", W * 0.28, 260, 36, WHITE, fade(t, X.at("Far from the cliff")), bold=True)
    text(cv, "right before the cliff", W * 0.72, 260, 36, WHITE, fade(t, X.at("Right before the cliff")), bold=True)
    bowl(cv, W * 0.28, 640, 260, 0.9 * vf, 1.0)
    bowl(cv, W * 0.72, 640, 60, 0.9 * vn, 1.0, RED)
    title_card(cv, "≈ 9× slower to settle", t, X.at("nine times longer"), size=56, y=900, color=ICE)
    text(cv, "a nudge, then a stopwatch", W / 2, 150, 30, MUTED, fade(t, tn))


def _recovery_curve():
    sys.path.insert(0, os.path.join(ROOT, "model"))
    import stommel as stm
    q, e = V["q_curve"], V["e_curve"]
    m = (q >= 0.3925) & (e >= 0) & (e <= 0.99 * TIP)  # strong branch up to 99% of the way to the fold
    qs, es = q[m], e[m]
    o = np.argsort(es)
    rt = np.array([stm.recovery_time(float(x)) for x in qs[o]])
    return es[o] / TIP, rt


def glow_rect(cv, x, y, w, h, r, color, a, blur):
    cv.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, paint(color, a, blur=blur))


RC_F, RC_T = _recovery_curve()


def s_csd(cv, t, d, X):
    bg(cv)
    title_card(cv, "The warning is in the recovery time", t, 0.1, size=44, y=140)
    ax = Axes(560, 230, 800, 420, (0, 1.0), (0, float(RC_T.max()) * 1.1))
    gone = fade(t, X.at("One catch"), 0.5)
    ca = fade(t, 0.3) * (1 - 0.6 * gone)
    ax.draw(cv, ca, xlabel="how close to the cliff  →", ylabel="time to settle", xticks=(0, 0.5, 1.0),
            fmt=lambda v: {0: "far", 0.5: "", 1.0: "cliff"}.get(v, ""))
    polyline(cv, ax.pts(RC_F, RC_T), ORANGE, 6, ca, upto=ease_in_out(prog(t, 0.6, 3.0)), glow=True)
    title_card(cv, "CRITICAL SLOWING DOWN", t, X.at("critical slowing down"), size=64, y=790, color=ORANGE)
    al = gone
    text(cv, "...but a system can slow down for other reasons too", W / 2, 860, 34, ICE, al)
    tw = X.at("University of Wisconsin")
    source_card(cv, "Ditlevsen & Ditlevsen 2023" if t < tw else "Zimmerman et al. 2025, Geophys. Res. Lett.", t, X.at("Ditlevsens"))
    title_card(cv, "Even the warning sign comes with a warning.", t, X.at("even the warning sign"), size=40, y=935, color=WHITE)


def s_lesson(cv, t, d, X):
    bg(cv)
    ax = exp1_axes()
    draw_exp1_frame(cv, ax, 0.7)
    f = ease_in_out(prog(t, 0.2, d * 0.6))
    polyline(cv, ax.pts(DN_D, DN_S), CYAN, 6, upto=ease_in_out(prog(t, d * 0.45, d * 0.5)), glow=True)
    polyline(cv, ax.pts(UP_D, UP_S), ORANGE, 6, upto=f, glow=True)
    title_card(cv, "Fine, until it isn't.", t, X.at("look fine"), size=48, y=150)


def s_github(cv, t, d, X):
    bg(cv)
    al = fade(t, 0.1)
    rrect(cv, 360, 220, 1200, 640, 24, BG2, al)
    rrect(cv, 360, 220, 1200, 80, 24, DIM, al)
    text(cv, "amoc-stommel-model", 410, 272, 32, WHITE, al, bold=True, align="left")
    files = ["model/stommel.py", "model/test_stommel.py", "model/run_experiments.py", "build/model/results.json", "README.md"]
    for i, fn in enumerate(files):
        text(cv, fn, 420, 380 + i * 80, 30, ICE if fn.endswith(".py") else WHITE, fade(t, 0.3 + i * 0.15), align="left")
    title_card(cv, "Check my work.", t, X.at("Check my work"), size=64, y=990, color=ORANGE)


def s_comment(cv, t, d, X):
    bg(cv)
    v = MapView(0, 25, 300)
    draw_map(cv, v, 0.9, borders=False)
    rng = np.random.default_rng(7)
    pts = [(-0.1, 51.5), (13.4, 52.5), (-74, 40.7), (-118, 34), (151, -33.9), (77, 28.6), (139.7, 35.7), (-46.6, -23.5), (2.35, 48.9), (-79.4, 43.7), (18.4, -33.9), (37.6, 55.8)]
    for i, (lo, la) in enumerate(pts):
        city(cv, v, lo, la, "", t, 0.3 + i * 0.25, ORANGE)
    title_card(cv, "Where are you watching from?", t, 0.2, size=56, y=150)


def s_next(cv, t, d, X):
    bg(cv)
    rng = np.random.default_rng(3)
    # procedural road grid
    for i in range(14):
        y = 140 + i * 62
        cv.drawLine(0, y, W, y + rng.uniform(-30, 30), paint(DIM, 1, 3))
    for j in range(22):
        x = 60 + j * 86
        cv.drawLine(x, 100, x + rng.uniform(-40, 40), H - 100, paint(DIM, 1, 3))
    n = 700
    sx = rng.uniform(0, W, n); sy = rng.uniform(150, H - 150, n)
    tx = np.where(sx < W / 2, -50, W + 50)
    k = ease_in(prog(t, 0.5, d)) * 0.5
    jam = 1 - 0.6 * prog(t, d * 0.4, d)
    x = sx + (tx - sx) * k * jam
    for i in range(n):
        cv.drawCircle(x[i], sy[i], 3.5, paint(ORANGE if (i % 3) else ICE, 0.9))
    title_card(cv, "NEXT: evacuating a real city", t, 0.2, size=54, y=H / 2, color=WHITE)


def s_signoff(cv, t, d, X):
    bg(cv)
    title_card(cv, "I run the numbers,", t, 0.1, size=64, y=H / 2 - 30)
    title_card(cv, "so you don't have to.", t, 0.7, size=64, y=H / 2 + 60, color=ORANGE)
    if t > d - 0.6:
        rrect(cv, 0, 0, W, H, 0, "#000000", prog(t, d - 0.6, 0.6))


# ---------------------------------------------------------------- timeline (anchor phrase -> scene)
TIMELINE = [
    ("I built the ocean current", s_hook_model),
    ("For a long time, almost", s_hook_collapse),
    ("And the part I keep", s_hook_hyst),
    ("So if this happens", s_hook_cloud),
    ("Start with a map", s_paradox_map),
    ("In January, London", s_paradox_temps),
    ("Part of the reason", s_current),
    ("Scientists call it", s_acronym),
    ("People usually describe", s_drain),
    ("To be fair", s_caveat),
    ("So how big is this thing", s_rapid),
    ("That's roughly eighty", s_scale),
    ("Seventeen. Hold on", s_gauge_intro),
    ("Now, I can't simulate", s_two_box),
    ("There's a catch", s_salt_loop),
    ("Two boxes and one loop", s_two_states),
    ("Before I trust my code", s_theory),
    ("So I swept", s_validation),
    ("Experiment one", s_exp1_intro),
    ("The dial goes up", s_exp1_slide),
    ("At one point two", s_cliff),
    ("What happened was the salt loop", s_why),
    ("Fine, I thought", s_undo),
    ("So I did", s_return),
    ("That's called hysteresis", s_hysteresis),
    ("Now, a fair objection", s_nahosmip),
    ("One run is one guess", s_sliders),
    ("So I gave each", s_cloud),
    ("The cliff moved a lot", s_hist),
    ("Here's the part that matters", s_same_shape),
    ("For dates, you need", s_experts_intro),
    ("In 2023, Peter", s_ditlevsen),
    ("In 2024", s_vanwesten),
    ("Also in 2025", s_baker),
    ("team ran models past", s_drijfhout),
    ("The IPCC says", s_table),
    ("And right now", s_rightnow),
    ("So here's where the science", s_verdict),
    ("So say it happens", s_whatchanges),
    ("My two boxes can't answer", s_scenario),
    ("Region one", s_region1),
    ("Region two", s_region2),
    ("Region three", s_region3),
    ("One detail from that study", s_plus4),
    ("Region four", s_region4),
    ("Region five", s_region5),
    ("Now back to my five thousand", s_back_runs, 1.5),
    ("Remember the slide", s_replay),
    ("So I tried something else", s_nudge),
    ("The warning isn't in", s_csd),
    ("Here's what I take", s_lesson),
    ("The model, the five thousand runs", s_github),
    ("Tell me where", s_comment),
    ("Next time, I give", s_next),
    ("I run the numbers", s_signoff),
]
