"""Small 2D motion-graphics engine on skia. Deterministic: every frame is f(t)."""
from __future__ import annotations

import math
import os

import numpy as np
import shapefile
import skia

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1920, 1080
FPS = 30

# ---------------------------------------------------------------- palette
def C(hexs, a=1.0):
    hexs = hexs.lstrip("#")
    r, g, b = int(hexs[0:2], 16), int(hexs[2:4], 16), int(hexs[4:6], 16)
    return skia.Color(r, g, b, int(max(0, min(1, a)) * 255))

BG = "#060A16"
BG2 = "#0C1326"
ORANGE = "#FF7A2F"
RED = "#FF4A3D"
CYAN = "#3FD4FF"
ICE = "#A9ECFF"
WHITE = "#F2F5FA"
MUTED = "#7D8BA8"
DIM = "#2A3552"
LAND = "#18223B"
LAND_EDGE = "#33415F"

# ---------------------------------------------------------------- fonts
FONT_DIR = os.path.join(ROOT, "assets", "fonts", "inter", "extras", "ttf")
TF_REG = skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, "Inter-Regular.ttf"))
TF_BOLD = skia.Typeface.MakeFromFile(os.path.join(FONT_DIR, "Inter-Bold.ttf"))
_font_cache = {}


def font(size, bold=False):
    k = (round(size, 1), bold)
    if k not in _font_cache:
        f = skia.Font(TF_BOLD if bold else TF_REG, size)
        f.setSubpixel(True)
        f.setEdging(skia.Font.Edging.kAntiAlias)
        _font_cache[k] = f
    return _font_cache[k]


# ---------------------------------------------------------------- easing / helpers
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def ease_in_out(t):
    t = clamp(t)
    return 3 * t * t - 2 * t * t * t


def ease_in(t):
    t = clamp(t)
    return t ** 3


def prog(t, start, dur):
    """0..1 progress of an animation starting at `start` lasting `dur` seconds."""
    if dur <= 0:
        return 1.0 if t >= start else 0.0
    return clamp((t - start) / dur)


def fade(t, start, dur=0.35):
    return ease_out(prog(t, start, dur))


def paint(color, a=1.0, stroke=None, cap=skia.Paint.kRound_Cap, blur=0.0):
    p = skia.Paint(AntiAlias=True)
    if isinstance(color, str):
        p.setColor(C(color, a))
    else:
        p.setColor(color)
        p.setAlphaf(p.getAlphaf() * a)
    if stroke is not None:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur > 0:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def text(cv, s, x, y, size, color=WHITE, a=1.0, bold=False, align="center", letter=0.0):
    if a <= 0.001 or not s:
        return 0
    f = font(size, bold)
    w = f.measureText(s) + letter * max(0, len(s) - 1)
    if align == "center":
        x0 = x - w / 2
    elif align == "right":
        x0 = x - w
    else:
        x0 = x
    p = paint(color, a)
    if letter == 0:
        cv.drawString(s, x0, y, f, p)
    else:
        cx = x0
        for ch in s:
            cv.drawString(ch, cx, y, f, p)
            cx += f.measureText(ch) + letter
    return w


def text_w(s, size, bold=False):
    return font(size, bold).measureText(s)


def bg(cv, color=BG):
    cv.clear(C(color))
    # soft vignette
    shader = skia.GradientShader.MakeRadial(
        (W / 2, H / 2), W * 0.75, [C(BG2, 0.9), C(color, 0.0)], [0.0, 1.0])
    p = skia.Paint(Shader=shader)
    cv.drawRect(skia.Rect(0, 0, W, H), p)


def glow_dot(cv, x, y, r, color, a=1.0):
    cv.drawCircle(x, y, r * 3.2, paint(color, 0.18 * a, blur=r * 1.6))
    cv.drawCircle(x, y, r * 1.6, paint(color, 0.35 * a, blur=r * 0.6))
    cv.drawCircle(x, y, r, paint(WHITE, a))


def rrect(cv, x, y, w, h, r, color, a=1.0, stroke=None):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), paint(color, a, stroke))


def polyline(cv, pts, color, width, a=1.0, upto=1.0, glow=False):
    """Draw a polyline, optionally only the first `upto` fraction of its length."""
    if len(pts) < 2 or upto <= 0:
        return
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * clamp(upto)
    k = np.searchsorted(cum, L)
    path = skia.Path()
    path.moveTo(*pts[0])
    for i in range(1, min(k, len(pts))):
        path.lineTo(*pts[i])
    if k < len(pts):
        f = (L - cum[k - 1]) / max(1e-9, seg[k - 1])
        path.lineTo(*(pts[k - 1] + f * (pts[k] - pts[k - 1])))
    if glow:
        cv.drawPath(path, paint(color, 0.25 * a, width * 3, blur=width * 1.5))
    cv.drawPath(path, paint(color, a, width))


def arrow_head(cv, x, y, ang, size, color, a=1.0):
    p = skia.Path()
    p.moveTo(x + math.cos(ang) * size, y + math.sin(ang) * size)
    p.lineTo(x + math.cos(ang + 2.5) * size * 0.8, y + math.sin(ang + 2.5) * size * 0.8)
    p.lineTo(x + math.cos(ang - 2.5) * size * 0.8, y + math.sin(ang - 2.5) * size * 0.8)
    p.close()
    cv.drawPath(p, paint(color, a))


def flow_dashes(cv, pts, t, color, width=6, a=1.0, speed=120.0, dash=26, gap=22, upto=1.0):
    """Animated dashes moving along a polyline (direction = point order)."""
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * upto
    off = (t * speed) % (dash + gap)
    s = -dash + off
    while s < L:
        a0, a1 = max(0, s), min(L, s + dash)
        if a1 > a0:
            sub = _subpath(pts, cum, a0, a1)
            polyline(cv, sub, color, width, a)
        s += dash + gap


def _subpath(pts, cum, a0, a1):
    out = []
    i0 = np.searchsorted(cum, a0)
    i1 = np.searchsorted(cum, a1)
    def at(d):
        k = int(np.clip(np.searchsorted(cum, d), 1, len(cum) - 1))
        f = (d - cum[k - 1]) / max(1e-9, cum[k] - cum[k - 1])
        return pts[k - 1] + f * (pts[k] - pts[k - 1])
    out.append(at(a0))
    for i in range(i0, i1):
        if cum[i] > a0:
            out.append(pts[i])
    out.append(at(a1))
    return out


def point_along(pts, frac):
    pts = np.asarray(pts, float)
    seg = np.hypot(*np.diff(pts, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    d = cum[-1] * clamp(frac)
    k = int(np.clip(np.searchsorted(cum, d), 1, len(cum) - 1))
    f = (d - cum[k - 1]) / max(1e-9, seg[k - 1])
    p = pts[k - 1] + f * (pts[k] - pts[k - 1])
    ang = math.atan2(*(pts[k] - pts[k - 1])[::-1])
    return p, ang


# ---------------------------------------------------------------- UI pieces
def source_card(cv, s, t, start=0.0, a=1.0):
    al = fade(t, start, 0.4) * a
    if al <= 0:
        return
    size = 24
    w = text_w(s, size) + 40
    rrect(cv, 48, H - 104, w, 52, 10, BG2, 0.85 * al)
    rrect(cv, 48, H - 104, 5, 52, 2, MUTED, al)
    text(cv, s, 70, H - 70, size, MUTED, al, align="left")


def badge(cv, value, label, x, y, color, t, start=0.0, size=120, a=1.0):
    p = ease_out(prog(t, start, 0.5))
    al = p * a
    if al <= 0:
        return
    sc = 0.85 + 0.15 * p
    cv.save()
    cv.translate(x, y)
    cv.scale(sc, sc)
    bw = max(text_w(value, size, True), text_w(label or "", size * 0.24)) + size * 0.7
    rrect(cv, -bw / 2, -size * 0.95, bw, size * 1.75, size * 0.22, BG, 0.72 * al)
    cv.drawCircle(0, -size * 0.32, size * 1.1, paint(color, 0.10 * al, blur=size * 0.6))
    text(cv, value, 0, 0, size, color, al, bold=True)
    if label:
        text(cv, label, 0, size * 0.48, size * 0.24, WHITE, 0.85 * al)
    cv.restore()


def title_card(cv, s, t, start=0.0, size=64, y=None, color=WHITE, sub=None, a=1.0):
    al = fade(t, start, 0.45) * a
    y = H * 0.5 if y is None else y
    dy = (1 - ease_out(prog(t, start, 0.6))) * 18
    text(cv, s, W / 2, y + dy, size, color, al, bold=True, letter=size * 0.02)
    if sub:
        text(cv, sub, W / 2, y + size * 0.9 + dy, size * 0.42, MUTED, al)


def gauge(cv, value, t=0.0, x=W - 230, y=150, r=92, a=1.0, label="THE FLOW", vmax=20.0, vmin=-5.0):
    """Persistent flow gauge (value in Sv)."""
    if a <= 0:
        return
    rrect(cv, x - r - 34, y - r - 40, 2 * r + 68, 2 * r + 110, 18, BG2, 0.8 * a)
    a0, a1 = 150, 390  # degrees sweep (skia: 0 = +x, clockwise)
    rect = skia.Rect(x - r, y - r, x + r, y + r)
    cv.drawArc(rect, a0, a1 - a0, False, paint(DIM, a, 12))
    f = clamp((value - vmin) / (vmax - vmin))
    col = ORANGE if value > 8 else (RED if value > 0 else CYAN)
    cv.drawArc(rect, a0, (a1 - a0) * f, False, paint(col, a, 12))
    zero = a0 + (a1 - a0) * clamp((0 - vmin) / (vmax - vmin))
    zr = math.radians(zero)
    cv.drawLine(x + math.cos(zr) * (r - 16), y + math.sin(zr) * (r - 16),
                x + math.cos(zr) * (r + 10), y + math.sin(zr) * (r + 10), paint(MUTED, a, 2))
    s = f"{value:.1f}" if abs(value) < 9.95 else f"{value:.0f}"
    text(cv, s.replace("-", "−"), x, y + 18, 54, WHITE, a, bold=True)
    text(cv, "Sv", x, y + 50, 22, MUTED, a)
    text(cv, label, x, y + r + 50, 20, MUTED, a, bold=True, letter=2)


def counter_label(cv, s, t, start=0.0, a=1.0):
    al = fade(t, start, 0.3) * a
    w = text_w(s, 26, True) + len(s) * 2 + 36
    rrect(cv, W - 60 - w + 18, 36, w, 50, 12, BG, 0.8 * al)
    text(cv, s, W - 60, 70, 26, WHITE, 0.8 * al, bold=True, align="right", letter=2)


# ---------------------------------------------------------------- maps
LAT0 = 45.0
KX = math.cos(math.radians(LAT0))


def proj(lon, lat):
    return lon * KX, -lat


_land_path = None
_country_paths = None


def _load_paths():
    global _land_path, _country_paths
    if _land_path is not None:
        return
    sf = shapefile.Reader(os.path.join(ROOT, "data", "raw", "ne_50m_land", "ne_50m_land.shp"))
    lp = skia.Path()
    for shp in sf.shapes():
        pts = shp.points
        parts = list(shp.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            ring = pts[parts[i]:parts[i + 1]]
            if len(ring) < 3:
                continue
            x, y = proj(*ring[0]); lp.moveTo(x, y)
            for lon, lat in ring[1:]:
                x, y = proj(lon, lat); lp.lineTo(x, y)
            lp.close()
    _land_path = lp
    sf2 = shapefile.Reader(os.path.join(ROOT, "data", "raw", "ne_50m_admin_0_countries", "ne_50m_admin_0_countries.shp"))
    cp = skia.Path()
    for shp in sf2.shapes():
        pts = shp.points
        parts = list(shp.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            ring = pts[parts[i]:parts[i + 1]]
            if len(ring) < 3:
                continue
            x, y = proj(*ring[0]); cp.moveTo(x, y)
            for lon, lat in ring[1:]:
                x, y = proj(lon, lat); cp.lineTo(x, y)
            cp.close()
    _country_paths = cp


class MapView:
    """Camera over the projected map: center (lon, lat) and width in degrees of longitude."""

    def __init__(self, lon, lat, width_deg):
        self.lon, self.lat, self.wd = lon, lat, width_deg

    @staticmethod
    def blend(a, b, f):
        f = ease_in_out(f)
        # zoom in log space so it feels even
        wd = math.exp(lerp(math.log(a.wd), math.log(b.wd), f))
        return MapView(lerp(a.lon, b.lon, f), lerp(a.lat, b.lat, f), wd)

    def scale(self):
        return W / (self.wd * KX)

    def xy(self, lon, lat):
        s = self.scale()
        x, y = proj(lon, lat)
        cx, cy = proj(self.lon, self.lat)
        return W / 2 + (x - cx) * s, H / 2 + (y - cy) * s

    def apply(self, cv):
        s = self.scale()
        cx, cy = proj(self.lon, self.lat)
        cv.translate(W / 2, H / 2)
        cv.scale(s, s)
        cv.translate(-cx, -cy)


def draw_map(cv, view, a=1.0, land=LAND, edge=LAND_EDGE, borders=True, tint=None, tint_a=0.0):
    _load_paths()
    s = view.scale()
    cv.save()
    view.apply(cv)
    cv.drawPath(_land_path, paint(land, a))
    if tint and tint_a > 0:
        cv.drawPath(_land_path, paint(tint, tint_a * a))
    if borders:
        cv.drawPath(_country_paths, paint(edge, 0.55 * a, 1.0 / s))
    cv.drawPath(_land_path, paint(edge, a, 1.4 / s))
    cv.restore()


def city(cv, view, lon, lat, name, t, start=0.0, color=WHITE, a=1.0, label_side="right", size=26):
    al = fade(t, start, 0.4) * a
    if al <= 0:
        return
    x, y = view.xy(lon, lat)
    pulse = 1 + 0.15 * math.sin(t * 4)
    glow_dot(cv, x, y, 6 * pulse, color, al)
    if name:
        dx = 16 if label_side == "right" else -16
        text(cv, name, x + dx, y + 9, size, WHITE, al, bold=True, align="left" if label_side == "right" else "right")


# ---------------------------------------------------------------- data plot helper
class Axes:
    def __init__(self, x0, y0, w, h, xlim, ylim):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xlim, self.ylim = xlim, ylim

    def xy(self, x, y):
        fx = (x - self.xlim[0]) / (self.xlim[1] - self.xlim[0])
        fy = (y - self.ylim[0]) / (self.ylim[1] - self.ylim[0])
        return self.x0 + fx * self.w, self.y0 + self.h - fy * self.h

    def pts(self, xs, ys):
        return [self.xy(x, y) for x, y in zip(xs, ys)]

    def draw(self, cv, a=1.0, xlabel="", ylabel="", xticks=(), yticks=(), zero=False, fmt=str):
        p = paint(MUTED, 0.6 * a, 2)
        cv.drawLine(self.x0, self.y0 + self.h, self.x0 + self.w, self.y0 + self.h, p)
        cv.drawLine(self.x0, self.y0, self.x0, self.y0 + self.h, p)
        for v in xticks:
            x, y = self.xy(v, self.ylim[0])
            cv.drawLine(x, y, x, y + 10, p)
            text(cv, fmt(v), x, y + 40, 24, MUTED, a)
        for v in yticks:
            x, y = self.xy(self.xlim[0], v)
            cv.drawLine(x - 10, y, x, y, p)
            text(cv, fmt(v).replace("-", "−"), x - 18, y + 8, 24, MUTED, a, align="right")
        if zero and self.ylim[0] < 0 < self.ylim[1]:
            x0, y = self.xy(self.xlim[0], 0)
            x1, _ = self.xy(self.xlim[1], 0)
            cv.drawLine(x0, y, x1, y, paint(MUTED, 0.35 * a, 1.5))
        if xlabel:
            text(cv, xlabel, self.x0 + self.w / 2, self.y0 + self.h + 84, 26, WHITE, 0.8 * a)
        if ylabel:
            cv.save()
            cv.translate(self.x0 - 90, self.y0 + self.h / 2)
            cv.rotate(-90)
            text(cv, ylabel, 0, 0, 26, WHITE, 0.8 * a)
            cv.restore()
