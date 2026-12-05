"""Русские клипы карт «Викингов»: те же сцены vk_scenes.py, время пересчитано на русскую озвучку, подписи — из vk_labels_ru.py.
Окно сцены: английское окно главы → русское через tools/tmap_ru.fwd (+ поправки ../clips_ru.json scene_adjust_ru, где карта прикрывает укороченный ролик).
Время кадра: русская секунда τ → английская t = inv(ch, τ), зажатая в окно сцены; анимация растягивается вместе с голосом.
usage: python3 vk_render_ru.py list | json | sheet tag [prefixes] | render names...   → out_ru/*.mp4, ../maps_ru.json"""
import sys, os, json, re, time, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(HERE)
sys.path.insert(0, f"{V}/tools"); sys.argv_saved = sys.argv; sys.argv = ["x", "none"]
import engine, vk_base, vk_scenes as M
sys.argv = sys.argv_saved
from tmap_ru import fwd, inv
from vk_labels_ru import LBL, WORDS_RU, OVR, SPK
CUR = [None]          # имя сцены, которая сейчас рисуется (для OVR)
MISS = set()
def tr(s):
    if s in LBL: return LBL[s]
    if re.search("[A-Z]{2}", s): MISS.add(s)
    return s
for mod in (engine, vk_base, M):
    if hasattr(mod, "text_spaced"):
        f0 = mod.text_spaced
        def _ts(d, xy, txt, f, fill, sp=0.0, anchor="l", f0=f0):
            o = OVR.get((CUR[0], txt), {}); kk = o.get("k", SPK.get(txt, 1.0)); S = engine.SS
            return f0(d, (xy[0] + o.get("dx", 0) * S, xy[1] + o.get("dy", 0) * S), tr(txt), f, fill, sp * kk, anchor)
        mod.text_spaced = _ts
    if hasattr(mod, "text_w"):
        g0 = mod.text_w; setattr(mod, "text_w", (lambda g0: lambda txt, *a, **k: g0(tr(txt), *a, **k))(g0))
ADJ = json.load(open(f"{V}/clips_ru.json"))["scene_adjust_ru"]

# --- 05k: под английскими словами — русский перевод; под фразой — её перевод
_f05 = M.SC["05k_words"].draw_fn
def _05k(fr, t):
    _f05(fr, t); G = (150, 152, 156)
    for i, (wd, t0) in enumerate((("SKY", 86.8), ("EGG", 87.2), ("KNIFE", 87.6), ("LEG", 88.0), ("SKIN", 88.4), ("TAKE", 89.8), ("THEY", 90.4))):
        M.T(fr, 330 + 210 * i, 388, WORDS_RU[wd], size=17, sp=3, w="s", color=G, anchor="m", a=fr.R(t0 + 0.2, 0.3))
    M.T(fr, 960, 818, "«ОНИ ВЗЯЛИ НОЖ С ОКНА»", size=20, sp=4, w="s", color=G, anchor="m", a=fr.R(95.4, 0.5))
M.SC["05k_words"].draw_fn = _05k
LBL["«ОНИ ВЗЯЛИ НОЖ С ОКНА»"] = "«ОНИ ВЗЯЛИ НОЖ С ОКНА»"
for v in WORDS_RU.values(): LBL[v] = v
LBL["A HOLE FOR THE WIND"] = "«ГЛАЗ ВЕТРА» — ДЫРА ДЛЯ ВЕТРА"

# --- 10c: что такое серый орех и где проходит северная граница серого ореха и дикого винограда (рисовано по ареалам, не по данным)
_f10 = M.SC["10c_lanse"].draw_fn
def _10c(fr, t):
    _f10(fr, t)
    vk_base.PQ(fr, 1290, 400, "АМЕРИКАНСКИЙ РОДСТВЕННИК ГРЕЦКОГО ОРЕХА", a=fr.R(65.6, 0.4), size=15, anchor="l", pad=(10, 6))
    a = fr.R(66.6, 0.5)
    if a > 0:
        lim = M.smooth([(-73.5, 46.4), (-71.8, 46.8), (-70.0, 47.2), (-68.2, 47.6), (-66.6, 47.75), (-65.0, 47.3)], 12)
        vk_base.gline(fr, lim, width=3.6, frac=fr.R(66.6, 1.6), dash=(11, 7), color=vk_base.INK, halo=M.WHITE, a=a)
        vk_base.PQL(fr, -69.2, 47.4, "СЕВЕРНАЯ ГРАНИЦА СЕРОГО ОРЕХА", dx=-60, dy=-34, a=fr.R(67.4, 0.4), size=15, light=True, pad=(10, 6))
M.SC["10c_lanse"].draw_fn = _10c
LBL["АМЕРИКАНСКИЙ РОДСТВЕННИК ГРЕЦКОГО ОРЕХА"] = "АМЕРИКАНСКИЙ РОДСТВЕННИК ГРЕЦКОГО ОРЕХА"; LBL["СЕВЕРНАЯ ГРАНИЦА СЕРОГО ОРЕХА"] = "СЕВЕРНАЯ ГРАНИЦА СЕРОГО ОРЕХА"

def ru_win(n, sc):
    a, b = fwd(sc.ch, sc.t0), fwd(sc.ch, sc.t0 + sc.dur)
    if n in ADJ: a = ADJ[n].get("start", a); b = ADJ[n].get("end", b)
    return round(a, 3), round(b, 3)
def local(sc, tau): return min(max(inv(sc.ch, tau) - sc.t0, 0.0), sc.dur)
def clear(s_): s_.masks = {}; s_._cam = None; s_.base = None; s_.rmask = None; s_.rm = None; s_.lm = None; s_.desert = None; s_._sc = None
def render(n, outdir):
    sc = M.SC[n]; CUR[0] = n; t0r, t1r = ru_win(n, sc); N = int(round((t1r - t0r) * engine.FPS))
    final = os.path.join(outdir, n + ".mp4"); tmp = final[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{engine.W}x{engine.H}", "-r", str(engine.FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", tmp], stdin=subprocess.PIPE)
    sc.frame(0.0); prev = (None, None)
    for j in range(N):
        t = local(sc, t0r + j / engine.FPS); sig = sc.sig(t)
        if sig is not None and sig == prev[0]: p.stdin.write(prev[1]); continue
        b = sc.frame(t).tobytes(); prev = (sig, b); p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, final)
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "list":
        for n, sc in M.SC.items(): a, b = ru_win(n, sc); print(f"{n:24s} ch{sc.ch:02d} RU {a:6.1f}-{b:6.1f} ({b - a:5.1f} s)  EN {sc.dur:5.1f} s")
    elif mode == "json":
        json.dump({n: dict(ch=sc.ch, t0=ru_win(n, sc)[0], t1=ru_win(n, sc)[1]) for n, sc in M.SC.items()}, open(f"{V}/maps_ru.json", "w"), indent=1)
    elif mode == "sheet":
        from PIL import Image, ImageDraw
        pref = sys.argv[3:]; ims = []
        for n, sc in M.SC.items():
            if pref and not any(n.startswith(q) for q in pref): continue
            a, b = ru_win(n, sc); CUR[0] = n; sc.frame(0.0)
            for f in (0.35, 0.97):
                tau = a + (b - a) * f; im = sc.frame(local(sc, tau)).resize((960, 540), Image.LANCZOS); d = ImageDraw.Draw(im)
                d.rectangle([0, 0, 330, 22], fill=(17, 17, 17)); d.text((6, 5), f"{n} ch{sc.ch} RU {tau:5.1f}", fill=(255, 255, 255)); ims.append(im)
            clear(sc)
        sh = Image.new("RGB", (2 * 960, ((len(ims) + 1) // 2) * 540), (17, 17, 17))
        for i, im in enumerate(ims): sh.paste(im, (i % 2 * 960, i // 2 * 540))
        os.makedirs(f"{HERE}/test_ru", exist_ok=True); sh.save(f"{HERE}/test_ru/sheet_{sys.argv[2]}.jpg", quality=86)
    else:
        os.makedirs(f"{HERE}/out_ru", exist_ok=True)
        for n in sys.argv[2:]: t = time.time(); render(n, f"{HERE}/out_ru"); clear(M.SC[n]); print(n, round(time.time() - t, 1), flush=True)
    if MISS: print("NOT TRANSLATED:", sorted(MISS))
