"""Demo scene in the Pantheon style: chapter 5, the Great Army and the Danelaw (865-886). Timing is provisional until the Russian voice-over arrives.
usage: pn_05_great_army.py still | render"""
import sys, numpy as np
from PIL import Image, ImageDraw
import pn_engine as E
from pn_engine import W, H, FPS, KW, KH, S, GOLD, GOLD_HI, CREAM, MUTED, INK, ease

M = E.Map("eng", "+proj=lcc +lat_1=50 +lat_2=57 +lat_0=53.5 +lon_0=-2 +datum=WGS84 +units=m", (-1.0, 53.4), 1500, {"Viking settlements", "Danelaw"},
          {"Kingdom of Northumbria": "#3d4f66", "Kingdom of Mercia": "#3f5a45", "Kingdom of East Anglia": "#5a4660", "Kingdom of Wessex": "#6e3b34", "West Franks": "#4a4a52",
           "Scandinavian minor kingdoms": "#6b5233"})
# (year, transition s, hold s)
STEPS = [(865, 0, 6.5), (866, 1.0, 5.5), (870, 1.2, 2.0), (875, 1.2, 3.0), (878, 1.2, 8.0), (886, 1.6, 6.3)]
TL = []; T0 = {}
for k, (yr, tr, hold) in enumerate(STEPS):
    if k:
        y0 = STEPS[k - 1][0]; n = int(tr * FPS)
        for i in range(n): TL.append(y0 + (yr - y0) * ease((i + 1) / n))
    T0[yr] = len(TL) / FPS; TL += [float(yr)] * int(hold * FPS)
N = len(TL); DUR = N / FPS
# plaques: (t0, t1, title, text) — the wording follows the Russian narration of chapter 5
CAPS = [(3.2, T0[866] - 0.6, "865 год", "Осенью в Восточной Англии высаживается великая языческая армия"),
        (T0[866] + 0.1, T0[870] - 1.0, "866 год", "В ноябре армия берёт Йорк и превращает его в столицу викингов — Йорвик"),
        (T0[870] + 0.1, T0[878] - 1.0, "870-е годы", "Падает Нортумбрия. Потом Восточная Англия. Потом бо́льшая часть Мерсии"),
        (T0[878] + 0.1, T0[878] + 4.0, "Январь 878 года", "Остаётся один Уэссекс. Король Альфред бежит в болота Сомерсета"),
        (T0[878] + 4.3, T0[886] - 1.4, "Май 878 года", "Альфред выходит из болот с новым войском и побеждает при Эдингтоне"),
        (T0[886] + 0.2, DUR, "880-е годы", "Англию делят чертой. Север и восток — область датского права, Денло")]
FOCUS = M.px(1.6, 53.0)          # England drifts left of centre, away from the plaque
def R(t, t0, d=0.4): return ease((t - t0) / d)
def O(t, t1, d=0.4): return 1 - ease((t - t1) / d)

def frame(f):
    t = f / FPS; y = TL[f]; yk = int(round(y)); base = M.key(yk)
    lo, hi = int(np.floor(y)), int(np.ceil(y))
    if hi != lo: base = Image.blend(M.key(lo), M.key(hi), ease((y - lo - 0.25) / 0.5))          # soft change of borders between year slices
    u = f / (N - 1); z = 1.0 + 0.10 * ease(u); cw, ch = KW / 1.1 / z, KH / 1.1 / z
    cx = KW / 2 + (FOCUS[0] - KW / 2) * 0.5 * ease(u); cy = KH / 2 + (FOCUS[1] - KH / 2) * 0.5 * ease(u); bx = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
    im = E.vignette(base.resize((W, H), Image.BICUBIC, box=bx)).convert("RGBA"); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    def P(lon, lat): px, py = M.px(lon, lat); return ((px - bx[0]) / cw * W, (py - bx[1]) / ch * H)
    def PB(a, c, b): return [((p[0] - bx[0]) / cw * W, (p[1] - bx[1]) / ch * H) for p in E.bezier(M.px(*a), M.px(*c), M.px(*b))]
    # kingdoms (labels only while the kingdom stands)
    E.label(d, P(-1.9, 54.75), "НОРТУМБРИЯ", 26, R(t, 0.8) * O(t, T0[866] + 4.4)); E.label(d, P(-2.0, 52.55), "МЕРСИЯ", 28, R(t, 1.4) * O(t, T0[886] - 1.2))
    a = R(t, 2.0) * O(t, T0[870] - 0.9); E.label(d, P(1.0, 52.62), "ВОСТОЧНАЯ", 20, a); E.label(d, P(1.0, 52.36), "АНГЛИЯ", 20, a)
    E.label(d, P(-0.45, 51.13), "УЭССЕКС", 30, R(t, 2.6), color=(240, 222, 196))
    a = R(t, T0[870] + 0.3) * O(t, T0[886] - 0.9)
    if a > 0: d.text(P(0.85, 52.5), "ВИКИНГИ", font=E.F("Bold", 24), fill=INK + (int(255 * a),), anchor="mm")
    a = R(t, T0[886] + 0.4)
    if a > 0: d.text(P(0.85, 52.5), "ДЕНЛО", font=E.FF(46), fill=INK + (int(255 * a),), anchor="mm")
    # routes: drawn by hand, not dataset
    E.route(d, PB((7.9, 55.5), (4.6, 55.4), (1.8, 52.8)), R(t, 3.4, 2.2), O(t, T0[866] + 0.6), color=GOLD_HI)
    E.route(d, PB((1.0, 52.75), (-0.3, 52.85), (-1.0, 53.82)), R(t, T0[866] + 0.2, 1.5), O(t, T0[870] - 1.2), color=GOLD_HI)
    E.route(d, PB((-1.5, 52.15), (-1.6, 51.8), (-2.05, 51.52)), R(t, T0[878] + 0.4, 1.2), O(t, T0[878] + 4.0), color=GOLD_HI)
    E.route(d, PB((-2.15, 51.42), (-2.55, 51.35), (-2.85, 51.12)), R(t, T0[878] + 1.8, 1.4), O(t, T0[878] + 4.0), color=CREAM, dash=14)
    # places
    ty = T0[866] + 1.7; E.city(d, P(-1.08, 53.96), "Йорк", R(t, 0.6) * O(t, ty, 0.3), side="l"); E.city(d, P(-1.08, 53.96), "Йорвик", R(t, ty + 0.2, 0.3), side="l", color=GOLD_HI, size=28)
    if ty < t < ty + 2.4:
        k = ((t - ty) * 0.9) % 1.0; x, yy = P(-1.08, 53.96); r = (10 + 50 * k) * S; d.ellipse((x - r, yy - r, x + r, yy + r), outline=GOLD_HI + (int(255 * (1 - k)),), width=int(4 * S))
    a = R(t, T0[878] + 2.2) * O(t, T0[886] - 1.2); x, yy = P(-2.9, 51.07); r = 15 * S
    if a > 0:
        d.ellipse((x - r, yy - r, x + r, yy + r), outline=CREAM + (int(255 * a),), width=int(3 * S)); d.text((x - 24 * S, yy + 4 * S), "болота Сомерсета", font=E.F("Medium", 22), fill=CREAM + (int(255 * a),), anchor="rm", stroke_width=int(3 * S), stroke_fill=INK + (int(255 * a),))
    E.city(d, P(-2.14, 51.28), "Эдингтон", R(t, T0[878] + 4.4) * O(t, T0[886] - 1.2), side="r", size=24)
    # header: darkening, year, source line
    for k in range(int(200 * S)): d.line((0, k, W, k), fill=(8, 7, 6, int(170 * (1 - k / (200 * S)))))
    d.text((70 * S, 160 * S), str(yk), font=E.FF(120), fill=GOLD, anchor="ls", stroke_width=int(2 * S), stroke_fill=INK)
    d.text((70 * S, H - 34 * S), "Границы: Cliopatria (Seshat), CC BY 4.0", font=E.F("Regular", 18), fill=(140, 126, 100), anchor="ls")
    for t0, t1, a_, b_ in CAPS: E.plaque(d, a_, b_, R(t, t0, 0.3) * O(t, t1, 0.3), corner="br")
    im.alpha_composite(lay); return im.convert("RGB")

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ts = [5.9, T0[866] + 4.5, T0[875] + 2.0, T0[878] + 3.4, T0[878] + 7.0, DUR - 0.5]; sh = Image.new("RGB", (3 * 1280, 2 * 720))
        for i, t in enumerate(ts): sh.paste(frame(min(N - 1, int(t * FPS))).resize((1280, 720), Image.LANCZOS), (i % 3 * 1280, i // 3 * 720))
        sh.save("pn_05_sheet.jpg", quality=90); print("sheet", DUR)
    else:
        p = E.writer("pn_05_great_army.mp4")
        for f in range(N): p.stdin.write(frame(f).tobytes())
        p.stdin.close(); p.wait(); print("frames", N, "sec", DUR)
