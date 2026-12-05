"""Проверка вёрстки русских подписей: выход за кадр и новые наложения (которых не было в английском). usage: python3 vk_check_ru.py prefixes..."""
import sys, os
ARGS = sys.argv[1:]; sys.argv = ["x", "none"]
import vk_render_ru as R
import engine, vk_base
LOG = []
f0 = engine.text_spaced.__closure__  # not used
from vk_render_ru import tr
orig_w = R.engine.text_w
def mk(prev):
    def ts(d, xy, txt, f, fill, sp=0.0, anchor="l"):
        ru = tr(txt); SS = engine.SS
        asc, desc = f.getmetrics(); h = (asc + desc) / SS
        for lang, s_ in (("ru", ru), ("en", txt)):
            w = engine.text_w.__wrapped__(s_, f, sp) / SS if hasattr(engine.text_w, "__wrapped__") else W0(s_, f, sp) / SS
            x = xy[0] / SS; y = xy[1] / SS
            x0 = x - w / 2 if anchor == "m" else (x - w if anchor == "r" else x)
            pad = 10 if f.size >= 30 * SS * 0 and anchor == "l" else 4
            LOG.append((lang, txt, x0 - pad, y - h / 2 - 6, x0 + w + pad, y + h / 2 + 6))
        return prev(d, xy, txt, f, fill, sp, anchor)
    return ts
from PIL import ImageDraw, Image
_d = ImageDraw.Draw(Image.new("L", (4, 4)))
def W0(s_, f, sp): return sum(_d.textlength(c, font=f) for c in s_) + sp * engine.SS * (len(s_) - 1)
for mod in (engine, vk_base, R.M):
    if hasattr(mod, "text_spaced"): mod.text_spaced = mk(mod.text_spaced)
def ov(a, b):
    return min(a[4], b[4]) - max(a[2], b[2]) > 4 and min(a[5], b[5]) - max(a[3], b[3]) > 4
pref = ARGS
for n, sc in R.M.SC.items():
    if pref and not any(n.startswith(q) for q in pref): continue
    a, b = R.ru_win(n, sc); R.CUR[0] = n; issues = {}
    sc.frame(0.0); t = 0.0
    while t <= sc.dur + 0.01:
        LOG.clear(); sc.frame(min(t, sc.dur))
        for lang in ("ru", "en"):
            L = [x for x in LOG if x[0] == lang]
            for x in L:
                if lang == "ru" and (x[2] < 6 or x[4] > 1914): issues.setdefault(("OUT", x[1]), round(t + sc.t0, 1))
            for i in range(len(L)):
                for j in range(i + 1, len(L)):
                    if L[i][1] != L[j][1] and ov(L[i], L[j]):
                        k = ("OV", *sorted((L[i][1], L[j][1])))
                        if lang == "ru": issues.setdefault(k, round(t + sc.t0, 1))
                        else: issues[k] = None
        t += 0.75
    R.clear(sc)
    print(n, "checked", len(issues), flush=True)
    for k, v in issues.items():
        if v is not None: print(n, "EN", v, *k, flush=True)
