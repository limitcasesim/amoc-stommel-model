"""Four text-free thumbnail bases at 1280x720 (add the headline text in your editor)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "render"))
import skia  # noqa: E402
from scenes import *  # noqa: E402,F401,F403
from scenes import UP_D, UP_S, DN_D, DN_S, TIP, ens_tr  # noqa: E402

OUT = os.path.join(ROOT, "build", "thumb_candidates")
os.makedirs(OUT, exist_ok=True)


def save(name, draw):
    surf = skia.Surface(W, H)
    cv = surf.getCanvas()
    bg(cv)
    draw(cv)
    img = surf.makeImageSnapshot()
    small = skia.Surface(1280, 720)
    small.getCanvas().drawImageRect(img, skia.Rect.MakeWH(1280, 720),
                                    skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    small.makeImageSnapshot().save(os.path.join(OUT, name), skia.kPNG)


def cliff(cv):
    # the collapse, big: orange slide into a red drop, room for text on the left
    ax = Axes(420, 140, 1400, 820, (0.0, 1.4), (-4, 18))
    m = UP_D <= 1.3
    polyline(cv, ax.pts(UP_D[m], UP_S[m]), ORANGE, 14, glow=True)
    k = np.nonzero(m)[0][-1]
    x, y = ax.xy(UP_D[k], UP_S[k])
    glow_dot(cv, x, y, 22, RED)


def loop(cv):
    # the hysteresis loop: way down in orange, way back in cyan
    ax = Axes(300, 140, 1400, 820, (0.0, 1.5), (-4, 18))
    polyline(cv, ax.pts(DN_D, DN_S), CYAN, 12, glow=True)
    polyline(cv, ax.pts(UP_D, UP_S), ORANGE, 12, glow=True)


def cloud(cv):
    ax = Axes(160, 160, 1600, 800, (0.0, 2.4), (-1.05, 1.05))
    tr, td = ens_tr()
    for k in range(tr.shape[1]):
        polyline(cv, ax.pts(td, tr[:, k]), ORANGE, 3, 0.2)


def europe(cv):
    # Europe tinted ice-blue, London glowing
    v = MapView(2, 54, 40)
    draw_map(cv, v, 1.0, tint=CYAN, tint_a=0.45)
    x, y = v.xy(-0.13, 51.5)
    glow_dot(cv, x, y, 18, ORANGE)


for name, fn in [("1_cliff.png", cliff), ("2_loop.png", loop), ("3_cloud.png", cloud), ("4_europe_frozen.png", europe)]:
    save(name, fn)
    print(name)
