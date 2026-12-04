"""Карты «Крымского ханства» (RU). Окна сцен — из layout.json (win), моменты — из слов озвучки (cue).
usage: python3 cr_scenes.py list | still id@t | sheet [ids] | render ids..."""
from cr_base import *
import time
# ---------------------------------------------------------------- территории (схематично: границы эпохи условные)
P_KH = [(31.4, 46.55), (32.6, 47.45), (34.6, 47.85), (36.6, 47.55), (38.3, 47.15), (38.3, 44.2), (31.4, 44.2)]             # ханство с ногайской степью
P_OTTC = [(33.40, 44.52), (33.9, 44.66), (34.4, 44.78), (35.0, 44.93), (35.45, 45.06), (35.9, 45.10), (36.45, 45.22), (36.62, 45.48), (37.62, 45.45), (37.62, 44.2), (33.4, 44.2)]
P_GH = [(28.5, 45.2), (28.6, 48.0), (32.0, 49.8), (36.0, 51.0), (40.0, 52.5), (44.0, 55.5), (50.0, 56.5), (56.0, 56.0), (62.0, 56.0), (68.0, 56.0), (74.0, 55.0), (76.0, 52.0),
        (72.0, 48.5), (66.0, 46.5), (62.0, 44.0), (59.0, 43.0), (56.0, 41.5), (53.0, 41.5), (50.0, 43.0), (47.5, 42.5), (45.0, 43.2), (41.0, 43.8), (38.0, 44.5), (30.0, 44.5)]
P_GREAT = [(38.4, 47.2), (39.5, 49.5), (42.0, 51.5), (46.0, 52.5), (49.0, 51.5), (51.0, 48.5), (49.5, 46.0), (47.0, 45.2), (44.0, 44.6), (41.0, 45.3), (38.6, 46.4)]
P_MOS1480 = [(33.0, 54.5), (32.5, 56.5), (30.0, 57.5), (28.0, 58.5), (28.5, 60.0), (31.0, 62.5), (45.0, 62.5), (47.0, 59.0), (45.0, 57.0), (42.0, 55.5), (40.0, 54.0), (37.0, 53.6), (35.0, 54.0)]
P_MOS1571 = [(28.0, 58.5), (28.5, 60.0), (31.0, 62.5), (56.0, 62.5), (58.0, 58.0), (56.0, 55.0), (53.0, 53.0), (50.0, 51.5), (48.6, 48.0), (48.2, 46.0), (47.2, 45.9), (46.3, 46.8),
             (45.4, 48.6), (45.8, 51.0), (44.0, 52.4), (41.0, 52.5), (38.5, 51.2), (36.0, 51.5), (33.5, 51.8), (31.8, 52.2), (31.0, 53.5), (31.5, 55.0), (29.8, 56.3)]
P_LIT = [(21.0, 55.5), (21.5, 56.3), (26.5, 56.0), (28.5, 56.3), (31.0, 56.0), (33.0, 54.5), (35.0, 54.0), (36.0, 53.0), (34.5, 51.5), (33.5, 50.3), (34.5, 49.2), (33.5, 48.0),
         (32.0, 47.0), (31.0, 46.6), (30.0, 46.4), (28.5, 47.8), (27.0, 48.3), (25.0, 49.6), (24.0, 50.6), (23.6, 51.6), (23.5, 53.5), (22.8, 54.3)]
P_POL = [(14.5, 52.5), (14.6, 54.3), (18.5, 54.8), (19.5, 54.4), (22.8, 54.3), (23.5, 53.5), (23.6, 51.6), (24.0, 50.6), (25.0, 49.6), (26.5, 48.8), (24.5, 48.5), (22.5, 49.2),
         (19.5, 49.4), (18.5, 49.9), (16.5, 50.5), (15.0, 51.0)]
P_PLC = [(14.5, 52.5), (14.6, 54.3), (18.5, 54.8), (21.0, 55.5), (21.5, 56.4), (26.5, 56.2), (28.5, 56.3), (31.0, 56.0), (32.8, 55.0), (32.8, 53.4), (33.8, 52.3), (35.2, 51.2),
         (35.0, 50.0), (34.5, 49.2), (33.5, 48.1), (32.0, 47.4), (30.2, 47.4), (29.0, 47.9), (27.0, 48.3), (25.0, 48.2), (22.5, 49.2), (19.5, 49.4), (18.5, 49.9), (16.5, 50.5), (15.0, 51.0)]
P_OTT = [(19.3, 42.0), (19.0, 44.8), (21.5, 45.5), (22.5, 44.6), (24.5, 45.6), (26.5, 46.2), (27.4, 48.1), (29.0, 47.8), (30.2, 46.5), (31.9, 46.6), (32.8, 43.0), (41.5, 42.0),
         (42.5, 41.4), (44.0, 40.5), (44.5, 38.5), (43.0, 36.8), (46.0, 35.0), (48.0, 30.5), (47.5, 29.5), (43.0, 30.0), (37.0, 29.0), (35.0, 24.0), (31.0, 22.0), (25.0, 22.0),
         (25.0, 31.8), (20.0, 37.0), (19.4, 40.0)]
P_UKR = [(26.6, 49.6), (27.3, 48.5), (28.8, 48.1), (30.5, 48.2), (32.2, 48.1), (33.6, 48.5), (34.6, 49.3), (34.9, 50.4), (33.9, 51.6), (32.2, 51.9), (30.6, 51.5), (28.8, 51.2), (27.2, 50.7)]   # Киевское, Брацлавское, Черниговское воеводства (условно)
P_LEFT = [(30.6, 50.4), (31.8, 49.3), (33.4, 49.0), (35.0, 49.6), (35.2, 51.2), (33.8, 52.3), (31.0, 51.6)]
P_RU1783 = [(32.4, 46.6), (33.6, 46.3), (35.0, 46.0), (37.5, 46.2), (38.4, 46.9), (40.5, 46.6), (41.5, 45.3), (40.0, 44.3), (37.3, 44.6), (33.0, 44.2)]
P_STEPPE = [(30.0, 45.6), (29.0, 48.4), (33.0, 49.8), (38.0, 50.6), (44.0, 51.6), (52.0, 52.0), (62.0, 53.0), (72.0, 53.5), (78.0, 51.5), (78.0, 45.5), (66.0, 45.0), (58.0, 45.5),
            (52.0, 45.5), (47.0, 44.0), (42.0, 44.8), (38.0, 45.8), (34.0, 46.0)]
P_BURN = [(31.6, 46.5), (32.8, 47.6), (35.0, 48.1), (37.2, 47.6), (36.5, 46.6), (35.4, 46.2), (33.9, 46.15), (32.6, 46.3)]
import look
def rough(poly, amp, step):
    """естественная граница: рёбра нарезаются и сдвигаются плавным шумом (как в Mesopotamia), без «яичницы»"""
    p = np.asarray(poly, float); out = []; f = 1.0 / (step * 2.6)
    for i in range(len(p)):
        a_, b_ = p[i], p[(i + 1) % len(p)]; d = b_ - a_; L = float(np.hypot(*d)); n = max(1, int(L / step)); nrm = np.array([-d[1], d[0]]) / max(L, 1e-9)
        for k in range(n):
            q = a_ + d * k / n; w = float(look._vnoise(np.array([q[0] * f + 17.0]), np.array([q[1] * f + 5.0]))[0]) - 0.5
            w2 = float(look._vnoise(np.array([q[0] * f * 3.1 + 3.0]), np.array([q[1] * f * 3.1 + 29.0]))[0]) - 0.5
            out.append(tuple(q + nrm * (w * 2 * amp + w2 * amp * 0.7)))
    return out
def R(poly, amp, step): return M(rough(poly, amp, step))
pe_base.FILL_A = 0.62
import geo
_EDGE0 = pe_base.EDGE
pe_base.EDGE = lambda f, px=3.2: f.edge if hasattr(f, "edge") else _EDGE0(f, px)
pe_base.FILL_A = 0.6
OTTC = geo.P(P_OTTC)                                                       # османское побережье Крыма (Каффа, Мангуп, Судак) — своё, в наборе его нет
P_KHR = [(31.75, 46.45), (32.3, 46.62), (32.9, 46.85), (33.45, 47.2), (34.1, 47.45), (34.9, 47.62), (35.8, 47.62), (36.6, 47.42), (37.35, 47.12), (37.62, 46.95),
         (36.66, 45.55), (36.6, 44.2), (32.2, 44.2), (31.6, 45.5)]   # Крым и ногайская степь до Днепра, Конки и Кальмиуса (условно); Тамань — османская
KHm = geo.P(rough(P_KHR, 0.10, 0.25)); KHin = geo.SUB(KHm, OTTC); KH17 = KHm; KH17in = KHin
GHm = geo.SUB(geo.G(1400, "Blue Horde", "White Horde"), geo.P(rough([(20, 55.0), (30, 55.2), (36, 54.6), (40, 55.3), (44, 55.6), (48, 56.3), (54, 56.7), (62, 56.4), (70, 56.0), (80, 55.0), (100, 55.0), (100, 70), (20, 70)], 0.3, 0.7)))  # без северных лесов (данники, не земли Орды)                             # Золотая Орда около 1400 г.
P_GR = [(38.3, 47.25), (38.9, 48.5), (40.1, 49.8), (41.6, 50.8), (43.4, 51.5), (45.4, 51.95), (46.9, 51.2), (47.3, 49.7), (47.7, 48.3), (47.1, 47.0), (46.3, 46.0),
        (44.9, 45.25), (43.2, 44.75), (41.3, 45.0), (39.7, 45.6), (38.7, 46.4)]
GREATm = geo.P(rough(P_GR, 0.22, 0.35))                                                        # Большая Орда: степи нижней Волги и Дона (условно)
MOS80 = geo.G(1492, "Grand Duchy of Moscow")
MOS71 = geo.SUB(geo.G(1600, "Tsardom of Muscovy"), KHm); MOS17 = geo.SUB(geo.G(1650, "Tsardom of Muscovy"), KHm); MOS18 = geo.SUB(geo.G(1700, "Tsardom of Muscovy"), KHm)
LITm = geo.SUB(geo.G(1492, "Poland-Lithuania"), KHm); PL16 = geo.SUB(geo.G(1600, "Poland-Lithuania"), KHm); PLCm = geo.SUB(geo.G(1650, "Polish–Lithuanian Commonwealth"), KHm)
OTTm = geo.SUB(geo.G(1500, "Ottoman Empire"), KHm); OTT16 = geo.SUB(geo.G(1600, "Ottoman Empire"), KH17); OTT17 = geo.SUB(geo.G(1650, "Ottoman Empire"), KH17)
OTT18 = geo.SUB(geo.G(1715, "Ottoman Empire"), KH17)
P_RU_ADD = [(32.0, 44.2), (36.5, 44.2), (37.0, 44.9), (38.5, 45.05), (40.0, 44.95), (41.5, 45.15), (41.9, 46.6), (38.5, 47.4), (35.0, 47.7), (32.0, 46.9)]
P_CAUC = [(36.6, 44.6), (37.0, 45.0), (38.0, 45.15), (39.0, 45.05), (40.2, 45.15), (41.1, 45.0), (42.0, 44.6), (43.5, 44.0), (44.6, 43.8), (46.7, 43.85), (50.5, 43.85), (50.5, 40.0), (36.6, 40.0)]
RU83 = geo.SUB(geo.G(1783, "Russian Empire", add=[P_RU_ADD]), geo.P(P_CAUC))   # в наборе Крым срезан клином — добавлены Крым, Тамань, правобережье Кубани; юг — по Кубани и Тереку
P_RU74 = [(33.6, 50.5), (33.0, 47.3), (35.5, 47.65), (37.7, 47.0), (39.5, 46.9), (41.0, 46.2), (43.0, 45.6), (47.5, 45.8), (47.5, 51.0)]
OTT74 = geo.SUB(OTT18, KH17, geo.P(P_RU74))                              # после 1774: степь к северу от Азовского моря и низовья Дона — не османские
OTT83 = geo.SUB(OTT74, RU83)
UKRm = geo.AND(geo.P(rough(P_UKR, 0.12, 0.3)), PLCm); LEFTm = UKRm; BURNm = geo.P(rough(P_BURN, 0.22, 0.3), feather=10)
# ---------------------------------------------------------------- камеры
CR = cam_box(32.3, 36.9, 44.3, 46.3); CRS = cam_box(29.5, 40.5, 43.6, 48.8); BSEA = cam_box(25.5, 42.5, 40.2, 48.2)
EU = cam_box(16.0, 52.0, 41.5, 57.8); EUW = cam_box(17.0, 39.0, 43.5, 55.5); EUS = cam_box(29.0, 42.0, 43.8, 56.5)
GH = cam_box(24.0, 79.0, 37.0, 59.5); MOSR = cam_box(33.5, 41.0, 53.0, 56.8); SWC = cam_box(33.3, 34.7, 44.38, 45.05)
SEAMED = cam_box(22.0, 42.0, 28.5, 48.5); AEG = cam_box(22.0, 41.0, 35.0, 48.5)
def sc(mid, cam, masks=None, n=1):
    ch, t0, t1 = win(mid, n); name = mid if n == 1 else f"{mid}_{n}"
    return scene(name, ch, t0, t1, cam, masks or {}, res="10")
BEL = json.load(open(os.path.join(HERE, "belgium.json")))
# ---------------------------------------------------------------- маршруты (geo.route: морские — по воде, сухопутные — по суше)
def L(*p, **k): return geo.route("land", *p, **k)
def S_(*p, **k): return geo.route("sea", *p, **k)
PEREKOP = (33.69, 46.10); KAFFA_S = (35.45, 44.97); IST_S = (29.03, 41.12); ISTL = (28.98, 41.02); RHODES_S = (28.30, 36.62)
ARK = (248, 208, 98)                                       # стрелки ханства — ярче заливки
LIGHT = {KH: ARK, HORDE: (226, 152, 104), MOS: (236, 104, 88), OTT: (92, 206, 214), COS: (128, 182, 238)}
def arr(fr, pts, t0, d=1.6, color=CREAM, width=5.0, a=1.0, dash=None):
    color = LIGHT.get(color, color)
    if dash: width, dash = max(3.8, width * 0.8), None      # «обратные» ходы — тоньше, без пунктира
    if a < 1: width, a = max(3.6, width * a), 1.0             # полупрозрачная стрелка даёт «рельсы» (просвечивает обводка) — только тоньше
    gline(fr, pts, width=width, frac=fr.R(t0, d), arrow=True, halo=DARK, color=color, a=a)
def terr(fr, key, color, a=1.0, border=True, **k): pe_base.terr(fr, key, color, a, border=border)
def lbl(fr, name, txt=None, a=1.0, side="r", size=21):
    city(fr, name, label=txt, side=side, a=a, size=size)
def country(fr, lon, lat, txt, a=1.0, size=24, sp=6, dy=0): big(fr, lon, lat, txt, a=a, size=size, sp=sp, dy=dy)
# ================================================================ 0. открытие
@sc("00a", cam_box(31.6, 39.4, 42.9, 46.4))
def _(fr, t):
    country(fr, 34.3, 45.35, "КРЫМ", a=fr.R(16.2, 0.5), size=28)
    k = fr.R(17.0, 0.8); cx, cy = 4.4, 50.65; f = math.cos(math.radians(50.6)) / math.cos(math.radians(44.0))
    pts = [((x - cx) * f + 37.4, (y - cy) + 43.7) for x, y in BEL]
    gline(fr, pts + [pts[0]], width=2.6, color=CREAM, a=k, dash=(8, 6))
    WTL(fr, 37.4, 43.7, "БЕЛЬГИЯ", size=17, anchor="m", sp=4, a=k)
    PQ(fr, W / 2, 940, "ЧУТЬ МЕНЬШЕ БЕЛЬГИИ", a=fr.R(cue(0, "чуть меньше бельгии"), 0.5), size=30)
@sc("00b", GH, dict(gh=GHm, kh=KHm))
def _(fr, t):
    terr(fr, "gh", HORDE, 1 - fr.R(29.6, 1.2)); terr(fr, "kh", KH, fr.R(29.0, 0.8))
    country(fr, 52.0, 50.0, "ЗОЛОТАЯ ОРДА", a=fr.R(28.2, 0.4) * (1 - fr.R(29.8, 1.0)), size=32)
# ================================================================ 1
# распад Золотой Орды: заливка расходится по линиям будущих границ (Крым, Казань, Волга, Яик, Сибирь) — только внутри Орды, без «палок»
SEAMS = [P_KHR[:10] + [(37.62, 46.95), (37.9, 46.4)],                                                          # Крым и ногайская степь
         [(44.6, 55.2), (47.0, 54.4), (49.2, 54.0), (51.5, 54.3), (53.5, 55.0), (55.0, 55.8)],                    # Казань
         [(49.2, 54.0), (49.4, 53.2), (48.2, 52.3), (46.4, 51.6), (45.9, 50.8), (45.2, 49.6), (44.6, 48.8), (45.6, 47.9), (46.9, 46.9), (47.9, 46.2), (48.3, 45.6)],  # Волга
         [(58.9, 55.9), (58.9, 53.4), (58.6, 51.3), (55.1, 51.8), (53.0, 51.6), (51.4, 51.2), (51.6, 49.5), (51.9, 47.1), (52.2, 46.6)],   # Яик
         [(63.6, 56.6), (64.4, 54.2), (66.4, 52.6), (70.0, 52.1), (74.0, 51.6), (79.5, 51.0), (86.0, 50.6), (96.0, 50.4)]]                      # Сибирь
def gh_split(fr, a, t0, color=HORDE):
    """заливка Орды с расходящимися швами; шов = щель (видна суша) с кромкой по обе стороны, строго внутри территории"""
    m = fr.masks["gh"]; gap = Image.new("L", m.size, 0); rim = Image.new("L", m.size, 0); dg = ImageDraw.Draw(gap); dr = ImageDraw.Draw(rim)
    for i, l in enumerate(SEAMS):
        k = fr.R(t0 + i * 0.45, 1.4)
        if k <= 0: continue
        p = [fr.xy(*q) for q in smooth(l, 10)]; n = max(2, int(len(p) * min(1.0, k * 1.6)))
        dr.line(p[:n], fill=255, width=s(3.4 + 7 * k), joint="curve"); dg.line(p[:n], fill=255, width=s(7 * k), joint="curve")
    gap = IC.multiply(gap, m); rim = IC.multiply(IC.subtract(rim, gap), m)
    fr.fill(IC.subtract(m, gap), color, a * pe_base.FILL_A)
    ec = tuple(int(v * 0.72) for v in color)
    fr.im.paste(ec, (0, 0), IC.lighter(IC.subtract(fr.masks["gh_e"], gap), rim).point(lambda v: int(v * a * 0.9))); fr.d = ImageDraw.Draw(fr.im)
@sc("01a", GH, dict(gh=GHm, kh=KHm))
def _(fr, t):
    year(fr, "НАЧАЛО XV ВЕКА", a=fr.R(0.2, 0.5)); gh_split(fr, fr.R(1.0, 1.0), cue(1, "разваливается"))
    country(fr, 52.0, 50.0, "ЗОЛОТАЯ ОРДА", a=fr.R(2.3, 0.5) * (1 - 0.6 * fr.R(cue(1, "разваливается") + 1.5, 1.0)), size=32)
    WTL(fr, 28.6, 45.3, "ДУНАЙ", anchor="r", dx=-12, size=19, a=fr.R(cue(1, "дуная"), 0.4))
    WTL(fr, 73.4, 57.3, "ИРТЫШ", anchor="m", size=19, a=fr.R(cue(1, "иртыша"), 0.4))
    terr(fr, "kh", KH, fr.R(cue(1, "каждая окраина"), 1.0), border=False)
@sc("01b", CR)
def _(fr, t):
    sub(fr, 34.0, 45.75, "СТЕПЬ", a=fr.R(cue(1, "на севере степь"), 0.5), size=22)
    sub(fr, 34.35, 44.95, "ГОРЫ", a=fr.R(cue(1, "на юге горы"), 0.5), size=22)
    tc = cue(1, "по краю")
    gline(fr, SCOAST, width=5, color=(236, 214, 150), frac=fr.R(tc, 1.4), halo=DARK)
    lbl(fr, "КАФФА", "КАФФА (ФЕОДОСИЯ)", side="r", a=fr.R(cue(1, "генуэзская каффа"), 0.5))
    lbl(fr, "ФЕОДОРО", "ФЕОДОРО", side="b", a=fr.R(cue(1, "княжество феодоро"), 0.5))
def _coast(lon0, lon1, latmax):
    ring = max(engine.LAND10, key=len); m = (ring[:, 0] > lon0) & (ring[:, 0] < lon1) & (ring[:, 1] < latmax) & (ring[:, 1] > 44.3)
    p = ring[m]; p = p[np.argsort(p[:, 0])]
    return [tuple(x) for x in engine._chaikin_open(p) ] if hasattr(engine, "_chaikin_open") else [tuple(x) for x in p]
SCOAST = _coast(33.62, 35.38, 45.05)
R_LIT = L((24.93, 54.65), PEREKOP, (34.0, 45.25))
@sc("01c", EUS, dict(kh=KHm, lit=LITm))
def _(fr, t):
    year(fr, "1441", a=fr.R(36.9, 0.5)); tl = cue(1, "литовском")
    terr(fr, "lit", LIT, fr.R(tl, 0.8))
    country(fr, 28.6, 53.0, "ВЕЛИКОЕ КНЯЖЕСТВО", a=fr.R(tl, 0.6), size=21, sp=5); country(fr, 28.6, 53.0, "ЛИТОВСКОЕ", a=fr.R(tl, 0.6), size=21, sp=5, dy=30)
    sub(fr, 35.6, 45.3, "ШИРИН", a=fr.R(cue(1, "ширин"), 0.4), size=17); sub(fr, 33.2, 45.5, "БАРЫН", a=fr.R(cue(1, "барын"), 0.4), size=17)
    ta = cue(1, "литва и дает"); arr(fr, R_LIT, ta, 1.8, color=CREAM)
    terr(fr, "kh", KH, fr.R(ta + 1.0, 0.7))
    PQ(fr, W / 2, 930, "ХАДЖИ ГИРЕЙ", a=fr.R(cue(1, "хаджи гирей"), 0.5), size=28)
# ================================================================ 2
R_GR1 = L((43.6, 48.6), (40.2, 47.6), (38.3, 47.35)); R_KH1 = L(PEREKOP, (34.6, 46.95), (37.2, 47.2))
@sc("02a", cam_box(29.0, 51.0, 42.5, 53.0), dict(kh=KHm, gr=GREATm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "gr", HORDE, fr.R(0.4, 0.8)); country(fr, 45.5, 49.5, "БОЛЬШАЯ ОРДА", a=fr.R(cue(2, "большой ордой"), 0.5), size=24)
    arr(fr, R_GR1, 2.0, 1.2, color=HORDE); arr(fr, R_KH1, 3.2, 1.2, color=KH)
R_FLEET = S_(IST_S, KAFFA_S)
@sc("02b", BSEA, dict(kh=KHin, ottc=OTTC, ott=OTTm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT, fr.R(16.0, 0.8))
    lbl(fr, "СТАМБУЛ", "КОНСТАНТИНОПОЛЬ", side="b", a=fr.R(cue(2, "константинополь"), 0.5)); year(fr, "1475", a=fr.R(15.8, 0.5))
    arr(fr, R_FLEET, 20.0, 3.0, color=OTT, width=5)
@sc("02b", BSEA, dict(kh=KHin, ottc=OTTC, ott=OTTm), n=2)
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT); year(fr, "1475"); terr(fr, "ottc", OTT, fr.R(38.8, 1.6))
    lbl(fr, "КАФФА", side="t", a=fr.R(39.0, 0.5)); lbl(fr, "МАНГУП", side="b", a=fr.R(39.4, 0.5))
R_PLEN = S_(KAFFA_S, IST_S); R_BACK = S_(IST_S, (33.55, 44.55))
@sc("02c", BSEA, dict(kh=KHin, ott=OTTm, ottc=OTTC))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT); terr(fr, "ottc", OTT)
    lbl(fr, "КАФФА", side="t"); lbl(fr, "СТАМБУЛ", side="b", a=fr.R(cue(2, "в стамбуле"), 0.5))
    arr(fr, R_PLEN, cue(2, "попадает в плен"), 1.6, dash=(10, 7)); PQ(fr, W / 2, 930, "ПЛЕН", a=fr.R(cue(2, "плен"), 0.4) * (1 - fr.R(cue(2, "возвращается"), 0.4)), size=28)
    year(fr, "1478", a=fr.R(cue(2, "семьдесят восьмом"), 0.5)); arr(fr, R_BACK, cue(2, "возвращается"), 1.6, color=KH, width=5)
@sc("02d", CR, dict(kh=KHin, ottc=OTTC))
def _(fr, t):
    terr(fr, "ottc", OTT, fr.R(64.5, 0.6)); terr(fr, "kh", KH, fr.R(cue(2, "степь и горы"), 0.8))
    PQ(fr, W / 2, 930, "ПОРТЫ — СУЛТАНУ", a=fr.R(cue(2, "порты"), 0.5) * (1 - fr.R(cue(2, "степь и горы") - 0.25, 0.25)), size=28)
    PQ(fr, W / 2, 930, "СТЕПЬ И ГОРЫ — ХАНУ", a=fr.R(cue(2, "степь и горы"), 0.35), size=28)   # без наложения двух надписей
R_W = L(PEREKOP, (28.5, 46.9), (24.0, 46.4), (21.0, 46.9)); R_E = L((36.2, 45.3), (40.5, 44.6), (44.5, 41.9))
@sc("02e", cam_box(16.0, 50.0, 37.0, 50.0), dict(kh=KHin, ottc=OTTC, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "ottc", OTT); terr(fr, "kh", KH)
    country(fr, 33.0, 39.3, "ОСМАНСКАЯ ИМПЕРИЯ", a=fr.R(69.3, 0.5), size=22, sp=5)
    arr(fr, R_W, 69.6, 1.8, color=KH, width=5); arr(fr, R_E, 70.4, 1.8, color=KH, width=5)
    PQ(fr, W / 2, 930, "ТУРЕЦКИЕ ПОХОДЫ", a=fr.R(70.0, 0.5), size=28)
# ================================================================ 3
R_ALLY = L((34.0, 45.4), PEREKOP, (37.5, 55.6))
@sc("03a", EU, dict(kh=KHm, gr=GREATm, mos=MOS80))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "gr", HORDE); country(fr, 46.5, 50.5, "БОЛЬШАЯ ОРДА", a=fr.R(0.3, 0.5), size=22)
    tm = cue(3, "в москве"); terr(fr, "mos", MOS, fr.R(tm, 0.8)); lbl(fr, "МОСКВА", side="r", a=fr.R(tm, 0.5))
    gline(fr, R_ALLY, width=4, color=CREAM, frac=fr.R(tm, 0.8), halo=DARK, a=0.9)
R_UGRA = L((44.0, 49.6), (40.0, 52.6), (36.35, 54.25)); R_POD = L((33.3, 46.2), (30.0, 48.4), (28.2, 49.6)); R_RET = L((37.0, 53.9), (41.2, 52.3), (44.8, 50.3))       # обратный путь — восточнее, не по той же линии
@sc("03b", EUS, dict(kh=KHm, gr=GREATm, mos=MOS80, lit=LITm))
def _(fr, t):
    year(fr, "1480", a=fr.R(12.5, 0.5)); terr(fr, "lit", LIT); terr(fr, "mos", MOS); terr(fr, "gr", HORDE); terr(fr, "kh", KH); lbl(fr, "МОСКВА", side="r")
    arr(fr, R_UGRA, cue(3, "стоит на угре") - 0.6, 1.6, color=HORDE, width=5)
    WTL(fr, 36.1, 54.45, "УГРА", dx=-14, anchor="r", size=19, a=fr.R(cue(3, "на угре"), 0.4))
    country(fr, 29.0, 53.4, "ЛИТВА", a=fr.R(cue(3, "литвы"), 0.4), size=24)
    arr(fr, R_POD, cue(3, "бьет по землям"), 1.6, color=KH, width=5)
    arr(fr, R_RET, cue(3, "уходят ни с чем"), 1.6, color=HORDE, dash=(10, 7))
    PQ(fr, W / 2, 930, "«СТОЯНИЕ НА УГРЕ»", a=fr.R(cue(3, "стоянием на угре"), 0.5), size=28)
R_KIEV = L(PEREKOP, (30.62, 50.40))
@sc("03c", EUS, dict(kh=KHm, mos=MOS80, lit=LITm))
def _(fr, t):
    terr(fr, "lit", LIT); terr(fr, "mos", MOS); terr(fr, "kh", KH); year(fr, "1482", a=fr.R(34.8, 0.5))
    lbl(fr, "КИЕВ", side="l", a=fr.R(cue(3, "литовский киев"), 0.5)); arr(fr, R_KIEV, cue(3, "разоряет") - 0.4, 1.6, color=KH, width=5)
R_1502 = L(PEREKOP, (39.5, 47.9), (46.6, 47.4))
@sc("03d", cam_box(28.0, 52.0, 42.5, 56.0), dict(kh=KHm, gr=GREATm, mos=MOS80))
def _(fr, t):
    tn = cue(3, "золотой орды больше нет"); terr(fr, "mos", MOS); terr(fr, "kh", KH); terr(fr, "gr", HORDE, 1 - fr.R(tn, 1.4))
    year(fr, "1502", a=fr.R(cue(3, "пятьсот второго"), 0.5)); arr(fr, R_1502, cue(3, "настигает"), 1.8, color=KH, width=5)
    PQ(fr, W / 2, 180, "ШИХ-АХМЕД", a=fr.R(cue(3, "ших ахмеда"), 0.5) * (1 - fr.R(tn - 0.6, 0.4)), size=26)
    lbl(fr, "САРАЙ", side="r", a=fr.R(cue(3, "сарая"), 0.5)); PQ(fr, W / 2, 930, "ЗОЛОТОЙ ОРДЫ БОЛЬШЕ НЕТ", a=fr.R(tn, 0.5), size=28)
@sc("03e", GH, dict(st=GHm, kh=KHm))
def _(fr, t):
    terr(fr, "st", KH, 0.75 * fr.R(cue(3, "дешт и кыпчака"), 1.4)); terr(fr, "kh", KH)
    PQ(fr, W / 2, 180, "ПРЕСТОЛ КРЫМА И ДЕШТ-И-КЫПЧАКА", a=fr.R(cue(3, "престол крыма"), 0.5), size=28)
@sc("03f", EUS, dict(kh=KHm, mos=MOS71))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); lbl(fr, "МОСКВА", side="r")
    sub(fr, 36.6, 51.3, "СТЕПЬ", a=fr.R(cue(3, "граничат"), 0.5), size=20)
# ================================================================ 4
@sc("04a", CR, dict(kh=KHin, ottc=OTTC))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ottc", OTT); ta = cue(4, "ак мечети")
    lbl(fr, "АК_МЕЧЕТЬ", "АК-МЕЧЕТЬ (СИМФЕРОПОЛЬ)", side="r", a=fr.R(ta, 0.5)); pulse(fr, C["АК_МЕЧЕТЬ"], ta, color=CREAM)
R_RH = S_(IST_S, RHODES_S)
@sc("04b", AEG, dict(kh=KHin, ottc=OTTC, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "ottc", OTT); terr(fr, "kh", KH); lbl(fr, "СТАМБУЛ", side="l", a=fr.R(53.9, 0.5))
    PQ(fr, W / 2, 180, "СУЛТАН", a=fr.R(54.0, 0.5) * (1 - fr.R(cue(4, "запасная династия") - 0.6, 0.4)), size=26)
    PQ(fr, W / 2, 930, "ЗАПАСНАЯ ДИНАСТИЯ", a=fr.R(cue(4, "запасная династия"), 0.5), size=28)
    lbl(fr, "РОДОС", side="r", a=fr.R(cue(4, "родос"), 0.5)); arr(fr, R_RH, cue(4, "почетную ссылку"), 2.0, dash=(10, 7))
@sc("04c", cam_box(33.64, 34.16, 44.62, 44.88))
def _(fr, t):
    lbl(fr, "КЫРК_ЕР", "КЫРК-ЕР", side="r", a=fr.R(cue(4, "кырк ер"), 0.5)); city(fr, "САЛАЧИК", label="", a=fr.R(cue(4, "салачик"), 0.5)); WTL(fr, *C["САЛАЧИК"], "САЛАЧИК", dx=-26, dy=32, anchor="m", size=21, w="b", a=fr.R(cue(4, "салачик"), 0.5))
    tp = cue(4, "ставит новый дворец") - 0.8; gline(fr, [C["САЛАЧИК"], C["ДВОРЕЦ"]], width=3.5, frac=fr.R(tp, 1.0), arrow=True, halo=DARK, color=CREAM)
    city(fr, "ДВОРЕЦ", label="НОВЫЙ ДВОРЕЦ", side="l", a=fr.R(tp + 0.8, 0.4)); pulse(fr, C["ДВОРЕЦ"], tp + 0.8, color=CREAM); year(fr, "1532", a=fr.R(cue(4, "тридцать втором"), 0.5))
# ================================================================ 5
@sc("05a", EU, dict(kh=KHm, pl=PL16, mos=MOS71))
def _(fr, t):
    terr(fr, "kh", KH); tp, tl, tm = cue(5, "польша"), cue(5, "литва"), cue(5, "московское государство")
    terr(fr, "pl", POL, fr.R(tp, 0.8)); country(fr, 19.8, 51.6, "ПОЛЬША", a=fr.R(tp, 0.5), size=22); country(fr, 27.0, 54.4, "ЛИТВА", a=fr.R(tl, 0.5), size=22)
    terr(fr, "mos", MOS, fr.R(tm, 0.8)); country(fr, 41.5, 56.3, "МОСКОВСКОЕ ГОСУДАРСТВО", a=fr.R(tm, 0.5), size=22, sp=5)
R_MUR = L(PEREKOP, (35.0, 47.7), (36.3, 49.3), (36.6, 50.6), (37.0, 52.2), (37.6, 54.1)); R_R1 = L(PEREKOP, (31.5, 48.6), (29.6, 50.4)); R_R2 = L((35.6, 46.4), (38.4, 49.0), (40.4, 51.2))
@sc("05b", EUS, dict(kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH); city(fr, "ТУЛА", label="", a=0.9)
    arr(fr, R_R1, 25.2, 1.4, color=KH, width=4, a=0.8); arr(fr, R_R2, 25.4, 1.4, color=KH, width=4, a=0.8)
    tm = cue(5, "муравским шляхом"); arr(fr, R_MUR, tm - 0.8, 2.0, color=CREAM, width=5.5)
    WTL(fr, 36.6, 50.6, "МУРАВСКИЙ ШЛЯХ", dx=24, size=22, w="b", a=fr.R(tm, 0.5))
R_K2I = S_(KAFFA_S, IST_S); R_I2C = S_(IST_S, (31.0, 31.6)) + L((31.0, 31.5), (31.24, 30.1))[1:]
@sc("05c", SEAMED, dict(kh=KHin, ottc=OTTC, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "ottc", OTT); terr(fr, "kh", KH)
    lbl(fr, "КАФФА", side="r", a=fr.R(35.0, 0.5)); lbl(fr, "СТАМБУЛ", side="l", a=fr.R(cue(5, "от стамбула"), 0.5)); lbl(fr, "КАИР", side="r", a=fr.R(cue(5, "до каира"), 0.5))
    arr(fr, R_K2I, cue(5, "отсюда пленников"), 1.4); arr(fr, R_I2C, cue(5, "до каира") - 0.6, 1.4)
R_ROG = L((24.61, 49.41), (31.0, 47.8), PEREKOP, (35.30, 45.05))
@sc("05d", cam_box(20.0, 38.5, 40.4, 51.8), dict(kh=KHin, ottc=OTTC, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "ottc", OTT); terr(fr, "kh", KH)
    lbl(fr, "РОГАТИН", side="l", a=fr.R(cue(5, "рогатина"), 0.5)); lbl(fr, "КАФФА", side="r", a=fr.R(cue(5, "в каффе", 2), 0.5))
    arr(fr, R_ROG, cue(5, "ее продали") - 0.3, 1.8); lbl(fr, "СТАМБУЛ", side="b", a=fr.R(75.6, 0.5)); arr(fr, R_K2I, 75.4, 1.4)
ZAS = [(33.4, 54.3), (34.6, 54.25), (35.8, 54.15), (36.9, 54.0), (37.6, 53.95), (38.6, 54.1), (39.7, 54.35), (40.6, 54.6), (41.5, 54.85)]
@sc("05e", EUS, dict(kh=KHm, mos=MOS71))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH)
    gline(fr, ZAS, width=7, color=(236, 222, 190), frac=fr.R(94.9, 1.4), halo=DARK)
    WTL(fr, 37.6, 53.55, "ЗАСЕЧНЫЕ ЧЕРТЫ", anchor="m", size=21, w="b", a=fr.R(95.4, 0.5))
    WTL(fr, 33.0, 49.0, "ДНЕПР", anchor="r", dx=-10, size=19, a=fr.R(cue(5, "на днепре"), 0.5))
    lbl(fr, "СЕЧЬ", "ЗАПОРОЖСКОЕ КАЗАЧЕСТВО", side="r", a=fr.R(cue(5, "запорожское казачество"), 0.5))
# ================================================================ 6
R_1571 = L(PEREKOP, (35.6, 49.6), (36.9, 52.6), (37.4, 54.7), (37.6, 55.6))
@sc("06a", EUS, dict(kh=KHm, mos=MOS71))
def _(fr, t):
    year(fr, "1571", a=fr.R(0.3, 0.5)); terr(fr, "mos", MOS); terr(fr, "kh", KH); lbl(fr, "МОСКВА", side="r")
    WTL(fr, 30.4, 56.0, "← ЛИВОНИЯ", anchor="m", size=19, a=fr.R(cue(6, "в ливонии"), 0.5))
    arr(fr, R_1571, cue(6, "ведет на север"), 2.4, color=KH, width=6)
    PQ(fr, W / 2, 930, "ДЕВЛЕТ ГИРЕЙ · 40 000", a=fr.R(cue(6, "сорока тысяч"), 0.5), size=28)
    WTL(fr, 36.6, 54.75, "ОКА", anchor="r", dx=-12, size=19, a=fr.R(cue(6, "через оку"), 0.5))
@sc("06b", cam_box(30.0, 54.0, 43.0, 58.0), dict(kh=KHm, mos=MOS71))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); lbl(fr, "МОСКВА", side="l")
    tk, ta = cue(6, "казань"), cue(6, "астрахань")
    lbl(fr, "КАЗАНЬ", side="r", a=fr.R(tk, 0.4)); lbl(fr, "АСТРАХАНЬ", side="r", a=fr.R(ta, 0.4)); pulse(fr, C["КАЗАНЬ"], tk, color=CREAM); pulse(fr, C["АСТРАХАНЬ"], ta, color=CREAM)
@sc("06c", MOSR)
def _(fr, t):
    year(fr, "1572", a=fr.R(39.6, 0.5)); lbl(fr, "МОСКВА", side="r")
    arr(fr, [(37.25, 53.15), (37.35, 53.9), (37.45, 54.6), (37.52, 55.15)], 40.8, 2.0, color=KH, width=6)
    WTL(fr, 36.9, 54.85, "ОКА", anchor="r", dx=-14, size=19, a=fr.R(40.6, 0.5))
    tm = cue(6, "у села молоди"); lbl(fr, "МОЛОДИ", side="l", a=fr.R(tm, 0.5)); pulse(fr, C["МОЛОДИ"], tm, color=CREAM)
    PQ(fr, W / 2, 930, "МИХАИЛ ВОРОТЫНСКИЙ", a=fr.R(cue(6, "михаила"), 0.5), size=28)
@sc("06d", MOSR)
def _(fr, t):
    year(fr, "1591", a=fr.R(83.5, 0.5)); lbl(fr, "МОСКВА", side="r")
    arr(fr, [(37.0, 53.15), (37.2, 54.0), (37.4, 54.9), (37.55, 55.55)], 84.6, 2.2, color=KH, width=6)
    WTL(fr, *C["МОСКВА"], "ДОНСКОЙ МОНАСТЫРЬ", dx=-16, dy=26, anchor="r", size=19, a=fr.R(cue(6, "донской монастырь"), 0.5))
# ================================================================ 7
R_CAU = L((36.3, 45.3), (40.0, 44.7), (43.8, 43.0)); R_HUN = L(PEREKOP, (28.5, 47.2), (23.6, 47.3), (19.6, 47.4))
@sc("07a", cam_box(16.0, 50.0, 38.0, 52.0), dict(kh=KH17))
def _(fr, t):
    terr(fr, "kh", KH); tc, tv = cue(7, "от кавказа"), cue(7, "до венгрии")
    arr(fr, R_CAU, tc - 0.3, 1.2, color=KH, width=5); WTL(fr, 44.0, 42.7, "КАВКАЗ", size=20, a=fr.R(tc, 0.4))
    arr(fr, R_HUN, tv - 0.5, 1.2, color=KH, width=5); WTL(fr, 19.3, 47.4, "ВЕНГРИЯ", anchor="r", dx=-12, size=20, a=fr.R(tv, 0.4))
# ================================================================ 8
R_PW = L((21.0, 52.2), (30.0, 48.0), PEREKOP); R_PM = L((37.6, 55.7), (36.6, 50.6), PEREKOP)
@sc("08a", EU, dict(kh=KH17, plc=PLCm, mos=MOS17))
def _(fr, t):
    year(fr, "XVII ВЕК", a=fr.R(0.2, 0.5)); tp, tm = cue(8, "речью посполитой"), cue(8, "московским царством")
    terr(fr, "plc", POL, fr.R(tp, 0.8)); terr(fr, "mos", MOS, fr.R(tm, 0.8)); terr(fr, "kh", KH)
    country(fr, 23.5, 52.8, "РЕЧЬ ПОСПОЛИТАЯ", a=fr.R(tp, 0.5), size=22, sp=5); country(fr, 42.0, 56.6, "МОСКОВСКОЕ ЦАРСТВО", a=fr.R(tm, 0.5), size=22, sp=5)
    tq = cue(8, "поминки"); arr(fr, R_PW, tq, 1.4, dash=(10, 7)); arr(fr, R_PM, tq + 0.3, 1.4, dash=(10, 7))
    PQ(fr, W / 2, 930, "ПОМИНКИ", a=fr.R(tq, 0.5), size=28)
@sc("08b", EUW, dict(kh=KH17, plc=PLCm, ukr=UKRm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "kh", KH); year(fr, "1648", a=fr.R(17.3, 0.4)); tu = 19.3                         # «на Украине» звучит уже на вставке V11
    terr(fr, "ukr", COS, fr.R(tu, 0.8)); country(fr, 30.5, 49.6, "УКРАИНА", a=fr.R(tu, 0.4), size=24)
R_BER = L((25.4, 50.2), (29.5, 48.2), PEREKOP)
@sc("08c", EUW, dict(kh=KH17, plc=PLCm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "kh", KH); year(fr, "1651", a=fr.R(46.1, 0.4)); tb = cue(8, "под берестечком")
    lbl(fr, "БЕРЕСТЕЧКО", side="t", a=fr.R(tb, 0.5)); pulse(fr, C["БЕРЕСТЕЧКО"], tb, color=CREAM)
    arr(fr, R_BER, cue(8, "уходит с поля"), 2.2, color=KH, width=5, dash=(10, 7))
R_KM = L((31.6, 50.5), (35.0, 53.5), (37.4, 55.5))
@sc("08d", EU, dict(kh=KH17, plc=PLCm, mos=MOS17, left=LEFTm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "mos", MOS); terr(fr, "kh", KH); year(fr, "1654", a=fr.R(67.8, 0.4))
    terr(fr, "left", MOS, fr.R(cue(8, "присягают"), 1.2)); arr(fr, R_KM, cue(8, "московскому царю"), 1.4, color=COS, width=4.5)
# ================================================================ 9
@sc("09a", CRS, dict(kh=KH17, burn=BURNm))
def _(fr, t):
    terr(fr, "kh", KH, 0.6); terr(fr, "burn", (48, 32, 22), 0.6 * fr.R(cue(9, "выжигает траву") - 0.3, 1.4), border=False); lbl(fr, "ПЕРЕКОП", side="l", a=0.9)
R_G1 = L((35.6, 50.4), (35.3, 48.6), (35.0, 47.75)); R_G2 = L((34.8, 50.4), (34.3, 48.2), (33.78, 46.3)); R_G3 = L((33.45, 46.4), (33.2, 48.4), (33.9, 50.2))
@sc("09b", cam_box(29.0, 41.0, 43.8, 53.0), dict(kh=KH17, mos=MOS18))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); lbl(fr, "ПЕРЕКОП", side="l", a=fr.R(cue(9, "до перекопа"), 0.5))
    PQ(fr, W / 2, 180, "ВАСИЛИЙ ГОЛИЦЫН", a=fr.R(cue(9, "голицына"), 0.5), size=26)
    t7, t9 = cue(9, "восемьдесят седьмом"), cue(9, "восемьдесят девятом")
    year(fr, "1687", a=fr.R(t7, 0.4) * (1 - fr.R(t9, 0.3))); year(fr, "1689", a=fr.R(t9, 0.4))
    arr(fr, R_G1, t7, 1.4, color=MOS, width=5); arr(fr, R_G2, t9, 1.6, color=MOS, width=5); arr(fr, R_G3, cue(9, "повернула назад"), 1.2, color=MOS, width=4, dash=(10, 7))
R_PB = L((33.68, 46.6), PEREKOP, (33.86, 44.80))
@sc("09c", CR, dict(kh=KH17in, ottc=OTTC))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ottc", OTT); arr(fr, R_PB, 46.9, 2.2, color=MOS, width=6)
    lbl(fr, "БАХЧИСАРАЙ", side="r", a=fr.R(cue(9, "занимает бахчисарай"), 0.5)); pulse(fr, C["БАХЧИСАРАЙ"], cue(9, "столица горит"), color=(232, 120, 52), n=2)
@sc("09d", cam_box(22.0, 38.0, 43.5, 51.5), dict(kh=KH17, ott=OTT18, mos=MOS18))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "mos", MOS); terr(fr, "kh", KH); year(fr, "1711", a=fr.R(cue(9, "одиннадцатом"), 0.4))
    WTL(fr, 27.4, 48.3, "ПРУТ", anchor="r", dx=-10, size=20, w="b", a=fr.R(cue(9, "на реке прут"), 0.4))
    x = cue(9, "окружила"); fr.dot(*C["ПРУТ"], r=9, color=MOS, a=fr.R(x - 1.0, 0.5))
    for i, pts in enumerate([L((26.4, 45.6), (27.8, 47.4)), L((29.6, 46.3), (28.1, 47.45)), L((30.6, 47.9), (28.2, 47.7))]):
        arr(fr, pts, x + i * 0.25, 1.0, color=OTT if i < 2 else KH, width=4.5)
# ================================================================ 10
@sc("10a", BSEA, dict(kh=KH17, ott=OTT74))
def _(fr, t):
    year(fr, "1768–1774", a=fr.R(0.2, 0.4) * (1 - fr.R(cue(10, "в июле"), 0.3))); year(fr, "1774", a=fr.R(cue(10, "в июле"), 0.4))
    terr(fr, "ott", OTT); terr(fr, "kh", KH); lbl(fr, "КЮЧУК_КАЙНАРДЖИ", "КЮЧУК-КАЙНАРДЖИ", side="r", a=fr.R(cue(10, "кючук кайнарджи"), 0.5))
    PQ(fr, W / 2, 930, "ОБЪЯВЛЕНО НЕЗАВИСИМЫМ", a=fr.R(cue(10, "объявлено независимым"), 0.5), size=28)
R_TIE = S_((33.55, 44.55), IST_S)
@sc("10b", BSEA, dict(kh=KH17, ott=OTT74))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH); k = fr.R(28.2, 0.3) * (1 - fr.R(cue(10, "своей армии"), 1.2))
    gline(fr, R_TIE, width=3.5, color=CREAM, a=k * 0.85, halo=DARK)
    tk = cue(10, "керчь")
    for nm in ("КЕРЧЬ", "ЕНИ_КАЛЕ"): fr.dot(*C[nm], r=7, color=MOS, a=fr.R(tk, 0.4))
    WTL(fr, 36.55, 45.36, "КЕРЧЬ · ЕНИ-КАЛЕ", dx=18, dy=26, size=19, a=fr.R(tk, 0.4))
    sea(fr, 36.6, 46.2, "АЗОВСКОЕ МОРЕ", a=fr.R(cue(10, "азовскому морю"), 0.4), size=17)
@sc("10c", CR, dict(kh=KH17))
def _(fr, t):
    terr(fr, "kh", KH)
    for i, ll in enumerate([(34.1, 45.0), (33.75, 44.75), (35.3, 45.05), (36.4, 45.3), (33.9, 45.8)]):
        x, y = P(fr.cam, *ll); a = fr.R(64.4 + i * 0.4, 0.4)
        alpha_draw(fr, lambda d, c, x=x, y=y: d.rectangle([s(x - 9), s(y - 9), s(x + 9), s(y + 9)], fill=c), MOS, a)
R_EXO = L((34.6, 45.2), PEREKOP, (35.8, 46.9), (37.5, 47.1))
@sc("10d", CRS, dict(kh=KH17))
def _(fr, t):
    terr(fr, "kh", KH); year(fr, "1778", a=fr.R(72.5, 0.4)); arr(fr, R_EXO, cue(10, "выводят христиан"), 2.0, width=6)
    PQ(fr, W / 2, 930, "ГРЕКИ · АРМЯНЕ · БОЛЬШЕ 30 000", a=fr.R(cue(10, "греков и армян"), 0.5), size=28)
# ================================================================ 11
@sc("11a", cam_box(30.5, 42.5, 43.3, 48.5), dict(ru=RU83, kh=KH17))
def _(fr, t):
    terr(fr, "ru", MOS, fr.R(28.0, 1.6)); terr(fr, "kh", KH, 1 - fr.R(28.0, 1.6))
    sub(fr, 36.95, 45.1, "ТАМАНЬ", a=fr.R(28.6, 0.4), size=16); sub(fr, 39.6, 45.3, "КУБАНЬ", a=fr.R(28.9, 0.4), size=16)
    PQ(fr, W / 2, 930, "ПРИСЯГА", a=fr.R(cue(11, "приносит присягу"), 0.5), size=28)
@sc("11b", CR, dict(ru=RU83))
def _(fr, t):
    terr(fr, "ru", MOS); lbl(fr, "КАФФА", side="t", a=1 - 0.7 * fr.R(cue(11, "уходят в прошлое"), 0.8))
R_VOR = L((34.0, 45.2), PEREKOP, (39.1, 51.6)); R_KAL = L((39.1, 51.75), (36.35, 54.45)); R_K2IS = L((36.2, 54.35), (31.5, 49.0), (28.9, 44.0), ISTL); R_I2R = S_(IST_S, RHODES_S)
@sc("11c", cam_box(24.0, 43.0, 34.5, 56.5), dict(ru=RU83, ott=OTT83))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "ru", MOS)
    tv, tk = cue(11, "в воронеже"), cue(11, "и калуге"); lbl(fr, "ВОРОНЕЖ", side="r", a=fr.R(tv, 0.4)); lbl(fr, "КАЛУГА", side="r", a=fr.R(tk, 0.4))
    arr(fr, R_VOR, tv - 0.6, 1.0, width=4); arr(fr, R_KAL, tk - 0.3, 0.8, width=4); arr(fr, R_K2IS, cue(11, "его отпускают"), 1.8, width=4)
    lbl(fr, "СТАМБУЛ", side="l", a=fr.R(cue(11, "в стамбуле"), 0.4)); year(fr, "1787", a=fr.R(cue(11, "восемьдесят седьмом"), 0.4))
    tr = cue(11, "на родос"); arr(fr, R_I2R, tr, 1.4, width=4); lbl(fr, "РОДОС", side="r", a=fr.R(tr, 0.4))
# ================================================================ 12
R_EM = [S_((33.35, 45.15), (28.75, 44.12)), S_((33.5, 44.55), (31.2, 41.25)), S_((35.4, 44.95), (36.3, 41.45))]
@sc("12a", cam_box(22.0, 42.0, 36.0, 48.5), dict(kh=KH17, ott=OTT83))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", MOS, 0.8)
    country(fr, 34.2, 45.45, "КРЫМСКИЕ ТАТАРЫ", a=fr.R(20.3, 0.5), size=20, sp=4); country(fr, 33.0, 39.4, "ОСМАНСКАЯ ИМПЕРИЯ", a=fr.R(cue(12, "в османскую империю"), 0.5), size=22, sp=5)
    for i, p in enumerate(R_EM): arr(fr, p, cue(12, "многие уехали") + i * 0.4, 1.4, width=4.5)
    PQ(fr, W / 2, 930, "ПОЧТИ 200 000 · ДВЕ ТРЕТИ", a=fr.R(cue(12, "почти двести тысяч"), 0.5), size=28)
R_AS = L((34.2, 45.3), PEREKOP, (44.5, 48.5), (51.0, 51.3), (60.0, 46.0), (66.0, 41.0)); R_UR = L((34.4, 45.4), PEREKOP, (44.5, 52.5), (56.2, 57.8))
R_AS2 = list(reversed(R_AS)); R_UR2 = list(reversed(R_UR))
@sc("12b", cam_box(28.0, 75.0, 36.0, 60.0))
def _(fr, t):
    year(fr, "МАЙ 1944", a=fr.R(41.5, 0.4)); ta, tu = cue(12, "в среднюю азию"), cue(12, "на урал")
    arr(fr, R_AS, ta - 0.4, 1.8, width=5); arr(fr, R_UR, tu - 1.0, 1.0, width=5)
    country(fr, 66.0, 42.3, "СРЕДНЯЯ АЗИЯ", a=fr.R(ta, 0.5), size=22, sp=5); country(fr, 57.5, 58.6, "УРАЛ", a=fr.R(tu, 0.5), size=22, sp=5)
@sc("12c", cam_box(28.0, 75.0, 36.0, 60.0))
def _(fr, t):
    year(fr, "1989", a=fr.R(65.4, 0.4)); tb = cue(12, "начали возвращаться")
    arr(fr, R_AS2, tb, 1.7, color=KH, width=5); arr(fr, R_UR2, tb + 0.2, 1.7, color=KH, width=5)
    PQ(fr, W / 2, 930, "ДОМОЙ", a=fr.R(cue(12, "домой"), 0.5), size=28)
@sc("12d", GH, dict(gh=GHm, kh=KH17))
def _(fr, t):
    terr(fr, "gh", HORDE, 0.55); terr(fr, "kh", KH)
    PQ(fr, W / 2, 930, "ПОСЛЕДНИЙ ОСКОЛОК ЗОЛОТОЙ ОРДЫ", a=fr.R(cue(12, "последним осколком"), 0.5), size=28)
@sc("12e", EU, dict(kh=KH17, plc=PLCm, mos=MOS17, ott=OTT17))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "mos", MOS); terr(fr, "ott", OTT); terr(fr, "kh", KH)
    PQ(fr, W / 2, 930, "ДИКТОВАЛО УСЛОВИЯ", a=fr.R(cue(12, "диктовало условия"), 0.5), size=28)

if __name__ == "__main__":
    mode = sys.argv[1]; os.makedirs(f"{HERE}/test", exist_ok=True)
    if mode == "list":
        for n, s_ in SC.items(): print(f"{n:8s} ch{s_.ch:02d} {s_.t0:6.1f}–{s_.t0 + s_.dur:6.1f} ({s_.dur:4.1f} с)")
        print(len(SC), "сцен")
    elif mode == "still":
        for spec in sys.argv[2:]:
            n, tt = spec.split("@"); s_ = SC[n]; s_.frame(0.0); s_.still(float(tt) - s_.t0, f"{HERE}/test/{n}_{float(tt):05.1f}.png")
    elif mode == "sheet":
        names = sys.argv[3:] or list(SC); out = sys.argv[2]; ims = []
        for n in names:
            s_ = SC[n]; s_.frame(0.0)
            im = s_.frame(s_.dur * 0.97).resize((960, 540), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 250, 20], fill=(17, 17, 17))
            d.text((6, 4), f"{n}  ch{s_.ch} {s_.t0 + s_.dur * 0.97:5.1f}", fill=(255, 255, 255)); ims.append(im)
            s_.masks = {}; s_._cam = None; s_.base = None; s_.rmask = None; s_.rm = None; s_.lm = None
        cols = 2; sh = Image.new("RGB", (cols * 960, ((len(ims) + cols - 1) // cols) * 540), (17, 17, 17))
        for i, im in enumerate(ims): sh.paste(im, (i % cols * 960, i // cols * 540))
        sh.save(out, quality=88)
    elif mode == "check":
        for n, s_ in SC.items():
            s_.auto = set(); s_.frame(s_.dur * 0.5); s_.frame(s_.dur * 0.99)
            bad = sorted((a, b) for a, b in s_.auto if b > s_.dur + 0.01 or a < -0.01)
            if bad: print(n, round(s_.dur, 2), bad)
            s_.masks = {}; s_._cam = None; s_.base = None; s_.rmask = None; s_.rm = None; s_.lm = None
    else:
        os.makedirs(f"{HERE}/out", exist_ok=True)
        for n in sys.argv[2:]:
            t0 = time.time(); SC[n].render(f"{HERE}/out"); print(n, round(time.time() - t0, 1), flush=True)
