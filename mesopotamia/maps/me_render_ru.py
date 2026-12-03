"""Русские клипы карт: те же сцены me_scenes.py, время пересчитано на русскую озвучку, подписи — из me_labels_ru.py.
Окна берутся из ../layout_ru.json. Время сцены: кадр русской главы τ → английская секунда t = W⁻¹(τ) (кусочно-линейно
по границам сегментов раскладки и началам абзацев; сегменты обеих раскладок совпадают один к одному).
usage: python3 me_render_ru.py list | json | sheet tag [prefixes] | render names...   → out_ru/*.mp4, ../maps_ru.json"""
import sys, os, json, re, time
HERE = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(HERE)
import me_scenes as M, engine, ro_base, me_base
from me_labels_ru import LBL
MISS = set()
def tr(s):
    if s in LBL: return LBL[s]
    if re.search("[A-Z]{2}", s): MISS.add(s)
    return s
for mod in (engine, ro_base, me_base, M):
    if hasattr(mod, "text_spaced"):
        f0 = mod.text_spaced; setattr(mod, "text_spaced", (lambda f0: lambda d, xy, txt, *a, **k: f0(d, xy, tr(txt), *a, **k))(f0))
    if hasattr(mod, "text_w"):
        g0 = mod.text_w; setattr(mod, "text_w", (lambda g0: lambda txt, *a, **k: g0(tr(txt), *a, **k))(g0))
LE = json.load(open(f"{E}/layout.json")); LR = json.load(open(f"{E}/layout_ru.json"))
TE = json.load(open(f"{E}/timing.json")); TR = json.load(open(f"{E}/timing_ru.json"))
def paras(path):
    t = open(path).read(); ch = {}
    for s in re.split(r"^### ", t, flags=re.M)[1:]:
        title, body = s.split("\n", 1); m = re.match(r"(\d+)\.", title); k = int(m.group(1)) if m else "o"
        ch[k] = [re.sub(r"\[[^\]]+\]\s*", "", p).strip() for p in body.strip().split("\n\n")]
    ch[12] += ch.pop("o"); return ch
def pstarts(rows, P):
    out = {}; pi = 0; pos = 0
    for r in rows:
        while P[pi].find(r["text"][:25], pos) < 0: pi += 1; pos = 0
        pos = P[pi].find(r["text"][:25], pos) + 1; out.setdefault(pi, r["start"])
    return out
PE, PR = paras(f"{E}/script.md"), paras(f"{E}/script_ru.md")
SKIP = {(4, 1)}
def prows(k):
    def grp(rows, P):
        out = {}; pi = 0; pos = 0
        for r in rows:
            while P[pi].find(r["text"][:25], pos) < 0: pi += 1; pos = 0
            pos = P[pi].find(r["text"][:25], pos) + 1; out.setdefault(pi, []).append(r)
        return out
    a, b = grp(TE[str(k)]["rows"], PE[k]), grp(TR[str(k)]["rows"], PR[k]); return {p: (a[p], b.get(p, [])) for p in a}
WARP = {}
for k in range(13):
    se, sr = LE[str(k)]["segs"], LR[str(k)]["segs"]; assert len(se) == len(sr)
    pts = [(a[0], b[0]) for a, b in zip(se, sr)] + [(LE[str(k)]["dur"], LR[str(k)]["dur"])]
    ae, ar = pstarts(TE[str(k)]["rows"], PE[k]), pstarts(TR[str(k)]["rows"], PR[k])
    pts += [(ae[p], ar[p]) for p in ae if p in ar and all(abs(ae[p] - x) > 0.4 for x, _ in pts)]
    # начала и концы фраз в абзацах с одинаковым числом фраз (кроме абзаца легенды о Саргоне: там фразы разбиты иначе)
    for p, (re_, rr_) in prows(k).items():
        if len(re_) == len(rr_) and (k, p) not in SKIP:
            for x, y in zip(re_, rr_):
                for u, v in ((x["start"], y["start"]), (x["end"], y["end"])):
                    if all(abs(u - q) > 0.25 for q, _ in pts): pts.append((u, v))
    pts.sort(); mono = []
    for x, y in pts:
        if not mono or (x > mono[-1][0] + 1e-3 and y > mono[-1][1] + 1e-3): mono.append((x, y))
    WARP[k] = mono
def inv(k, tau):
    p = WARP[k]
    if tau <= p[0][1]: return p[0][0] + (tau - p[0][1])
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if tau <= y1: return x0 + (x1 - x0) * (tau - y0) / (y1 - y0)
    return p[-1][0] + (tau - p[-1][1])
# слова-привязки подписей: английское слово из word(ch, фраза, слово) → русские слова озвучки (берётся ближайшее по времени)
RUW = {"5000": ["пятому"], "some of": ["одной из самых"], "Mesopotamia": ["месопотамией"], "between the rivers": ["междуречьем"], "Persian": ["персидский"], "mostly": ["почти вся"],
 "Tigris": ["тигр"], "the Euphrates": ["евфрат"], "Egypt": ["египетскими", "египет"], "Kish": ["киш"], "Lagash": ["лагаш"], "Nippur": ["ниппур"], "Umma": ["умма"], "Assyria": ["ассирия"], "Babylon": ["вавилон"], "Mitanni": ["митанни"], "the Hittites": ["хетты"], "the oldest": ["древнейшая"], "goddess": ["богини"], "one of them": ["один из них"], "sky god": ["бога неба"],
 "to keep": ["для отчетности"], "a strip": ["полоса"], "called": ["гуэдена"], "built Uruk": ["строителя"], "the hero": ["героем"], "Sumerian": ["по-шумерски"], "but not": ["но единой"],
 "again": ["нарушает"], "Akkad": ["аккад"], "Sumer": ["шумер"], "answer": ["подчиняются"], "north and south": ["север и юг"], "Lugalzagesi": ["лугальзагеси"], "leads him": ["приводит"],
 "the gate": ["к воротам"], "Gutians": ["гутии"], "cupbearer": ["виночерпием"], "king": ["садится"], "Elam": ["элама"], "Iran": ["иранских"], "sacks": ["разоряет"], "Amorites": ["амореи"],
 "about a hundred": ["около ста"], "and back": ["и обратно"], "in a single": ["за один день"], "ran from": ["сбегал"], "Ur": ["ур"], "a god": ["богом"], "the price": ["зерно дорожает"],
 "all of": ["весь юг"], "its capital": ["столицей"], "1158": ["тысяча сто"], "Elam raids": ["элам совершает"], "the Kassite": ["касситской"], "in Akkadian": ["аккадской клинописью"],
 "write to": ["в письмах"], "more than four": ["больше четырехсот"], "the longest": ["дольше любой"], "Kassites": ["касситы"], "but in Iran": ["а в иране"], "not in Iraq": ["не в ираке"],
 "three thousand": ["три тысячи"], "Shutruk": ["шутрук"], "and the law": ["и стелу с законами"], "carries": ["увозит трофеи"], "the victory": ["победную"], "1595": ["тысяча пятьсот"],
 "Mursili": ["мурсили"], "marches": ["приходит"], "the statue": ["статую"], "Louvre": ["лувре"], "Nimrud": ["нимруд"], "900s": ["с конца десятого"], "almost": ["почти каждый"],
 "tribute": ["взял дань"], "Lachish": ["лахиш"], "Sennacherib": ["синаххериб"], "invades": ["вторгается"], "Israel": ["израильское"], "destroyed": ["исчезло"], "the ten": ["десятью"],
 "Assyrians": ["ассирийцы"], "over two": ["за два с половиной"], "some four": ["около четырех"], "Ashur": ["ашшур"], "631": ["шестьсот тридцать"], "Nineveh": ["нинев"],
 "of the ancient": ["древнего"], "the greatest": ["величайшая"], "from the Nile": ["от нила"], "to the mountains": ["до гор"], "Babylonians": ["вавилоняне"], "Medes": ["мидяне"],
 "burns": ["сжигают"], "storms": ["штурмуют"], "Enkidu": ["энкиду"], "never": ["бессмертия", "своих царей", "никогда"], "Arabia": ["аравии"], "Belshazzar": ["валтасара"], "an oasis": ["оазисе"],
 "ten years": ["десять лет"], "539": ["пятьсот тридцать"], "Cyrus": ["кир"], "defeats": ["разбивает"], "opens": ["открывает"], "destroys": ["разрушает"], "takes its": ["угоняет"],
 "605": ["шестьсот пятого"], "Nebuchadnezzar": ["навуходоносоре"], "331": ["триста тридцать первом"], "Alexander": ["александр"], "June": ["в июне"], "dies": ["умирает здесь"],
 "Seleucia": ["селевкию"], "slowly": ["постепенно"]}
NRM = lambda s: s.lower().replace("\u0301", "").replace("ё", "е")
def fwd(k, t):
    p = WARP[k]
    if t <= p[0][0]: return p[0][1] + (t - p[0][0])
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        if t <= x1: return y0 + (y1 - y0) * (t - x0) / (x1 - x0)
    return p[-1][1] + (t - p[-1][0])
WMISS = []
_word0 = me_base.word
def word_ru(ch, phrase, w):
    te = _word0(ch, phrase, w); guess = fwd(ch, te); best = None
    for r in TR[str(ch)]["rows"]:
        if r["end"] < guess - 6 or r["start"] > guess + 6: continue
        txt = NRM(r["text"])
        for cand in RUW.get(w, []):
            for m in re.finditer(r"(?<![а-я])" + re.escape(cand), txt):
                tr_ = r["start"] + (r["end"] - r["start"]) * m.start() / max(1, len(txt))
                ws = [s for x, s, e in TR[str(ch)]["asr"] if abs(s - tr_) < 0.6 and x]
                if ws: tr_ = min(ws, key=lambda s: abs(s - tr_))
                if best is None or abs(tr_ - guess) < abs(best - guess): best = tr_
    if best is None: WMISS.append((ch, w)); return te
    return inv(ch, best)
me_base.word = word_ru; M.word = word_ru
WR = {}
for ch, v in LR.items():
    for s in v["segs"]:
        if s[2] == "MAP": WR.setdefault((s[3], int(ch)), []).append((s[0], s[1]))
def ru_win(n, sc): i = n.split("_")[0]; w = WR[(i, sc.ch)]; return min(a for a, b in w), max(b for a, b in w), w
def render(n, outdir):
    sc = M.SC[n]; t0r, t1r, _ = ru_win(n, sc); N = int(round((t1r - t0r) * engine.FPS))
    final = os.path.join(outdir, n + ".mp4"); tmp = final[:-4] + ".tmp.mp4"
    import subprocess
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{engine.W}x{engine.H}", "-r", str(engine.FPS), "-i", "-",
                          "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-an", tmp], stdin=subprocess.PIPE)
    sc.frame(0.0); prev = (None, None)
    for j in range(N):
        t = min(max(inv(sc.ch, t0r + j / engine.FPS) - sc.t0, 0.0), sc.dur)
        sig = sc.sig(t)
        if sig is not None and sig == prev[0]: p.stdin.write(prev[1]); continue
        b = sc.frame(t).tobytes(); prev = (sig, b); p.stdin.write(b)
    p.stdin.close(); assert p.wait() == 0; os.rename(tmp, final)
def clear(s_): s_.masks = {}; s_._cam = None; s_.base = None; s_.rmask = None; s_.rm = None; s_.lm = None; s_.desert = None; s_._plan = None
if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "list":
        for n, sc in M.SC.items(): a, b, _ = ru_win(n, sc); print(f"{n:24s} ch{sc.ch:02d} RU {a:6.1f}-{b:6.1f} ({b - a:5.1f} s)  EN {sc.dur:5.1f} s")
    elif mode == "json":
        json.dump({n: dict(ch=sc.ch, t0=ru_win(n, sc)[0], t1=ru_win(n, sc)[1], id=n.split("_")[0], windows=ru_win(n, sc)[2]) for n, sc in M.SC.items()}, open(f"{E}/maps_ru.json", "w"), indent=1)
    elif mode == "sheet":
        from PIL import Image, ImageDraw
        pref = sys.argv[3:]; ims = []
        for n, sc in M.SC.items():
            if pref and not any(n.startswith(q) for q in pref): continue
            sc.frame(0.0)
            for a, b in ru_win(n, sc)[2]:
                tau = a + (b - a) * 0.95; t = min(max(inv(sc.ch, tau) - sc.t0, 0), sc.dur)
                im = sc.frame(t).resize((960, 540), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 380, 22], fill=(17, 17, 17)); d.text((6, 5), f"{n} ch{sc.ch} RU {tau:5.1f}", fill=(255, 255, 255)); ims.append(im)
            clear(sc)
        sh = Image.new("RGB", (2 * 960, ((len(ims) + 1) // 2) * 540), (17, 17, 17))
        for i, im in enumerate(ims): sh.paste(im, (i % 2 * 960, i // 2 * 540))
        os.makedirs(f"{HERE}/test_ru", exist_ok=True); sh.save(f"{HERE}/test_ru/sheet_{sys.argv[2]}.jpg", quality=86)
    else:
        os.makedirs(f"{HERE}/out_ru", exist_ok=True)
        for n in sys.argv[2:]: t = time.time(); render(n, f"{HERE}/out_ru"); clear(M.SC[n]); print(n, round(time.time() - t, 1), flush=True)
    if MISS: print("NOT TRANSLATED:", sorted(MISS))
    if WMISS: print("WORD NOT FOUND:", sorted(set(WMISS)))
