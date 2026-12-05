"""Русская версия «Викингов» для «Пантеона»: те же главы, что chapters.py, на русской озвучке (vo_ru/).
Карты — maps/out_ru (окна ../maps_ru.json), ролики — ../clips_ru.json, вставки и текстовые кадры — английские окна через tools/tmap_ru.fwd,
плашки на роликах — русским текстом озвучки, музыка глав — ../music_ru/NN.wav (tools/music_ru.py), в конце гл. 12 — аутро «ПАНТЕОН»."""
import os, sys, json
R = os.path.dirname(os.path.abspath(__file__)); C = os.path.dirname(R)
sys.path.insert(0, f"{C}/tools")
import chapters as E
from tmap_ru import fwd, inv
from gfxlib import *
cx = W // 2
MAPS = json.load(open(f"{C}/maps_ru.json")); CL = json.load(open(f"{C}/clips_ru.json"))["clips"]
WORDS = {n: json.load(open(f"{C}/asr_ru/vo{n:02d}.json")) for n in range(13)}
def at(n, phrase, d=0.0):
    """начало фразы в русской озвучке главы n (по словам распознавания; сравнение по первым 5 буквам)"""
    ws = [w["w"].strip(" .,!?«»—:;").lower().replace("ё", "е") for w in WORDS[n]]; q = [x[:5] for x in phrase.lower().replace("ё", "е").split()]
    for i in range(len(ws) - len(q) + 1):
        if all(ws[i + k][:5] == q[k] for k in range(len(q))): return WORDS[n][i]["s"] + d
    import unicodedata          # запасной путь: строка озвучки, где есть фраза; позиция внутри строки — пропорционально числу букв
    nrm = lambda x: "".join(c for c in unicodedata.normalize("NFD", x.lower().replace("ё", "е")) if unicodedata.category(c) != "Mn")
    for r_ in ROWS[str(n)]["rows"]:
        tx = nrm(r_["text"]); k = tx.find(nrm(phrase))
        if k >= 0: FALLBACK.append((n, phrase)); return r_["start"] + (r_["end"] - r_["start"]) * k / max(1, len(tx)) + d
    raise KeyError((n, phrase))
ROWS = json.load(open(f"{C}/timing_ru.json")); FALLBACK = []
def card(n): return [f"{C}/out/{f}" for f in sorted(os.listdir(f"{C}/out")) if f.startswith(f"vikings_ru_chapter_{n:02d}_")][0]
def F(n, t): return round(fwd(n, t), 3)

# ---------------------------------------------------------------- текстовые кадры гл. 1 и 6: английская анимация, время через inv, слова по-русски
TXT = {"START WITH THE WORD": "НАЧНЁМ СО СЛОВА", "A PERSON WHO GOES ON AN EXPEDITION OVERSEAS": "ЧЕЛОВЕК, КОТОРЫЙ ОТПРАВИЛСЯ В ЗАМОРСКИЙ ПОХОД",
       "THE EXPEDITION ITSELF": "САМ ПОХОД", "NOT A NATION": "НЕ НАРОД", "AN ACTIVITY": "ЗАНЯТИЕ",
       "THREE LAYERS": "ТРИ СЛОЯ", "THE JARLS": "ЯРЛЫ", "THE CHIEFTAINS AT THE TOP": "ВОЖДИ — НАВЕРХУ", "THE FREE FARMERS": "СВОБОДНЫЕ ЗЕМЛЕДЕЛЬЦЫ",
       "IN THE MIDDLE": "ПОСЕРЕДИНЕ", "THE THRALLS": "ТРЭЛИ", "SLAVES": "РАБЫ", "MANY OF THE CAPTIVES FROM THE RAIDS END UP HERE": "МНОГИЕ ПЛЕННИКИ ИЗ НАБЕГОВ ОКАЗЫВАЮТСЯ ЗДЕСЬ",
       "THE THING": "ТИНГ", "AN OPEN-AIR ASSEMBLY": "СОБРАНИЕ ПОД ОТКРЫТЫМ НЕБОМ", "NO WRITTEN LAW": "ПИСАНОГО ЗАКОНА НЕТ", "A LAWSPEAKER": "ЗАКОНОГОВОРИТЕЛЬ",
       "HOLDS IT IN HIS HEAD AND RECITES IT ALOUD": "ДЕРЖИТ ЕГО В ГОЛОВЕ И ПРОИЗНОСИТ ВСЛУХ", "THEIR GODS ARE MANY": "БОГОВ У НИХ МНОГО", "ODIN": "ОДИН",
       "GOD OF WAR AND WISDOM": "БОГ ВОЙНЫ И МУДРОСТИ", "THOR": "ТОР", "WHO PROTECTS ORDINARY FARMERS": "ЗАЩИТНИК ПРОСТЫХ ЗЕМЛЕДЕЛЬЦЕВ", "VALHALLA": "ВАЛЬХАЛЛА",
       "ODIN'S HALL": "ЧЕРТОГ ОДИНА", "VIKINGR": "VÍKINGR", "VIKING": "VÍKING"}
MISS = set()
def _tr(s):
    if s in TXT: return TXT[s]
    MISS.add(s); return s
_text, _plaque = E.text, E.plaque
E.text = lambda d, x, y, s, *a, **k: _text(d, x, y, _tr(s), *a, **k)
E.plaque = lambda d, x, y, s, *a, **k: _plaque(d, x, y, _tr(s), *a, **k)
def remap(n, g): return lambda t: g(inv(n, t))

# ---------------------------------------------------------------- аутро гл. 12: логотип «ПАНТЕОН» вместо хвоста ролика R04
T_OUT = at(12, "Это были викинги") - 0.25
def outro(t):
    im, d = blank(); A = min(1.0, max(0.0, (VO12 - t) / 1.2))
    text(d, cx, 360, "ПАНТЕОН", 150, A * r(t, T_OUT + 0.3), sp=14)
    text(d, cx, 620, "ЭТО БЫЛИ ВИКИНГИ ЗА ДВАДЦАТЬ МИНУТ", 36, A * r(t, T_OUT + 0.25), sp=4, **E.GR)
    plaque(d, cx, 780, "ПОДПИШИТЕСЬ", 60, A * r(t, at(12, "подписывайтесь", -0.1)), sp=7)
    text(d, cx, 900, "КАКУЮ ЦИВИЛИЗАЦИЮ РАЗОБРАТЬ СЛЕДУЮЩЕЙ?", 34, A * r(t, at(12, "какую цивилизацию")), sp=4, **E.GR)
    return im
VO12 = json.load(open(f"{C}/timing_ru.json"))["12"]["dur"]
GFX = {1: (remap(1, E.g1), [(F(1, a), F(1, b)) for a, b in E.GFX[1][1]]), 6: (remap(6, E.g6), [(F(6, a), F(6, b)) for a, b in E.GFX[6][1]]),
       12: (outro, [(T_OUT, VO12 + 0.1)])}

# ---------------------------------------------------------------- плашки на роликах: (начало фразы в озвучке, сдвиг, длительность) → русский текст
def W(n, phrase, dur, txt, d=-0.1): a = at(n, phrase, d); return (round(a, 2), round(a + dur, 2), [txt])
CAPS = {
 2: [W(2, "А к восьмому веку", 4.5, "VIII ВЕК"), W(2, "Гавань не нужна", 1.8, "ГАВАНЬ НЕ НУЖНА")],
 3: [W(3, "язычники разорили", 4.0, "ЯЗЫЧНИКИ"), W(3, "В восемьсот сорок первом", 3.6, "841"), W(3, "Из неё вырастает", 4.5, "ДУБЛИН")],
 4: [W(4, "семь тысяч фунтов", 2.6, "СЕМЬ ТЫСЯЧ ФУНТОВ СЕРЕБРА И ЗОЛОТА"), W(4, "больше двух с", 2.3, "БОЛЬШЕ ДВУХ С ПОЛОВИНОЙ ТОНН"), W(4, "Это работает", 1.6, "ЭТО РАБОТАЕТ.")],
 5: [W(5, "Гораздо более поздняя легенда", 4.0, "ГОРАЗДО БОЛЕЕ ПОЗДНЯЯ ЛЕГЕНДА")],
 6: [W(6, "На хутор", 3.0, "ХУТОР")],
 7: [W(7, "С восьмого века", 5.0, "С VIII ВЕКА"), W(7, "Я не видел", 3.4, "«Я НЕ ВИДЕЛ ЛЮДЕЙ С БОЛЕЕ СОВЕРШЕННЫМИ ТЕЛАМИ»"), W(7, "Они подобны пальмам", 2.0, "«ОНИ ПОДОБНЫ ПАЛЬМАМ»")],
 8: [W(8, "Восемнадцатого июня", 5.5, "18 ИЮНЯ 860 ГОДА"), W(8, "как рой ос", 2.0, "КАК РОЙ ОС"), W(8, "варяжская гвардия", 3.2, "ВАРЯЖСКАЯ ГВАРДИЯ"), W(8, "а платит император", 2.4, "ИМПЕРАТОР ПЛАТИТ ОЧЕНЬ ЩЕДРО")],
 9: [W(9, "день и ночь", 2.4, "ДЕНЬ И НОЧЬ"), W(9, "один закон и одна", 2.2, "ОДИН ЗАКОН И ОДНА ВЕРА")],
 10: [W(10, "Около тысячного года", 3.6, "ОКОЛО 1000 ГОДА"), W(10, "Он называет её", 2.6, "ВИНЛАНД — СТРАНА ВИНА"), W(10, "Веками учёные считали", 2.4, "ЛЕГЕНДА"),
      W(10, "А в тысяча девятьсот шестидесятом", 4.5, "1960"), W(10, "на северной оконечности", 1.65, "СЕВЕРНАЯ ОКОНЕЧНОСТЬ НЬЮФАУНДЛЕНДА"),
      W(10, "В две тысячи двадцать первом", 2.6, "2021"), W(10, "след солнечной бури", 4.0, "СЛЕД СОЛНЕЧНОЙ БУРИ 993 ГОДА")],
 11: [W(11, "что даже власть короля", 2.6, "ДАЖЕ ВЛАСТЬ КОРОЛЯ ИМЕЕТ ПРЕДЕЛЫ")],
 12: [W(12, "у Стамфорд-Бриджа", 4.0, "СТАМФОРД-БРИДЖ"), W(12, "Хардрада убит", 1.8, "ХАРДРАДА УБИТ"), W(12, "Через девятнадцать дней", 2.4, "ЧЕРЕЗ ДЕВЯТНАДЦАТЬ ДНЕЙ"),
      W(12, "при Гестингсе", 2.0, "ГЕСТИНГС"), W(12, "Это Вильгельм", 2.0, "ВИЛЬГЕЛЬМ, ГЕРЦОГ НОРМАНДИИ"),
      W(12, "Они начинали как", 2.1, "ОНИ НАЧИНАЛИ КАК НАЛЁТЧИКИ."), W(12, "А закончили как", 2.5, "А ЗАКОНЧИЛИ КАК ОСНОВАТЕЛИ.")],
}

def spec(n):
    ov = [(f"{C}/maps/out_ru/{nm}.mp4", m["t0"], m["t1"], False) for nm, m in MAPS.items() if m["ch"] == n]
    for c in CL:
        if c["ch"] != n: continue
        a, b = c["ru"]; sp = c["speed"]
        if n == 12 and c["clip"] == "R04": b = round(T_OUT, 3); sp = 1.0          # хвост R04 уступает аутро
        ov.append((E.RC(c["file"]), a, b, True, c["start"], sp))
    st = []
    for v, items in E.PAN.items():
        i = E.INS[v]
        if i["ch"] == n: a, b = E.WIN.get(v, (i["t0"], i["t1"])); st.append((E.panel(v, items), F(n, a), F(n, b)))
    clips = [(o[1], o[2]) for o in ov if o[3]]
    for k, (a, b, lines) in enumerate(CAPS.get(n, [])):
        c = max(clips, key=lambda w: min(b, w[1]) - max(a, w[0]), default=None)          # плашка живёт только на своём ролике
        if c: a, b = max(a, c[0] + 0.05), min(b, c[1] - 0.05)
        st.append((E.cap(f"ru_c{n:02d}_{k}", lines, size=40 if len(lines[0]) <= 36 else 34), a, b))
    g = GFX.get(n); mus = f"{C}/music_ru/{n:02d}.wav"
    return dict(n=n, gfx=g[0] if g else None, gfx_windows=g[1] if g else [], overlays=ov, stills=st, card=card(n), fade_out=1.2 if n == 12 else 0.5,
                music=(mus, None, None) if os.path.exists(mus) else None)
class _S(dict):
    def __missing__(s, k): s[k] = spec(k); return s[k]
SPECS = _S()

if __name__ == "__main__":          # проверка: окна плашек против строк озвучки, наложения роликов/карт, непереведённые слова
    T = json.load(open(f"{C}/timing_ru.json"))
    for n in range(1, 13):
        s = spec(n); ov = sorted((o[1], o[2], os.path.basename(o[0])) for o in s["overlays"])
        D = T[str(n)]["dur"]; cov = [0] * int(D * 10 + 1)
        for a, b, _ in ov + [(a, b, "gfx") for a, b in s["gfx_windows"]]:
            for i in range(max(0, int(a * 10)), min(len(cov), int(b * 10))): cov[i] = 1
        holes = []
        for i, c in enumerate(cov):
            if not c:
                if holes and holes[-1][1] == i: holes[-1][1] = i + 1
                else: holes.append([i, i + 1])
        print(f"гл.{n}: {len(ov)} слоёв, без картинки (с): {[(h[0] / 10, h[1] / 10) for h in holes] or '—'}")
        for a, b, l in CAPS.get(n, []):
            row = next((r_["text"][:60] for r_ in T[str(n)]["rows"] if r_["start"] - 0.3 <= a <= r_["end"]), "?")
            print(f"   {a:6.1f}-{b:6.1f} {l[0]:44s} | {row}")
    for n in (1, 6): [GFX[n][0](t) for a, b in GFX[n][1] for t in [a + k * 0.5 for k in range(int((b - a) * 2))]]
    print("не переведено:", MISS or "—"); print("по строке, не по словам:", FALLBACK)
