"""Крымское ханство: главы из ../layout.json (единственный источник окон). Карты — ../maps/out/<id>.mp4, ролики — ../clips/Rxx.mp4,
вставки — ../inserts/src/Vxx.(jpg|png) или cut/Vxx.png; пока файла нет, окно закрыто плашкой с подписью и пометкой «ВСТАВКА Vxx».
Надписи — часть описания после «||»; каждая привязана ко времени слов в озвучке (../timing.json, tok)."""
from gfxlib import *
from gfxlib import _load
import os, json, re, subprocess
R = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(R); cx = W // 2
GR = dict(color=GRAY, bold=False)
LAY = json.load(open(f"{C}/layout.json")); TIM = json.load(open(f"{C}/timing.json"))
LEAD = 1.0          # открытие: голос сдвинут на 1 с вступлением музыки (tools/coldopen_mix.py)
TAIL = 0.0          # фильм и так длиннее 20:00
def card(n): return [f"{C}/out/{f}" for f in sorted(os.listdir(f"{C}/out")) if f.startswith(f"crimea_chapter_{n:02d}_")][0]
def fdur(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout)

# ---------------------------------------------------------------- слова на экране -> время в озвучке
from num2words import num2words
def norm(s):
    s = re.sub(r"(\d)[  ](?=\d{3})", r"\1", s.lower().replace("́", "").replace("ё", "е"))
    s = re.sub(r"\d+", lambda m: " " + num2words(int(m.group()), lang="ru") + " ", s)
    return [w[:5] for w in re.findall(r"[а-яa-z]+", s)]
ROWS = {}
for n in range(13):
    sh = LEAD if n == 0 else 0.0; ROWS[n] = [(t + sh, norm(w)[0]) for w, t in TIM[str(n)]["tok"] if norm(w)]
def _eq(a, b): return a == b or (min(len(a), len(b)) >= 2 and (a.startswith(b) or b.startswith(a))) or (min(len(a), len(b)) >= 4 and a[:4] == b[:4])
def at(n, phrase, d=0.0, lo=0.0, hi=1e9):
    ws = norm(phrase); rw = ROWS[n]
    for i in range(len(rw) - len(ws) + 1):
        if lo - 0.5 <= rw[i][0] <= hi and all(_eq(rw[i + k][1], ws[k]) for k in range(len(ws))): return rw[i][0] + d
    raise KeyError(phrase)
# надпись -> произнесённые слова (числа и сокращения в голосе звучат иначе)
WORDS = {"XV ВЕКА": "пятнадцатого", "НАЧАЛО XV ВЕКА": "начале", "XVIII ВЕК": "восемнадцатом", "1441": "сорок первом", "25 ЛЕТ": "двадцать пять", "342 ГОДА": "триста сорок два",
         "20 МИНУТ": "двадцать минут", "МАЙ 1944": "мае", "1944": "сорок четвёртого", "1989": "восемьдесят девятого", "1783": "восемьдесят третьем", "1764": "шестьдесят четвёртом", "1784": "восемьдесят четвёртом",
         "1820": "двадцатом", "1736": "тридцать шестом", "1687": "восемьдесят седьмом", "1689": "восемьдесят девятом", "1711": "одиннадцатом", "1787": "восемьдесят седьмом", "1648": "сорок восьмом",
         "ПОЧТИ 200 000": "двухсот тысяч", "ОКОЛО 190 000": "ста девяноста", "8 АПРЕЛЯ": "восьмого апреля"}
NB = " "
def nbsp(s): s = re.sub(r"(\d) (?=\d{3})", r"\1" + NB, s); return re.sub(r"(\d) (?=(ЛЕТ|ГОДА|МИНУТ|АПРЕЛЯ))", r"\1" + NB, s)
def parse(txt):
    if "||" not in txt: return []
    return [nbsp(x.strip()) for x in re.split(r" · | → | ↔ | ← ", txt.split("||", 1)[1].strip()) if x.strip()]
def times(n, its, a, b, first_now=False):
    """секунда озвучки для каждой надписи: сама фраза, её начало или одно из длинных слов; иначе — поровну между соседями"""
    ts = []; cur = a - 0.4
    for s in its:
        t = None; ws = norm(WORDS.get(s.replace(NB, " "), s)); cands = [ws[:k] for k in range(len(ws), 1, -1)] + [[w] for w in ws if len(w) >= 4 or len(ws) == 1]
        for c in cands:
            try: t = at(n, " ".join(c), -0.12, max(cur + 0.3, a - 0.4), b - 0.3); break
            except KeyError: pass
        ts.append(t); cur = t if t is not None else cur
    for i, t in enumerate(ts):
        if t is None:
            p = max([x for x in ts[:i] if x is not None], default=a); q = min([x for x in ts[i + 1:] if x is not None], default=b - 0.6); k = sum(1 for x in ts[i:] if x is None) if q == b - 0.6 else 1
            ts[i] = p + (q - p) / (k + 1) if i else a + 0.15
    ts = [min(max(t, a + 0.1), b - 0.5) for t in ts]
    if first_now and ts: ts[0] = a + 0.12
    return ts

# ---------------------------------------------------------------- рисование
def wrap(s, maxc):
    if len(s) <= maxc: return [s]
    ws = s.split(" "); best = None
    for i in range(1, len(ws)):
        l1, l2 = " ".join(ws[:i]), " ".join(ws[i:])
        if best is None or abs(len(l1) - len(l2)) < abs(len(best[0]) - len(best[1])): best = (l1, l2)
    return list(best) if best else [s]
def tsize(s, wmax, top): return int(max(30, min(top, wmax / (max(1, len(s)) * 0.71))))
def column(d, t, x, its, ts, A, wmax, y0=None, big=150, ghost=0.0):
    """колонка по центру: первая строка крупно, последняя на плашке, остальные серым"""
    rows = []
    for i, s in enumerate(its):
        kind = "T" if i == 0 else ("P" if i == len(its) - 1 and len(its) >= 3 else "G")
        if len(its) == 2 and i == 1: kind = "P"
        top = big if kind == "T" else (60 if kind == "P" else 46)
        ls = wrap(s, 30 if kind == "T" else 38) if len(s) > 26 else [s]; size = min(tsize(l, wmax, top) for l in ls)
        for l in ls: rows.append((kind, l, size, ts[i], size * (1.3 if kind == "T" else 2.3 if kind == "P" else 1.9)))
    tot = sum(r_[4] for r_ in rows); y = (y0 if y0 is not None else 540) - tot / 2
    for kind, l, size, t0, hh in rows:
        a = max(r(t, t0), ghost) * A; yy = y + hh / 2
        if kind == "T": text(d, x, yy, l, size, a, sp=max(2, size // 14), dy=18)
        elif kind == "P": plaque(d, x, yy, l, size, a, sp=max(2, size // 9))
        else: text(d, x, yy, l, size, a, sp=max(2, size // 9), **GR)
        y += hh
def fade(t, a, b): return min(1.0, max(0.0, (b - t) / 0.25))
def asp(name): o = _load(name); return o.width / o.height
def framed(im, name, x, y, h, a):
    o = _load(name); w = int(o.width * h / o.height)
    if a > 0: ImageDraw.Draw(im).rectangle([x - w / 2 - 6, y - h / 2 - 6, x + w / 2 + 6, y + h / 2 + 6], fill=col(WHITE, a))
    obj(im, name, x, y, h=h, a=a)
def have(name):
    try: _load(name); return True
    except KeyError: return False

GHOST = 0.3          # плашка не бывает пустым экраном: строки видны с первого кадра тускло и загораются, когда звучат
G = {}
def mk_plate(n, a, b, i, txt):
    its = parse(txt); ts = times(n, its, a, b, first_now=True)
    def f(im, d, t): column(d, t, cx, its, ts, fade(t, a, b) * r(t, a, 0.25), 1650, ghost=GHOST)
    G[(n, a)] = f
PHOTO = {"V02", "V07"}          # фото во весь кадр, подпись на плашке внизу
DOC = {"V10", "V18", "V17"}                  # страница в белой рамке слева, подписи справа
MISSING = set()
def mk_ins(n, a, b, i, txt):
    its = parse(txt); ts = times(n, its, a, b)
    if not have(i):          # плашка, пока нет файла
        MISSING.add(i)
        def f(im, d, t):
            A = fade(t, a, b) * r(t, a, 0.25); column(d, t, cx, its, ts, A, 1650, ghost=GHOST)
            text(d, 60, 1040, f"ВСТАВКА {i} — ЖДЁТ ФАЙЛ", 22, A, anchor="l", sp=4, **GR)
        G[(n, a)] = f; return
    def f(im, d, t):
        A = fade(t, a, b) * r(t, a, 0.3)
        if i in PHOTO:
            photo(im, i, A); d = ImageDraw.Draw(im); vis = [k for k in range(len(its)) if t >= ts[k]]
            if vis: plaque(d, cx, 970, its[vis[-1]], 44 if len(its[vis[-1]]) < 30 else 34, r(t, ts[vis[-1]]) * A, sp=5)
        elif not its: obj(im, i, cx, 540, h=min(980, int(1700 / asp(i))), a=A)
        elif asp(i) > 1.25:
            obj(im, i, cx, 400, h=min(600, int(1400 / asp(i))), a=A); d = ImageDraw.Draw(im); column(d, t, cx, its, ts, A, 1600, y0=880, big=64)
        else:
            h = min(940, int(720 / asp(i)), int(_load(i).height * 1.45)); (framed if i in DOC else obj_)(im, i, 540, 540, h, A); d = ImageDraw.Draw(im); column(d, t, 1340, its, ts, A, 800, big=110)
    G[(n, a)] = f
def obj_(im, name, x, y, h, a): obj(im, name, x, y, h=h, a=a)
def mk_outro(n, a, b):
    def f(im, d, t):
        A = min(1.0, max(0.0, (b - t) / 1.2))
        text(d, cx, 360, "ПАНТЕОН", 150, A * r(t, a + 0.3), sp=14)
        text(d, cx, 620, "ЭТО БЫЛО КРЫМСКОЕ ХАНСТВО ЗА ДВАДЦАТЬ МИНУТ", 36, A * r(t, at(12, "Это было Крымское")), sp=4, **GR)
        plaque(d, cx, 780, "ПОДПИСЫВАЙТЕСЬ", 60, A * r(t, at(12, "подписывайтесь", -0.1)), sp=7)
        text(d, cx, 900, "КАКУЮ ЦИВИЛИЗАЦИЮ РАЗОБРАТЬ СЛЕДУЮЩЕЙ?", 34, A * r(t, at(12, "какую цивилизацию")), sp=4, **GR)
    G[(n, a)] = f

# ---------------------------------------------------------------- подписи на роликах, титул
def cap(key, line, size=40, y=960, sp=3):
    def mk():
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sz = size if len(line) <= 40 else 34; f = font(True, sz); px, py = sz * 0.45, sz * 0.32; w = tw(d, line, f, sp)
        d.rectangle([cx - w / 2 - px, y - sz * 0.6 - py, cx + w / 2 + px, y + sz * 0.6 + py], fill=WHITE + (255,)); xx = cx - w / 2
        for ch in line: d.text((xx, y - sz * 0.6), ch, font=f, fill=BG + (255,)); xx += d.textlength(ch, font=f) + sp
        p = f"{R}/tmp/cap_{key}.png"; im.save(p); return p
    return mk
def title_still():
    def mk():
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.linear_gradient("L").resize((W, 520)); m = Image.new("L", (W, H), 0); m.paste(g.point(lambda v: int(v * 0.85)), (0, H - 520))
        im.paste(BG + (255,), (0, 0), m); d = ImageDraw.Draw(im); f = font(True, 130); s = "КРЫМСКОЕ ХАНСТВО"; w = tw(d, s, f, 8); x = cx - w / 2
        for ch in s: d.text((x, 740), ch, font=f, fill=WHITE + (255,)); x += d.textlength(ch, font=f) + 8
        f2 = font(True, 56); s2 = "ЗА 20 МИНУТ"; w = tw(d, s2, f2, 16); x = cx - w / 2
        for ch in s2: d.text((x, 920), ch, font=f2, fill=ACC + (255,)); x += d.textlength(ch, font=f2) + 16
        p = f"{R}/tmp/title.png"; im.save(p); return p
    return mk
def clip_caps(n, a, b, txt, k):
    its = parse(txt)
    if n == 0: its = [x for x in its if x.replace(NB, " ") != "20 МИНУТ"]          # это скажет титул
    ts = times(n, its, a, b); out = []
    for j in range(1, len(ts)): ts[j] = min(max(ts[j], ts[j - 1] + 0.7), b - 0.8)          # быстрый перечень: каждая подпись держится не меньше 0,7 с
    for j in range(len(ts) - 2, -1, -1): ts[j] = max(min(ts[j], ts[j + 1] - 0.7), a + 0.1)
    for j, s in enumerate(its):
        t1 = ts[j + 1] - 0.05 if j + 1 < len(its) else b - 0.15
        if t1 - ts[j] > 0.6: out.append((cap(f"c{n:02d}_{k}_{j}", s), ts[j], t1))
    return out

# ---------------------------------------------------------------- окна
SLOW = 0.92          # самое большее замедление ролика без заметной «вязкости»
FLEX = ("INS", "PLATE")
def segs_of(n):
    """окна главы; открытие сдвинуто на LEAD. Если ролик короче окна больше, чем закрывает замедление, окно ужимается за счёт соседней плашки или вставки"""
    ss = [list(s) for s in LAY[str(n)]["segs"]]
    if n == 0:
        for s in ss: s[0] += LEAD; s[1] += LEAD
        ss[0][0] = 0.0
    for k, s in enumerate(ss):
        if s[2] != "CLIP": continue
        F = fdur(f"{C}/clips/{s[3]}.mp4") - 0.05; need = (s[1] - s[0]) - F / SLOW
        if need <= 0: continue
        if k and ss[k - 1][2] in FLEX and ss[k - 1][1] - ss[k - 1][0] - need > 2.5: ss[k - 1][1] += need; s[0] += need
        elif k + 1 < len(ss) and ss[k + 1][2] in FLEX and ss[k + 1][1] - ss[k + 1][0] - need > 2.5: ss[k + 1][0] -= need; s[1] -= need
    return ss
SHOWS = {}          # ролик -> все его показы по фильму (по порядку), чтобы повторы брали разные куски
for n in range(13):
    for s in segs_of(n):
        if s[2] == "CLIP": SHOWS.setdefault(s[3], []).append((n, s[0], s[1]))
def clip_use(nm, n, a, b):
    f = f"{C}/clips/{nm}.mp4"; F = fdur(f) - 0.05; L = b - a; sh = SHOWS[nm]; j = [k for k, x in enumerate(sh) if x[0] == n and abs(x[1] - a) < 0.01][0]
    if F >= L: return f, (F - L) * (j / (len(sh) - 1) if len(sh) > 1 else 0.0), 1.0
    return f, 0.0, max(0.85, F / L)          # короче окна: медленнее (не больше 15 %); остаток — стоп-кадр
MAPN = {}
def map_clip(i):
    MAPN[i] = MAPN.get(i, 0) + 1; nm = i if MAPN[i] == 1 else f"{i}_{MAPN[i]}"; return f"{C}/maps/out/{nm}.mp4"
def spec(n):
    segs = segs_of(n); ov = []; wins = []; stills = []
    for k, (a, b, kind, i, txt) in enumerate(segs):
        if kind == "MAP": ov.append((map_clip(i), a, b, False, 0.0, 1.0))
        elif kind == "CLIP": f, ss, sp = clip_use(i, n, a, b); ov.append((f, a, b, True, ss, sp)); stills += clip_caps(n, a, b, txt, k)
        else:
            (mk_outro(n, a, b) if kind == "CARD" else mk_plate(n, a, b, i, txt) if kind == "PLATE" else mk_ins(n, a, b, i, txt)); wins.append((a, b))
    if n == 0: stills.append((title_still(), at(0, "у нас двадцать", -0.3), segs[-1][1]))
    def gfx(t):
        im, d = blank()
        for a, b in wins:
            if a <= t < b: G[(n, a)](im, d, t)
        return im
    return dict(n=n, gfx=gfx, gfx_windows=wins, overlays=ov, stills=stills, card=card(n) if n else None, fade_out=1.2 if n == 12 else 0.5,
                dur=(LAY["12"]["dur"] + TAIL) if n == 12 else 0, vo=f"{C}/vo_ru/co00.wav" if n == 0 else None, music=music_piece(n))
# музыка глав: три трека Suno (music_prompts_ru.md); кусок = карточка + глава, с указанной секунды трека; повторы кусков разнесены по фильму
TRK = {"A": "Throne_of_the_Steppe", "B": "The_Raid", "C": "Between_Empires"}
MUSIC = {1: ("A", 0), 2: ("A", 88), 4: ("A", 172), 7: ("A", 260), 3: ("B", 0), 5: ("B", 96), 6: ("B", 205), 9: ("B", 30),
         8: ("C", 0), 10: ("C", 88), 11: ("C", 185), 12: ("C", 228)}
def music_piece(n):
    if n not in MUSIC: return None
    k, off = MUSIC[n]; src = f"{C}/music/{TRK[k]}.wav"
    if not os.path.exists(src): return None
    L = fdur(f"{C}/vo_ru/vo{n:02d}.wav") + 3.5 + 0.3; out = f"{R}/tmp/mus{n:02d}.wav"
    if not os.path.exists(out) or abs(fdur(out) - L) > 0.05:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(off), "-t", f"{L:.3f}", "-i", src, "-ar", "48000", out], check=True)
    return (out, None, None)
os.makedirs(f"{R}/tmp", exist_ok=True)
class _S(dict):
    def __missing__(s, k):
        MAPN.clear()
        for m in range(k): [map_clip(x[3]) for x in LAY[str(m)]["segs"] if x[2] == "MAP"]          # какой это показ карты
        s[k] = spec(k); return s[k]
SPECS = _S()
if __name__ == "__main__":      # проверка: всё найдено; листы плашек и вставок (по два момента) и подписей
    os.makedirs("/tmp/chk", exist_ok=True); ims = []
    for n in range(13):
        s = SPECS[n]; print(n, len(s["overlays"]), "ролики+карты", len(s["stills"]), "подписи", len(s["gfx_windows"]), "плашки/вставки",
                            "нет файлов:", [o[0] for o in s["overlays"] if not os.path.exists(o[0])], [(round(o[1], 2), round(o[2], 2), o[5]) for o in s["overlays"] if o[5] != 1.0])
        for a, b in s["gfx_windows"]:
            for q in (0.5, 0.96):
                t = a + (b - a) * q - (0.3 if q > 0.9 else 0); im = s["gfx"](t).resize((480, 270)); ImageDraw.Draw(im).text((4, 3), f"ch{n} {t:.1f}", fill=(255, 255, 0)); ims.append(im)
    print("вставки ждут файла:", sorted(MISSING))
    for k in range(0, len(ims), 48):
        part = ims[k:k + 48]; S = Image.new("RGB", (8 * 480, ((len(part) + 7) // 8) * 270))
        for j, im in enumerate(part): S.paste(im, (j % 8 * 480, j // 8 * 270))
        S.save(f"/tmp/chk/plates_{k // 48}.jpg", quality=85)
