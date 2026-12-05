"""Холодное открытие русской версии (54 с): те же ролики, время по русской озвучке vo_ru/vo00.wav, текст по-русски, без знака Ages in Minutes.
R03 идёт дольше (9,7 с из 10), R04 начинается позже, чтобы его хватило на окно при замедлении не больше 10 %. → gfx_ru.mp4"""
import sys, os
sys.argv_saved = sys.argv; sys.argv = ["x", "none"]
import coldopen as E
sys.argv = sys.argv_saved
from coldopen import *
from PIL import Image, ImageDraw
E.DUR = DUR = 54.0; E.T_TITLE = T_TITLE = 48.6
E.SEG = [("R01", 0.0, 0.0, 9.97, True, 1.0), ("R05", 0.0, 9.97, 16.68, True, 1.0), ("R02", 0.0, 16.68, 22.34, True, 1.0), ("R03", 0.0, 22.34, 32.0, True, 1.0),
         ("R04", 0.0, 32.0, 48.28, True, 0.92), ("MAP", 0.0, 48.28, 54.0, False, 1.0)]
_RI = E.Reader.__init__
def _ri(s, name, ss, n, sp=1.0):
    _RI(s, name, ss, n, sp)
    if name == "MAP":
        s.p.kill(); f = f"{HERE}/../maps/out_ru/00_cold_open.mp4"; ss = min(ss, 4.9)
        s.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", str(ss), "-i", f, "-vf", f"fps={FPS},scale={W}:{H},setsar=1", "-frames:v", str(n + 3), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
E.Reader.__init__ = _ri
LINES = [(0.15, 5.3, "1021 ГОД", "НЬЮФАУНДЛЕНД"), (5.6, 10.1, "БУРЯ НА СОЛНЦЕ ОСТАВИЛА МЕТКУ ВНУТРИ СТВОЛА", None),
         (10.55, 13.75, "У ЖИТЕЛЕЙ ЭТИХ КРАЁВ ЖЕЛЕЗНЫХ ТОПОРОВ НЕ БЫЛО", None), (14.1, 16.2, "ЭТОТ ПРИПЛЫЛ ИЗ ГРЕНЛАНДИИ", None),
         (16.65, 21.95, "ВИКИНГИ ОХРАНЯЛИ ИМПЕРАТОРА", "КОНСТАНТИНОПОЛЬ"), (22.3, 29.35, "БОЛЬШЕ 14 000 СЕРЕБРЯНЫХ МОНЕТ", "ШВЕДСКИЙ ОСТРОВ"),
         (29.75, 35.95, "КРЕСТЬЯНЕ ИЗ КРАЁВ, ГДЕ НЕ БЫЛО НАСТОЯЩИХ ГОРОДОВ", "И ПОЧТИ НЕ БЫЛО КНИГ")]
LIST = [(38.45, 41.7, "ТОРГОВЦЫ, КОТОРЫЕ, ВЕРОЯТНО, ДАЛИ ИМЯ РУСИ"), (41.75, 44.7, "ОСТРОВ, КОТОРЫЙ МЕНЯЕТ БОГОВ ПО ЗАКОНУ"), (44.75, 48.1, "ПЕРВЫЕ ЕВРОПЕЙЦЫ, ПОСТРОИВШИЕ ДОМ В АМЕРИКЕ")]
def fitsize(d, s, size, sp, wmax=1760):
    while size > 30 and tw(d, s, font(True, size), sp) > wmax: size -= 2
    return size
def frame(t):
    im = base(t).convert("RGBA"); ov = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); cx = W // 2
    for t0, t1, s1, s2 in LINES:
        a = win(t, t0, t1, fi=0.25, fo=0.25)
        if a > 0:
            text(d, cx, 930 if s2 else 960, s1, fitsize(d, s1, 54, 3), a, sp=3)
            if s2: text(d, cx, 1010, s2, 32, a * r(t, t0 + 1.2), sp=6, color=LIGHT, bold=False)
    a = win(t, 36.4, 38.3)
    if a > 0: text(d, cx, 940, "В БЛИЖАЙШИЕ ДВАДЦАТЬ МИНУТ", 70, a * r(t, 36.5), sp=2)
    for k, (t0, t1, s) in enumerate(LIST):
        a = win(t, t0, t1, fi=0.25, fo=0.25)
        if a > 0:
            sz = fitsize(d, s, 50, 3, 1560); f = font(True, sz); w = tw(d, s, f, 3); x0 = cx - (96 + w) / 2
            text(d, x0, 950, f"0{k + 1}", sz, a, anchor="l", color=LIGHT); text(d, x0 + 96, 950, s, sz, a, anchor="l", sp=3)
    a = win(t, T_TITLE, 99, fi=0.01)
    if a > 0:
        text(d, cx, 430, "ВИКИНГИ", 190, a * r(t, T_TITLE + 0.15), sp=10)
        text(d, cx, 600, "ЗА 20 МИНУТ", 60, a * r(t, T_TITLE + 0.9), sp=14, color=GRAY, bold=False)
        X0, X1, Y = 160, 1760, 840; ta = a * r(t, T_TITLE + 0.4)
        d.line([(X0, Y), (X1, Y)], fill=DIM + (int(255 * ta),), width=3)
        g = ease((t - T_TITLE - 0.6) / 1.4)
        if g > 0: d.rectangle([X0, Y - 7, X0 + (X1 - X0) * g, Y + 7], fill=ACC + (int(255 * ta),))
        text(d, X0, Y + 44, "793", 26, ta, anchor="l", color=ACC, bold=False); text(d, X1, Y + 44, "1066", 26, ta, anchor="r", color=ACC, bold=False)
    return Image.alpha_composite(im, ov).convert("RGB")
if __name__ == "__main__":
    if sys.argv[1] == "still":
        ims = []
        for s in sys.argv[2:]:
            E._rd.clear(); ims.append(frame(float(s)).resize((640, 360)))
        sh = Image.new("RGB", (640 * 4, 360 * ((len(ims) + 3) // 4)))
        for j, im in enumerate(ims): sh.paste(im, (j % 4 * 640, j // 4 * 360))
        sh.save(f"{HERE}/test_ru.jpg", quality=88)
    else:
        n = int(round(DUR * FPS)); out = f"{HERE}/gfx_ru.mp4"
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                              "-c:v", "libx264", "-crf", "14", "-preset", "veryfast", "-pix_fmt", "yuv420p", out + ".tmp.mp4"], stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(frame(i / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(out + ".tmp.mp4", out)
