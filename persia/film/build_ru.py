"""Persia, русская версия (канал «Пантеон»): обёртка над старым сборщиком без переписывания chapters.py.
Время: секунды английской озвучки → русские через tools/tmap (якоря фраз). Графика: g_ru(τ) = g_en(inv(τ)); окна, ролики, вставки — через fwd.
Строки: ru_text.tr; если русская строка шире кадра, кегль уменьшается. Карты — maps/out_ru. Звук — цепочка Месопотамии (−14 LUFS в стерео).
usage: python3 build_ru.py 1 2 ... | DRAFT=1 ... | chk (лист кадров графики)"""
import os, sys, subprocess, json, re
os.environ["AIM_LANG"] = "ru"
R = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(R); sys.path.insert(0, R); sys.path.insert(0, f"{C}/tools")
import tmap, ru_text, gfxlib
from PIL import Image, ImageDraw
tr = ru_text.tr

# ---- текст: перевод + подгонка ширины
_text, _plaque, _strike = gfxlib.text, gfxlib.plaque, gfxlib.strike
def _fit(d, x, s, size, sp, anchor, pad=0.0):
    avail = (2 * min(x, gfxlib.W - x) if anchor == "m" else (gfxlib.W - x if anchor == "l" else x)) - 90
    while size > 16:
        w = gfxlib.tw(d, s, gfxlib.font(True, size), sp) + 2 * pad * size
        if w <= avail: break
        size -= 1
    return size
SIZE = {"SOFT KINGS": 30, "SCHEMING QUEENS": 30, "TOO MUCH LUXURY": 30,          # три слова в ряд: русские длиннее, иначе налезают друг на друга
        "HIS ENEMIES FOLLOWED THE LIE": 28, "HE SERVES THE TRUTH": 28, "A PRESS RELEASE CARVED IN STONE": 38}          # Бехистун: текст слева и плашка справа
def text(d, x, y, s, size, a=1.0, bold=True, color=gfxlib.WHITE, anchor="m", sp=0, dy=0):
    size = SIZE.get(s, size); s = tr(s); return _text(d, x, y, s, _fit(d, x, s, size, sp, anchor), a, bold, color, anchor, sp, dy)
def plaque(d, x, y, s, size, a=1.0, sp=2, anchor="m"):
    size = SIZE.get(s, size); s = tr(s); return _plaque(d, x, y, s, _fit(d, x, s, size, sp, anchor, 0.45), a, sp, anchor)
def strike(d, x, y, s, size, k, a=1.0, sp=0, color=gfxlib.WHITE):
    s = tr(s); return _strike(d, x, y, s, _fit(d, x, s, size, sp, "m"), k, a, sp, color)
gfxlib.text, gfxlib.plaque, gfxlib.strike = text, plaque, strike
import chapters as CH
CH.text, CH.plaque, CH.strike = text, plaque, strike
from gfxlib import font, tw, win, r, blank, GRAY, WHITE, BG, W, H
cx = W // 2; GR = dict(color=GRAY, bold=False)

def M_ru(p): return p.replace("/maps/out_look/", "/maps/out_ru/")
def CARD(n): return [f"{C}/out/{f}" for f in sorted(os.listdir(f"{C}/out")) if f.startswith(f"persia_ru_chapter_{n:02d}_")][0]
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]))

# ---- концовка гл. 12: «Пантеон» вместо логотипа Ages in Minutes
def outro(t_en):
    im, d = blank(); a = win(t_en, 76.3, 200, fo=0.01)
    plaque(d, cx, 300, "THAT WAS PERSIA", 84, a * r(t_en, 76.9), sp=4)
    b = a * r(t_en, 80.4, 0.4)
    _text(d, cx, 520, "ПАНТЕОН", 150, b, sp=14)
    _plaque(d, cx, 700, "ПОДПИСЫВАЙТЕСЬ", 60, a * r(t_en, 81.0), sp=7)
    _text(d, cx, 860, "КАКУЮ ЦИВИЛИЗАЦИЮ РАЗОБРАТЬ СЛЕДУЮЩЕЙ?", 40, a * r(t_en, 82.4), sp=5)
    _text(d, cx, 940, "НАПИШИТЕ В КОММЕНТАРИЯХ", 30, a * r(t_en, 81.6), sp=8, **GR)
    return im

def spec_ru(n):
    s = dict(CH.SPECS[n]); f = lambda t: round(tmap.fwd(n, t), 3); D = tmap.dur(n)
    g = s.get("gfx")
    if g is not None:
        if n == 12: g0 = g; g = lambda t, g0=g0: outro(t) if t >= 76.3 else g0(t)
        s["gfx"] = lambda tau, g=g: g(tmap.inv(n, tau))
        s["gfx_windows"] = [(f(a), min(D, f(b))) for a, b in s.get("gfx_windows", [])]
    ov = []
    for (p, a, b, snd) in s["overlays"]:
        p = M_ru(p); a2, b2 = f(a), min(D, f(b)); ov.append((p, a2, b2, snd))
    s["overlays"] = ov
    st = [(mk, f(a), f(b)) for mk, a, b in s.get("stills", [])]
    if n == 5:          # подпись на ролике R20 — переведённая плашка (единственный plaque_still)
        st[0] = (CH.plaque_still("farley", cx, 960, tr("THE OLD MAIN POST OFFICE IN NEW YORK"), 40), st[0][1], st[0][2])
    s["stills"] = st; s["dur"] = D
    return s

# ---- сборка (цепочка звука Месопотамии)
FPS = 60; CARDL = 3.5; BED = 0.07
OUT_W, OUT_H, CRF, PRESET = 2560, 1440, "14", os.environ.get("PRESET", "medium")
DRAFT = bool(os.environ.get("DRAFT"))
if DRAFT: OUT_W, OUT_H, CRF, PRESET = 1920, 1080, "21", "veryfast"
def run(a): return subprocess.run(a, capture_output=True, text=True)
def loud(f):
    e = run(["ffmpeg", "-hide_banner", "-i", f, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"]).stderr
    return json.loads(e[e.rindex("{"):e.rindex("}") + 1])
VOICE = "volume={g:.2f}dB,aresample=48000,alimiter=limit=0.8:level=disabled:attack=3:release=60"
def voice_gain(f, target=-14.0):
    def meas(g):
        e = run(["ffmpeg", "-hide_banner", "-i", f, "-af", VOICE.format(g=g) + ",aformat=channel_layouts=stereo,ebur128", "-f", "null", "-"]).stderr
        return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", e)[-1])
    g = -14.0 - meas(0.0)
    for _ in range(3): g += target - meas(g)
    return g
def build(n):
    import build as B
    s = spec_ru(n); s["card"] = CARD(n); vo = f"{R}/vo_ru/{n:02d}.mp3"; D = dur(vo); od = ("out_draft" if DRAFT else "out") + "_ru"; os.makedirs(f"{R}/{od}", exist_ok=True); out = f"{R}/{od}/ch{n:02d}.mp4"
    miss = [o[0] for o in s["overlays"] if not os.path.exists(o[0])]
    if miss: sys.exit(f"missing: {miss}")
    gfx = f"{R}/tmp_gfx_ru_{n:02d}.mp4"; s["missing"] = []
    if s.get("gfx") is None: s["gfx"] = lambda t: blank()[0]; s["gfx_windows"] = []          # глава без графики: чёрная подложка
    B._render_gfx(s, gfx, D, int(round(D * FPS)))
    ins = ["-i", s["card"], "-i", gfx]; fc = []; last = "[1:v]"; aud = []
    for k, (f, t0, t1, snd) in enumerate(s["overlays"]):
        t1 = min(t1, D); i = k + 2; ins += ["-i", f]; L = t1 - t0; Lf = dur(f)
        sp = 1.0 if "/rec/" not in f else max(1.0, min(1.12, L / Lf))          # ролик короче окна: замедление до 12 %, дальше стоп-кадр
        fc.append(f"[{i}:v]setpts=PTS*{sp:.4f},fps={FPS},scale=1920:1080:flags=lanczos,setsar=1,tpad=stop_mode=clone:stop_duration=6,setpts=PTS-STARTPTS+{t0}/TB[v{k}]")
        fc.append(f"{last}[v{k}]overlay=enable='between(t,{t0},{t1 - 1 / FPS:.3f})':eof_action=pass[o{k}]"); last = f"[o{k}]"
        if snd:
            I = float(loud(f)["input_i"]); g = min(18.0, -23.0 - I); La = min(L, Lf * sp)
            fc.append(f"[{i}:a]aresample=48000,atempo={1 / sp:.4f},atrim=0:{La:.3f},volume={g:.2f}dB,volume={BED},afade=t=in:d=0.3,afade=t=out:st={max(0, La - 0.4):.3f}:d=0.4,"
                      f"adelay={int((CARDL + t0) * 1000)}:all=1[a{k}]"); aud.append(f"[a{k}]")
    for j, (mk, t0, t1) in enumerate(s.get("stills", [])):
        i = len([x for x in ins if x == "-i"]); L = t1 - t0; ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{L}", "-i", mk()]
        fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d=0.3:alpha=1,fade=t=out:st={L - 0.35:.2f}:d=0.3:alpha=1,setpts=PTS-STARTPTS+{t0}/TB[s{j}]")
        fc.append(f"{last}[s{j}]overlay=enable='between(t,{t0},{t1})':eof_action=pass[so{j}]"); last = f"[so{j}]"
    fo = s.get("fade_out", 0.5)
    fc.append(f"{last}fade=t=out:st={D - fo:.3f}:d={fo},format=yuv420p[body]")
    fc.append(f"[0:v]fps={FPS},scale=1920:1080,setsar=1,format=yuv420p[card]"); fc.append(f"[card][body]concat=n=2:v=1:a=0,scale={OUT_W}:{OUT_H}:flags=lanczos,setsar=1,format=yuv420p[v]")
    g = voice_gain(vo); vi = len([x for x in ins if x == "-i"]); ins += ["-i", vo]
    fc.append(f"[{vi}:a]{VOICE.format(g=g)},adelay={int(CARDL * 1000)}:all=1[vo]")
    fc.append(f"[vo]{''.join(aud)}amix=inputs={len(aud) + 1}:normalize=0:duration=longest,alimiter=limit=0.84:level=disabled,aformat=channel_layouts=stereo[a]")
    tmp = out.replace(".mp4", ".tmp.mp4")
    rr = run(["ffmpeg", "-loglevel", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", CRF, "-preset", PRESET, "-profile:v", "high", "-bf", "2", "-g", str(FPS // 2 * 2),
              "-r", str(FPS), "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{CARDL + D:.3f}", "-movflags", "+faststart", tmp])
    if rr.returncode: print(rr.stderr[-3000:]); sys.exit(1)
    os.replace(tmp, out); os.remove(gfx); print(out, round(dur(out), 2), "vo", round(D, 2), "gain", round(g, 2), flush=True)

if __name__ == "__main__":
    if sys.argv[1] == "chk":          # лист кадров графики: те же моменты, что SHOTS в chapters.py, в русских секундах
        ims = []
        for k, ts in CH.SHOTS.items():
            sp = spec_ru(k)
            for t in ts:
                tau = tmap.fwd(k, t); im = sp["gfx"](tau).resize((960, 540)); ImageDraw.Draw(im).text((8, 6), f"ch{k} RU {tau:.1f}", fill=(242, 194, 48)); ims.append(im)
        for k in CH.SPECS:
            for mk, a, b in spec_ru(k).get("stills", []):
                im = Image.new("RGB", (W, H), (60, 70, 60)); p = Image.open(mk()); im.paste(p, (0, 0), p); im = im.resize((960, 540)); ImageDraw.Draw(im).text((8, 6), f"ch{k} still RU {a:.1f}", fill=(242, 194, 48)); ims.append(im)
        im = Image.new("RGB", (W, H)); outro(84.0).save(f"{R}/chk/ru_outro.png")
        os.makedirs(f"{R}/chk", exist_ok=True)
        for p in range(0, len(ims), 12):
            part = ims[p:p + 12]; sh = Image.new("RGB", (3 * 960, ((len(part) + 2) // 3) * 540))
            for i, im in enumerate(part): sh.paste(im, (i % 3 * 960, i // 3 * 540))
            sh.save(f"{R}/chk/ru_gfx_{p // 12}.jpg", quality=84)
        print(len(ims), "MISS", sorted(ru_text.MISS))
    else:
        import time
        for c in sys.argv[1:]:
            need = [o[0] for o in spec_ru(int(c))["overlays"]]
            if os.path.exists(f"{R}/{'out_draft' if DRAFT else 'out'}_ru/ch{int(c):02d}.mp4") and not os.environ.get("FORCE"): print("skip", c); continue          # уже собрана (перезапуск цепочки)
            while not all(os.path.exists(f) for f in need): time.sleep(20)          # карты ещё рендерятся: ждать
            build(int(c))
