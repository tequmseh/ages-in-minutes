"""Русская версия карт Persia: те же сцены, длительность и тайминг по русской озвучке, подписи через pe_labels_ru.
usage: AIM_LANG=ru python3 ru_render.py list | sheet [names] | render names...    → out_ru/<name>.mp4
Кадр русской сцены в момент τ (секунда русской главы) = английский кадр в момент inv(τ)."""
import os, sys, subprocess
os.environ["AIM_LANG"] = "ru"
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import engine, pe_labels_ru as L, tmap
_ts, _tw = engine.text_spaced, engine.text_w
def text_spaced(d, xy, txt, f, fill, sp=0.0, anchor="l"): return _ts(d, xy, L.tr(txt), f, fill, sp, anchor)
def text_w(txt, f, sp=0.0): return _tw(L.tr(txt), f, sp)
engine.text_spaced, engine.text_w = text_spaced, text_w
import pe_base; pe_base.text_spaced, pe_base.text_w = text_spaced, text_w
_pl = engine.Frame.plaque
def plaque(self, x, y, txt, size=30, a=1.0, anchor="m", strike=0.0, pad=(18, 11), **kw):
    """русская плашка длиннее английской: если вылезает за кадр, сдвигается внутрь (поле 24 px)"""
    w = text_w(txt, engine.font("b", engine.s(size)), 1.5) / engine.SS + 2 * pad[0]; M = 24
    left = x - w / 2 + pad[0] if anchor == "m" else (x if anchor == "l" else x - w + 2 * pad[0])
    left -= pad[0]; right = left + w
    if right > engine.W - M: x -= right - (engine.W - M)
    elif left < M: x += M - left
    return _pl(self, x, y, txt, size, a, anchor, strike, pad, **kw)
engine.Frame.plaque = plaque
import pe_scenes
for m in (pe_scenes, pe_scenes.pe_s2, pe_scenes.pe_s3):
    if hasattr(m, "text_spaced"): m.text_spaced, m.text_w = text_spaced, text_w
from engine import FPS, W, H
from PIL import Image, ImageDraw
SC = pe_scenes.SC

def window(sc):
    """RU window of a scene (chapter seconds of the Russian voiceover)"""
    return tmap.fwd(sc.ch, sc.t0), tmap.fwd(sc.ch, sc.t0 + sc.dur)
def en_local(sc, u):
    """local RU time u → local EN time of the original scene"""
    a, _ = window(sc); return min(max(tmap.inv(sc.ch, a + u) - sc.t0, 0.0), sc.dur)
def frame(sc, u): return sc.frame(en_local(sc, u))
def render(sc, outdir):
    a, b = window(sc); n = int(round((b - a) * FPS))
    final = os.path.join(outdir, sc.name + ".mp4"); tmp = final[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", tmp], stdin=subprocess.PIPE)
    sc.frame(0.0); prev_sig, prev = None, None
    for k in range(n):
        t = en_local(sc, k / FPS); sig = sc.sig(t)
        if sig is not None and sig == prev_sig: p.stdin.write(prev); continue
        prev = sc.frame(t).tobytes(); prev_sig = sig; p.stdin.write(prev)
    p.stdin.close()
    if p.wait() == 0: os.rename(tmp, final)
    return final

if __name__ == "__main__":
    mode = sys.argv[1]; out = os.path.join(HERE, "out_ru"); os.makedirs(out, exist_ok=True)
    if mode == "list":
        for n, sc in SC.items(): a, b = window(sc); print(f"{n:24s} ch{sc.ch:02d}  EN {sc.t0:6.1f}-{sc.t0 + sc.dur:6.1f}  RU {a:6.1f}-{b:6.1f} ({b - a:5.1f} s)")
    elif mode == "sheet":
        names = sys.argv[2:] or list(SC); ims = []
        for n in names:
            sc = SC[n]; a, b = window(sc); sc.frame(0.0)
            for f in (0.5, 0.985):
                im = frame(sc, (b - a) * f).resize((960, 540), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 330, 22], fill=(17, 17, 17))
                d.text((6, 5), f"{n}  RU {a + (b - a) * f:5.1f}", fill=(255, 255, 255)); ims.append(im)
        cols = 4; sh = Image.new("RGB", (cols * 960, ((len(ims) + cols - 1) // cols) * 540), (17, 17, 17))
        for i, im in enumerate(ims): sh.paste(im, (i % cols * 960, i // cols * 540))
        os.makedirs(os.path.join(HERE, "test_look"), exist_ok=True); p = os.path.join(HERE, "test_look", f"ru_sheet_{names[0][:2]}.jpg"); sh.save(p, quality=86); print(p)
        if L.MISS: print("MISS", sorted(L.MISS))
    else:
        import time
        for n in sys.argv[2:]:
            if os.path.exists(os.path.join(out, n + ".mp4")) and not os.environ.get("FORCE"): print(n, "skip", flush=True); continue          # уже отрендерена (перезапуск)
            L.LBL["3,000 MILES"] = "5000 КМ" if SC[n].ch == 12 else "ПОЧТИ 5000 КМ"          # гл. 12: «в пять тысяч километров шириной», без «почти»
            t0 = time.time(); render(SC[n], out); print(n, round(time.time() - t0, 1), flush=True)
        if L.MISS: print("MISS", sorted(L.MISS))
