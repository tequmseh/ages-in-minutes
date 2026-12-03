"""Карты «Крымского ханства» (RU). Окна сцен — из layout.json (win), моменты — из слов озвучки (cue).
usage: python3 cr_scenes.py list | still id@t | sheet [ids] | render ids..."""
from cr_base import *
import time
# ---------------------------------------------------------------- территории (схематично: границы эпохи условные)
P_KH = [(31.4, 46.55), (32.6, 47.45), (34.6, 47.85), (36.6, 47.55), (38.3, 47.15), (38.3, 44.2), (31.4, 44.2)]             # ханство с ногайской степью
P_OTTC = [(33.40, 44.52), (33.9, 44.66), (34.4, 44.78), (35.0, 44.93), (35.45, 45.06), (35.9, 45.10), (36.45, 45.22), (36.75, 45.42), (37.0, 45.3), (37.0, 44.2), (33.4, 44.2)]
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
P_UKR = [(24.0, 50.6), (25.0, 49.6), (27.0, 48.3), (30.0, 48.2), (33.0, 48.4), (35.0, 49.6), (35.2, 51.2), (33.8, 52.3), (31.0, 51.6), (28.0, 51.3), (25.5, 51.2)]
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
KHm = R(P_KH, .14, .2); OTTCm = M(P_OTTC); KHin = Dm(KHm, OTTCm)
GHm = R(P_GH, .8, .9); GREATm = R(P_GREAT, .45, .5); MOS80 = R(P_MOS1480, .4, .5); MOS71 = R(P_MOS1571, .4, .5); LITm = R(P_LIT, .3, .45); POLm = R(P_POL, .25, .4)
PLCm = R(P_PLC, .3, .45); OTTm = R(P_OTT, .45, .6); UKRm = R(P_UKR, .25, .4); LEFTm = R(P_LEFT, .2, .3); RUm = R(P_RU1783, .15, .25); STEPm = R(P_STEPPE, .7, .8); BURNm = R(P_BURN, .18, .25)
# ---------------------------------------------------------------- камеры
CR = cam_box(32.3, 36.9, 44.3, 46.3); CRS = cam_box(29.5, 40.5, 43.6, 48.8); BSEA = cam_box(25.5, 42.5, 40.2, 48.2)
EU = cam_box(16.0, 52.0, 41.5, 57.8); EUW = cam_box(17.0, 39.0, 43.5, 55.5); EUS = cam_box(29.0, 42.0, 43.8, 56.5)
GH = cam_box(24.0, 79.0, 37.0, 59.5); MOSR = cam_box(33.5, 41.0, 53.0, 56.8); SWC = cam_box(33.3, 34.7, 44.38, 45.05)
SEAMED = cam_box(22.0, 42.0, 28.5, 48.5); AEG = cam_box(22.0, 41.0, 35.0, 48.5)
def sc(mid, cam, masks=None, n=1):
    ch, t0, t1 = win(mid, n); name = mid if n == 1 else f"{mid}_{n}"
    return scene(name, ch, t0, t1, cam, masks or {}, res="10")
BEL = json.load(open(os.path.join(HERE, "belgium.json")))
# ================================================================ 0. открытие
@sc("00a", cam_box(31.6, 39.4, 42.9, 46.4))
def _(fr, t):
    big(fr, 34.2, 45.45, "КРЫМ", a=fr.R(16.2, 0.5), size=30)
    k = fr.R(17.0, 0.8); cx, cy = 4.4, 50.65; f = math.cos(math.radians(50.6)) / math.cos(math.radians(45.3))
    pts = [((x - cx) * f + 37.3, (y - cy) + 43.75) for x, y in BEL]
    gline(fr, pts + [pts[0]], width=3, color=CREAM, a=k, dash=(9, 6))
    WTL(fr, 37.3, 43.75, "БЕЛЬГИЯ", size=17, anchor="m", sp=4, a=k)
    PQ(fr, W / 2, 940, "ЧУТЬ МЕНЬШЕ БЕЛЬГИИ", a=fr.R(cue(0, "чуть меньше бельгии"), 0.5), size=30)
@sc("00b", GH, dict(gh=GHm, kh=KHm))
def _(fr, t):
    terr(fr, "gh", HORDE, 1 - fr.R(29.6, 1.2)); terr(fr, "kh", KH)
    big(fr, 52.0, 49.0, "ЗОЛОТАЯ ОРДА", a=fr.R(28.2, 0.4) * (1 - fr.R(29.8, 1.0)), size=34)
# ================================================================ 1
@sc("01a", GH, dict(gh=GHm))
def _(fr, t):
    year(fr, "НАЧАЛО XV ВЕКА", a=fr.R(0.2, 0.5))
    terr(fr, "gh", HORDE, fr.R(1.0, 1.0))
    big(fr, 52.0, 49.0, "ЗОЛОТАЯ ОРДА", a=fr.R(2.3, 0.5), size=34)
    WTL(fr, 28.4, 45.2, "ДУНАЙ", anchor="r", dx=-10, size=19, a=fr.R(cue(1, "дуная"), 0.4))
    WTL(fr, 74.5, 56.2, "ИРТЫШ", anchor="m", dy=-22, size=19, a=fr.R(cue(1, "иртыша"), 0.4))
    tc = cue(1, "разваливается")
    for i, l in enumerate([[(36.5, 51.2), (37.5, 47.5), (40.0, 44.6)], [(49.5, 56.4), (50.5, 50.5), (48.5, 46.0)], [(58.0, 56.0), (57.0, 50.0), (55.0, 45.0)],
                           [(66.0, 56.0), (65.5, 50.0), (64.0, 46.0)], [(31.0, 49.0), (33.5, 47.2), (35.5, 46.5)]]):
        gline(fr, smooth(l, 8), width=3.2, color=DARK, frac=fr.R(tc + i * 0.5, 1.2))
@sc("01b", CR)
def _(fr, t):
    sub(fr, 34.3, 45.9, "СТЕПЬ", a=fr.R(cue(1, "на севере степь"), 0.5), size=20)
    sub(fr, 34.3, 44.88, "ГОРЫ", a=fr.R(cue(1, "на юге горы"), 0.5), size=20)
    tc = cue(1, "по краю")
    gline(fr, smooth([(33.45, 44.55), (34.0, 44.68), (34.5, 44.8), (35.1, 44.95), (35.4, 45.05), (36.0, 45.08)], 8), width=4, color=(210, 196, 150), frac=fr.R(tc, 1.4), halo=DARK)
    city(fr, "КАФФА", label="КАФФА (ФЕОДОСИЯ)", side="t", a=fr.R(cue(1, "генуэзская каффа"), 0.5))
    city(fr, "ФЕОДОРО", label="ФЕОДОРО", side="b", a=fr.R(cue(1, "княжество феодоро"), 0.5))
@sc("01c", EUS, dict(kh=KHm, lit=LITm))
def _(fr, t):
    year(fr, "1441", a=fr.R(36.9, 0.5))
    terr(fr, "lit", LIT, fr.R(cue(1, "литовском"), 0.8)); big(fr, 29.5, 53.3, "ВЕЛИКОЕ КНЯЖЕСТВО", a=fr.R(cue(1, "литовском"), 0.6), size=22, sp=5)
    big(fr, 29.5, 53.3, "ЛИТОВСКОЕ", dy=30, a=fr.R(cue(1, "литовском"), 0.6), size=22, sp=5)
    sub(fr, 35.3, 45.6, "ШИРИН", a=fr.R(cue(1, "ширин"), 0.4), size=17); sub(fr, 33.0, 45.55, "БАРЫН", a=fr.R(cue(1, "барын"), 0.4), size=17)
    arrow(fr, [(28.6, 52.4), (30.6, 49.6), (32.8, 47.4), (34.0, 45.6)], cue(1, "литва и дает"), 1.6, color=LIT, width=4.5)
    terr(fr, "kh", KH, fr.R(cue(1, "литва и дает") + 1.4, 0.8))
    PQ(fr, W / 2, 930, "ХАДЖИ ГИРЕЙ", a=fr.R(cue(1, "хаджи гирей"), 0.5), size=26)
# ================================================================ 2
@sc("02a", cam_box(29.0, 51.0, 42.5, 53.0), dict(kh=KHm, gr=GREATm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "gr", HORDE, fr.R(0.4, 0.8)); big(fr, 44.5, 48.8, "БОЛЬШАЯ ОРДА", a=fr.R(cue(2, "большой ордой"), 0.5), size=26)
    arrow(fr, [(42.0, 47.5), (37.0, 46.4)], 2.0, 1.2, color=HORDE, bend=0.15); arrow(fr, [(35.2, 45.6), (39.5, 47.2)], 3.0, 1.2, color=KH, bend=0.15)
@sc("02b", BSEA, dict(ottc=OTTCm, kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT, fr.R(16.0, 0.8))
    city(fr, "СТАМБУЛ", label="КОНСТАНТИНОПОЛЬ", side="b", a=fr.R(cue(2, "константинополь"), 0.5))
    year(fr, "1475", a=fr.R(15.8, 0.5))
    arrow(fr, [(29.1, 41.3), (31.5, 43.2), (34.0, 44.4), (35.3, 44.95)], 20.0, 3.0, color=OTT, width=4.5)
@sc("02b", BSEA, dict(ottc=OTTCm, kh=KHm, ott=OTTm), n=2)
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT); year(fr, "1475")
    terr(fr, "ottc", OTT, fr.R(38.8, 1.6))
@sc("02c", BSEA, dict(kh=KHm, ott=OTTm, ottc=OTTCm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "ott", OTT); terr(fr, "ottc", OTT)
    city(fr, "КАФФА", side="t"); city(fr, "СТАМБУЛ", side="b", a=fr.R(cue(2, "в стамбуле"), 0.5))
    arrow(fr, [(35.3, 44.9), (32.0, 43.0), (29.2, 41.3)], cue(2, "попадает в плен"), 1.6, color=CREAM, dash=(10, 7))
    PQL(fr, 32.2, 43.0, "ПЛЕН", a=fr.R(cue(2, "плен"), 0.4), size=22, pad=(10, 7))
    year(fr, "1478", a=fr.R(cue(2, "семьдесят восьмом"), 0.5))
    arrow(fr, [(29.4, 41.5), (31.5, 44.0), (33.9, 44.8)], cue(2, "возвращается"), 1.6, color=KH, width=4.5, bend=-0.1)
@sc("02d", CR, dict(kh=KHin, ottc=OTTCm))
def _(fr, t):
    terr(fr, "ottc", OTT, fr.R(64.5, 0.6)); terr(fr, "kh", KH, fr.R(cue(2, "степь и горы"), 0.8))
    PQ(fr, 1300, 930, "ПОРТЫ — СУЛТАНУ", a=fr.R(cue(2, "порты"), 0.5), size=26)
    PQ(fr, 600, 250, "СТЕПЬ И ГОРЫ — ХАНУ", a=fr.R(cue(2, "степь и горы"), 0.5), size=26)
@sc("02e", cam_box(16.0, 50.0, 37.0, 50.0), dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH)
    for i, pts in enumerate([[(33.8, 45.6), (30.0, 45.8), (25.0, 45.0), (20.5, 46.5)], [(35.5, 45.4), (39.5, 44.0), (44.0, 41.8), (47.0, 39.0)]]):
        arrow(fr, pts, 69.4 + i * 1.0, 1.8, color=KH, width=4.5)
    PQ(fr, W / 2, 900, "ТУРЕЦКИЕ ПОХОДЫ", a=fr.R(70.0, 0.5), size=28)
    big(fr, 33.0, 39.2, "ОСМАНСКАЯ ИМПЕРИЯ", a=fr.R(69.3, 0.5), size=22, sp=5)
# ================================================================ 3
@sc("03a", EU, dict(kh=KHm, gr=GREATm, mos=MOS80))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "gr", HORDE); big(fr, 45.0, 49.0, "БОЛЬШАЯ ОРДА", a=fr.R(0.3, 0.5), size=24)
    terr(fr, "mos", MOS, fr.R(cue(3, "в москве"), 0.8)); city(fr, "МОСКВА", side="r", a=fr.R(cue(3, "в москве"), 0.5))
    gline(fr, smooth([(34.2, 45.6), (35.4, 50.0), (37.4, 55.4)], 8), width=3, color=CREAM, dash=(10, 7), frac=fr.R(cue(3, "в москве") + 0.4, 1.2), halo=DARK)
@sc("03b", EUS, dict(kh=KHm, gr=GREATm, mos=MOS80, lit=LITm))
def _(fr, t):
    year(fr, "1480", a=fr.R(12.5, 0.5))
    terr(fr, "lit", LIT); terr(fr, "mos", MOS); terr(fr, "gr", HORDE); terr(fr, "kh", KH)
    city(fr, "МОСКВА", side="r")
    arrow(fr, [(42.0, 50.5), (39.0, 52.6), (36.6, 54.1)], cue(3, "стоит на угре"), 1.6, color=HORDE, width=4.5)
    WTL(fr, *C["УГРА"], "УГРА", dx=-14, anchor="r", size=19, a=fr.R(cue(3, "на угре"), 0.4))
    big(fr, 29.0, 53.4, "ЛИТВА", a=fr.R(cue(3, "литвы"), 0.4), size=24)
    arrow(fr, [(33.4, 46.2), (31.0, 48.4), (28.8, 50.2)], cue(3, "бьет по землям"), 1.6, color=KH, width=4.5)
    tb = cue(3, "уходят ни с чем"); arrow(fr, [(37.0, 53.8), (40.0, 52.0), (43.0, 50.4)], tb, 1.6, color=HORDE, dash=(10, 7))
    PQ(fr, W / 2, 930, "«СТОЯНИЕ НА УГРЕ»", a=fr.R(cue(3, "стоянием на угре"), 0.5), size=28)
@sc("03c", EUS, dict(kh=KHm, mos=MOS80, lit=LITm))
def _(fr, t):
    terr(fr, "lit", LIT); terr(fr, "mos", MOS); terr(fr, "kh", KH); year(fr, "1482", a=fr.R(34.8, 0.5))
    city(fr, "КИЕВ", side="l", a=fr.R(cue(3, "литовский киев"), 0.5))
    arrow(fr, [(33.6, 46.3), (32.0, 48.5), (30.7, 50.3)], cue(3, "разоряет"), 1.6, color=KH, width=4.5)
@sc("03d", cam_box(28.0, 52.0, 42.5, 56.0), dict(kh=KHm, gr=GREATm, mos=MOS80))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); terr(fr, "gr", HORDE, 1 - fr.R(cue(3, "золотой орды больше нет"), 1.4))
    year(fr, "1502", a=fr.R(cue(3, "пятьсот второго"), 0.5))
    arrow(fr, [(35.6, 45.8), (39.5, 47.8), (43.5, 48.2)], cue(3, "настигает"), 1.8, color=KH, width=5)
    PQL(fr, 44.5, 49.6, "ШИХ-АХМЕД", a=fr.R(cue(3, "ших ахмеда"), 0.5) * (1 - fr.R(64.0, 0.5)), size=22, pad=(10, 7))
    city(fr, "САРАЙ", side="r", a=fr.R(cue(3, "сарая"), 0.5))
    PQ(fr, W / 2, 930, "ЗОЛОТОЙ ОРДЫ БОЛЬШЕ НЕТ", a=fr.R(cue(3, "золотой орды больше нет"), 0.5), size=28)
@sc("03e", GH, dict(st=STEPm, kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH); terr(fr, "st", KH, 0.55 * fr.R(cue(3, "дешт и кыпчака"), 1.4), border=False)
    PQ(fr, W / 2, 180, "ПРЕСТОЛ КРЫМА И ДЕШТ-И-КЫПЧАКА", a=fr.R(cue(3, "престол крыма"), 0.5), size=28)
@sc("03f", EUS, dict(kh=KHm, mos=MOS80))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); city(fr, "МОСКВА", side="r")
    gline(fr, smooth([(31.2, 52.4), (35.5, 52.6), (39.8, 52.0)], 8), width=6, color=CREAM, dash=(12, 8), frac=fr.R(cue(3, "граничат"), 1.2), halo=DARK)
# ================================================================ 4
@sc("04a", CR, dict(kh=KHin, ottc=OTTCm))
def _(fr, t):
    terr(fr, "kh", KH, 0.6); terr(fr, "ottc", OTT, 0.6)
    city(fr, "АК_МЕЧЕТЬ", label="АК-МЕЧЕТЬ (СИМФЕРОПОЛЬ)", side="r", a=fr.R(cue(4, "ак мечети"), 0.5))
    pulse(fr, C["АК_МЕЧЕТЬ"], cue(4, "ак мечети"), color=CREAM)
@sc("04b", AEG, dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH); city(fr, "СТАМБУЛ", side="b", a=fr.R(53.9, 0.5))
    PQL(fr, *C["СТАМБУЛ"], "СУЛТАН", dy=-46, a=fr.R(54.0, 0.5), size=22, pad=(10, 7))
    gline(fr, smooth([(33.8, 45.2), (31.5, 43.0), (29.3, 41.3)], 8), width=3, color=CREAM, dash=(10, 7), frac=fr.R(cue(4, "почти родня"), 1.2), halo=DARK)
    PQ(fr, W / 2, 930, "ЗАПАСНАЯ ДИНАСТИЯ", a=fr.R(cue(4, "запасная династия"), 0.5), size=28)
    city(fr, "РОДОС", side="r", a=fr.R(cue(4, "родос"), 0.5))
    arrow(fr, [(33.6, 44.9), (30.5, 41.0), (28.5, 36.9)], cue(4, "почетную ссылку"), 2.0, color=CREAM, dash=(10, 7))
@sc("04c", cam_box(33.55, 34.25, 44.55, 44.95))
def _(fr, t):
    city(fr, "КЫРК_ЕР", label="КЫРК-ЕР", side="r", a=fr.R(cue(4, "кырк ер"), 0.5))
    city(fr, "САЛАЧИК", side="t", a=fr.R(cue(4, "салачик"), 0.5))
    tp = cue(4, "ставит новый дворец")
    arrow(fr, [C["САЛАЧИК"], C["ДВОРЕЦ"]], tp, 1.0, color=CREAM, width=3.5)
    city(fr, "ДВОРЕЦ", label="", a=fr.R(tp + 0.8, 0.4)); pulse(fr, C["ДВОРЕЦ"], tp + 0.8, color=CREAM)
    year(fr, "1532", a=fr.R(cue(4, "тридцать втором"), 0.5))
# ================================================================ 5
@sc("05a", EU, dict(kh=KHm, pol=POLm, lit=LITm, mos=MOS71))
def _(fr, t):
    terr(fr, "kh", KH)
    for k, col, ph, ll, nm in (("pol", POL, "польша", (19.5, 51.6), "ПОЛЬША"), ("lit", LIT, "литва", (27.5, 53.3), "ЛИТВА"), ("mos", MOS, "московское государство", (40.5, 55.8), "МОСКОВСКОЕ ГОСУДАРСТВО")):
        terr(fr, k, col, fr.R(cue(5, ph), 0.8)); big(fr, *ll, nm, a=fr.R(cue(5, ph), 0.5), size=22, sp=5)
@sc("05b", EUS, dict(kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH); city(fr, "ТУЛА", label="", a=0.8)
    for pts in ([(33.4, 46.3), (31.5, 48.6), (29.5, 50.6)], [(35.5, 46.6), (38.6, 49.0), (40.5, 51.3)]):
        arrow(fr, pts, 25.2, 1.4, color=KH, width=3, dash=(8, 6), a=0.7)
    arrow(fr, [(33.7, 46.2), (35.0, 47.6), (36.3, 49.1), (36.6, 50.6), (37.0, 52.2), (37.6, 54.0)], cue(5, "муравским шляхом") - 0.8, 2.0, color=CREAM, width=5)
    WTL(fr, 36.6, 50.6, "МУРАВСКИЙ ШЛЯХ", dx=22, size=21, w="b", a=fr.R(cue(5, "муравским шляхом"), 0.5))
@sc("05c", SEAMED, dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH)
    city(fr, "КАФФА", side="t", a=fr.R(35.0, 0.5)); city(fr, "СТАМБУЛ", side="l", a=fr.R(cue(5, "от стамбула"), 0.5)); city(fr, "КАИР", side="r", a=fr.R(cue(5, "до каира"), 0.5))
    arrow(fr, [(35.3, 44.9), (32.0, 43.0), (29.2, 41.2)], cue(5, "отсюда пленников"), 1.4, color=CREAM)
    arrow(fr, [(29.0, 40.9), (27.5, 38.0), (29.5, 33.5), (31.2, 30.3)], cue(5, "до каира") - 0.6, 1.6, color=CREAM)
@sc("05d", EUW, dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH)
    city(fr, "РОГАТИН", side="l", a=fr.R(cue(5, "рогатина"), 0.5)); city(fr, "КАФФА", side="r", a=fr.R(cue(5, "в каффе", 2), 0.5))
    arrow(fr, [(24.8, 49.2), (29.5, 47.5), (35.2, 45.1)], cue(5, "ее продали") - 0.3, 1.6, color=CREAM)
    city(fr, "СТАМБУЛ", side="b", a=fr.R(75.6, 0.5)); arrow(fr, [(35.2, 44.9), (31.5, 42.8), (29.2, 41.2)], 75.4, 1.4, color=CREAM)
@sc("05e", EUS, dict(kh=KHm, mos=MOS71))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH)
    gline(fr, smooth([(33.5, 54.3), (35.8, 54.1), (37.6, 53.9), (39.7, 54.3), (41.5, 54.8)], 8), width=6, color=(120, 40, 34), frac=fr.R(94.9, 1.4), halo=CREAM)
    WTL(fr, 37.6, 53.6, "ЗАСЕЧНЫЕ ЧЕРТЫ", anchor="m", size=21, w="b", a=fr.R(95.4, 0.5))
    WTL(fr, 33.2, 49.2, "ДНЕПР", anchor="r", dx=-10, size=19, a=fr.R(cue(5, "на днепре"), 0.5))
    city(fr, "СЕЧЬ", label="ЗАПОРОЖСКОЕ КАЗАЧЕСТВО", side="r", a=fr.R(cue(5, "запорожское казачество"), 0.5))
# ================================================================ 6
@sc("06a", EUS, dict(kh=KHm, mos=MOS71))
def _(fr, t):
    year(fr, "1571", a=fr.R(0.3, 0.5)); terr(fr, "mos", MOS); terr(fr, "kh", KH); city(fr, "МОСКВА", side="r")
    WTL(fr, 30.0, 55.9, "← ЛИВОНИЯ", anchor="m", size=19, a=fr.R(cue(6, "в ливонии"), 0.5))
    arrow(fr, [(34.0, 46.3), (35.5, 49.5), (36.8, 52.5), (37.3, 54.4), (37.55, 55.5)], cue(6, "ведет на север"), 2.4, color=KH, width=6)
    PQL(fr, 35.3, 49.6, "ДЕВЛЕТ ГИРЕЙ · 40 000", dx=-10, a=fr.R(cue(6, "сорока тысяч"), 0.5), size=22, pad=(10, 7))
    WTL(fr, 36.2, 54.6, "ОКА", anchor="r", dx=-12, size=19, a=fr.R(cue(6, "через оку"), 0.5))
@sc("06b", cam_box(30.0, 54.0, 43.0, 58.0), dict(kh=KHm, mos=MOS71))
def _(fr, t):
    terr(fr, "mos", MOS); terr(fr, "kh", KH); city(fr, "МОСКВА", side="l")
    city(fr, "КАЗАНЬ", side="r", a=fr.R(cue(6, "казань"), 0.4)); city(fr, "АСТРАХАНЬ", side="r", a=fr.R(cue(6, "астрахань"), 0.4))
    pulse(fr, C["КАЗАНЬ"], cue(6, "казань"), color=CREAM); pulse(fr, C["АСТРАХАНЬ"], cue(6, "астрахань"), color=CREAM)
@sc("06c", MOSR, dict(mos=MOS71))
def _(fr, t):
    year(fr, "1572", a=fr.R(39.6, 0.5)); city(fr, "МОСКВА", side="r")
    arrow(fr, [(37.2, 53.2), (37.4, 54.3), (37.5, 55.15)], 40.8, 2.0, color=KH, width=6)
    WTL(fr, 36.9, 54.85, "ОКА", anchor="r", dx=-14, size=19, a=fr.R(40.6, 0.5))
    city(fr, "МОЛОДИ", side="l", a=fr.R(cue(6, "у села молоди"), 0.5)); pulse(fr, C["МОЛОДИ"], cue(6, "у села молоди"), color=CREAM)
    PQ(fr, W / 2, 930, "МИХАИЛ ВОРОТЫНСКИЙ", a=fr.R(cue(6, "михаила"), 0.5), size=28)
@sc("06d", MOSR, dict(mos=MOS71))
def _(fr, t):
    year(fr, "1591", a=fr.R(83.5, 0.5)); city(fr, "МОСКВА", side="r")
    arrow(fr, [(37.0, 53.2), (37.3, 54.4), (37.55, 55.55)], 84.6, 2.2, color=KH, width=6)
    city(fr, "ДОНСКОЙ", label="ДОНСКОЙ МОНАСТЫРЬ", side="l", a=fr.R(cue(6, "донской монастырь"), 0.5))
# ================================================================ 7
@sc("07a", cam_box(16.0, 50.0, 38.0, 52.0), dict(kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH)
    arrow(fr, [(35.6, 45.3), (40.0, 44.0), (44.0, 42.6)], cue(7, "от кавказа"), 1.2, color=KH, width=4.5)
    WTL(fr, 44.5, 42.4, "КАВКАЗ", size=20, a=fr.R(cue(7, "от кавказа"), 0.4))
    arrow(fr, [(33.4, 45.8), (28.5, 46.8), (23.0, 47.2), (19.5, 47.4)], cue(7, "до венгрии") - 0.4, 1.2, color=KH, width=4.5)
    WTL(fr, 19.4, 47.4, "ВЕНГРИЯ", anchor="r", dx=-12, size=20, a=fr.R(cue(7, "до венгрии"), 0.4))
# ================================================================ 8
@sc("08a", EU, dict(kh=KHm, plc=PLCm, mos=MOS71))
def _(fr, t):
    year(fr, "XVII ВЕК", a=fr.R(0.2, 0.5))
    terr(fr, "plc", POL, fr.R(cue(8, "речью посполитой"), 0.8)); terr(fr, "mos", MOS, fr.R(cue(8, "московским царством"), 0.8)); terr(fr, "kh", KH)
    big(fr, 22.5, 52.6, "РЕЧЬ ПОСПОЛИТАЯ", a=fr.R(cue(8, "речью посполитой"), 0.5), size=22, sp=5)
    big(fr, 41.0, 56.2, "МОСКОВСКОЕ ЦАРСТВО", a=fr.R(cue(8, "московским царством"), 0.5), size=22, sp=5)
    tp = cue(8, "поминки")
    arrow(fr, [(27.0, 51.0), (31.0, 48.5), (33.6, 46.4)], tp, 1.4, color=CREAM, dash=(10, 7)); arrow(fr, [(37.4, 55.2), (36.4, 50.5), (34.6, 46.6)], tp + 0.3, 1.4, color=CREAM, dash=(10, 7))
    PQ(fr, W / 2, 930, "ПОМИНКИ", a=fr.R(tp, 0.5), size=28)
@sc("08b", EUW, dict(kh=KHm, plc=PLCm, ukr=UKRm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "kh", KH); year(fr, "1648", a=fr.R(17.3, 0.4))
    terr(fr, "ukr", COS, fr.R(cue(8, "на украине"), 0.8)); big(fr, 30.5, 49.8, "УКРАИНА", a=fr.R(cue(8, "на украине"), 0.4), size=24)
@sc("08c", EUW, dict(kh=KHm, plc=PLCm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "kh", KH); year(fr, "1651", a=fr.R(46.1, 0.4))
    city(fr, "БЕРЕСТЕЧКО", side="t", a=fr.R(cue(8, "под берестечком"), 0.5)); pulse(fr, C["БЕРЕСТЕЧКО"], cue(8, "под берестечком"), color=CREAM)
    arrow(fr, [(25.4, 50.1), (28.5, 48.6), (32.5, 47.0), (33.8, 46.3)], cue(8, "уходит с поля"), 2.2, color=KH, width=4.5, dash=(10, 7))
@sc("08d", EU, dict(kh=KHm, plc=PLCm, mos=MOS71, left=LEFTm))
def _(fr, t):
    terr(fr, "plc", POL); terr(fr, "mos", MOS); terr(fr, "kh", KH); year(fr, "1654", a=fr.R(67.8, 0.4))
    terr(fr, "left", MOS, fr.R(cue(8, "присягают"), 1.2))
    arrow(fr, [(32.5, 50.0), (35.0, 53.0), (37.3, 55.4)], cue(8, "московскому царю"), 1.4, color=COS, width=4)
# ================================================================ 9
@sc("09a", CRS, dict(kh=KHm, burn=BURNm))
def _(fr, t):
    terr(fr, "kh", KH, 0.5); terr(fr, "burn", (60, 40, 26), 0.5 * fr.R(cue(9, "выжигает траву") - 0.3, 1.4), border=False)
    city(fr, "ПЕРЕКОП", label="", a=0.9)
@sc("09b", cam_box(30.0, 41.0, 43.8, 53.0), dict(kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH); city(fr, "ПЕРЕКОП", side="l", a=fr.R(cue(9, "до перекопа"), 0.5))
    PQ(fr, W / 2, 180, "ВАСИЛИЙ ГОЛИЦЫН", a=fr.R(cue(9, "голицына"), 0.5), size=26)
    year(fr, "1687", a=fr.R(cue(9, "восемьдесят седьмом"), 0.4) * (1 - fr.R(cue(9, "восемьдесят девятом"), 0.3)))
    year(fr, "1689", a=fr.R(cue(9, "восемьдесят девятом"), 0.4))
    arrow(fr, [(35.0, 51.0), (35.0, 48.8), (34.4, 47.4)], cue(9, "восемьдесят седьмом"), 1.4, color=MOS, width=5)
    arrow(fr, [(35.6, 51.0), (35.0, 48.0), (33.8, 46.4)], cue(9, "восемьдесят девятом"), 1.6, color=MOS, width=5)
    arrow(fr, [(33.4, 46.5), (33.3, 48.5), (34.3, 50.6)], cue(9, "повернула назад"), 1.4, color=MOS, width=4, dash=(10, 7))
@sc("09c", CR, dict(kh=KHin, ottc=OTTCm))
def _(fr, t):
    terr(fr, "kh", KH, 0.6); terr(fr, "ottc", OTT, 0.6)
    arrow(fr, [(33.7, 46.5), (33.75, 45.7), (33.85, 44.85)], 46.9, 2.2, color=MOS, width=6)
    city(fr, "БАХЧИСАРАЙ", side="r", a=fr.R(cue(9, "занимает бахчисарай"), 0.5)); pulse(fr, C["БАХЧИСАРАЙ"], cue(9, "столица горит"), color=(232, 120, 52), n=3)
@sc("09d", cam_box(22.0, 38.0, 43.5, 51.5), dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH); year(fr, "1711", a=fr.R(cue(9, "одиннадцатом"), 0.4))
    WTL(fr, 27.4, 48.4, "ПРУТ", anchor="r", dx=-10, size=20, w="b", a=fr.R(cue(9, "на реке прут"), 0.4))
    x = cue(9, "окружила"); fr.dot(*C["ПРУТ"], r=9, color=MOS, a=fr.R(x - 1.0, 0.5))
    for i, pts in enumerate([[(26.6, 45.6), (27.5, 46.8), (27.8, 47.4)], [(29.4, 46.0), (28.6, 46.9), (28.1, 47.4)], [(30.0, 47.6), (28.8, 47.6)]]):
        arrow(fr, pts, x + i * 0.25, 1.0, color=OTT if i < 2 else KH, width=4.5)
# ================================================================ 10
@sc("10a", BSEA, dict(kh=KHm, ott=OTTm))
def _(fr, t):
    year(fr, "1768–1774", a=fr.R(0.2, 0.4) * (1 - fr.R(cue(10, "в июле"), 0.3))); year(fr, "1774", a=fr.R(cue(10, "в июле"), 0.4))
    terr(fr, "ott", OTT); terr(fr, "kh", KH)
    city(fr, "КЮЧУК_КАЙНАРДЖИ", side="r", a=fr.R(cue(10, "кючук кайнарджи"), 0.5))
    gline(fr, smooth([(33.8, 46.6), (35.0, 47.8), (37.0, 47.6), (38.3, 47.1)], 8), width=4, color=CREAM, frac=fr.R(cue(10, "объявлено независимым"), 1.2), halo=DARK)
    PQ(fr, W / 2, 930, "ОБЪЯВЛЕНО НЕЗАВИСИМЫМ", a=fr.R(cue(10, "объявлено независимым"), 0.5), size=28)
@sc("10b", BSEA, dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", KH)
    k = fr.R(28.2, 0.3) * (1 - fr.R(cue(10, "своей армии"), 1.2))
    gline(fr, smooth([(33.8, 45.2), (31.5, 43.0), (29.3, 41.3)], 8), width=3.5, color=CREAM, dash=(10, 7), a=k, halo=DARK)
    for nm in ("КЕРЧЬ", "ЕНИ_КАЛЕ"):
        fr.dot(*C[nm], r=7, color=MOS, a=fr.R(cue(10, "керчь"), 0.4))
    WTL(fr, 36.5, 45.15, "КЕРЧЬ · ЕНИ-КАЛЕ", dx=10, dy=24, size=19, a=fr.R(cue(10, "керчь"), 0.4))
    sea(fr, 36.6, 46.2, "АЗОВСКОЕ МОРЕ", a=fr.R(cue(10, "азовскому морю"), 0.4), size=17)
@sc("10c", CR, dict(kh=KHin, ottc=OTTCm))
def _(fr, t):
    terr(fr, "kh", KH, 0.6); terr(fr, "ottc", KH, 0.6)
    for i, ll in enumerate([(34.1, 45.0), (33.75, 44.75), (35.3, 45.05), (36.4, 45.3), (33.9, 45.8)]):
        x, y = P(fr.cam, *ll); a = fr.R(64.4 + i * 0.4, 0.4)
        alpha_draw(fr, lambda d, c, x=x, y=y: d.rectangle([s(x - 9), s(y - 9), s(x + 9), s(y + 9)], fill=c), MOS, a)
@sc("10d", CRS, dict(kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH); year(fr, "1778", a=fr.R(72.5, 0.4))
    arrow(fr, [(34.6, 45.2), (35.6, 46.6), (37.4, 47.1)], cue(10, "выводят христиан"), 2.0, color=CREAM, width=6)
    PQ(fr, W / 2, 930, "ГРЕКИ · АРМЯНЕ · БОЛЬШЕ 30 000", a=fr.R(cue(10, "греков и армян"), 0.5), size=28)
# ================================================================ 11
@sc("11a", cam_box(30.5, 42.5, 43.3, 48.5), dict(ru=RUm, kh=KHm))
def _(fr, t):
    terr(fr, "kh", KH, 1 - fr.R(28.0, 1.6)); terr(fr, "ru", MOS, fr.R(28.0, 1.6))
    sub(fr, 36.9, 45.0, "ТАМАНЬ", a=fr.R(28.6, 0.4), size=16); sub(fr, 39.8, 45.2, "КУБАНЬ", a=fr.R(28.9, 0.4), size=16)
    PQ(fr, W / 2, 930, "ПРИСЯГА", a=fr.R(cue(11, "приносит присягу"), 0.5), size=28)
@sc("11b", CR, dict(ru=RUm))
def _(fr, t):
    terr(fr, "ru", MOS)
    city(fr, "КАФФА", side="t", a=1 - 0.7 * fr.R(cue(11, "уходят в прошлое"), 0.8))
@sc("11c", cam_box(24.0, 43.0, 34.5, 56.5), dict(ru=RUm, ott=OTTm, mos=MOS71))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "mos", MOS); terr(fr, "ru", MOS)
    for nm, ph in (("ВОРОНЕЖ", "в воронеже"), ("КАЛУГА", "и калуге")):
        city(fr, nm, side="r", a=fr.R(cue(11, ph), 0.4))
    arrow(fr, [(34.0, 45.4), (37.0, 49.0), (39.1, 51.5)], cue(11, "в воронеже") - 0.4, 1.0, color=CREAM, width=4)
    arrow(fr, [(39.0, 51.8), (37.5, 53.5), (36.4, 54.4)], cue(11, "и калуге") - 0.2, 0.8, color=CREAM, width=4)
    arrow(fr, [(36.2, 54.3), (33.5, 49.0), (31.0, 44.0), (29.1, 41.2)], cue(11, "его отпускают"), 1.8, color=CREAM, width=4)
    city(fr, "СТАМБУЛ", side="l", a=fr.R(cue(11, "в стамбуле"), 0.4))
    year(fr, "1787", a=fr.R(cue(11, "восемьдесят седьмом"), 0.4))
    arrow(fr, [(28.9, 40.9), (27.9, 38.6), (28.2, 36.6)], cue(11, "на родос"), 1.4, color=CREAM, width=4)
    city(fr, "РОДОС", side="r", a=fr.R(cue(11, "на родос"), 0.4))
# ================================================================ 12
@sc("12a", cam_box(22.0, 42.0, 36.0, 48.5), dict(kh=KHm, ott=OTTm))
def _(fr, t):
    terr(fr, "ott", OTT); terr(fr, "kh", MOS, 0.7)
    big(fr, 34.2, 45.45, "КРЫМСКИЕ ТАТАРЫ", a=fr.R(20.3, 0.5), size=22, sp=5)
    big(fr, 32.5, 39.3, "ОСМАНСКАЯ ИМПЕРИЯ", a=fr.R(cue(12, "в османскую империю"), 0.5), size=22, sp=5)
    for i, pts in enumerate([[(33.4, 45.2), (30.5, 44.6), (28.4, 44.2)], [(34.2, 44.6), (33.0, 42.5), (32.0, 40.6)], [(35.0, 44.8), (36.0, 42.6), (36.4, 41.3)]]):
        arrow(fr, pts, cue(12, "многие уехали") + i * 0.4, 1.4, color=CREAM, width=4)
    PQ(fr, W / 2, 930, "ПОЧТИ 200 000 · ДВЕ ТРЕТИ", a=fr.R(cue(12, "почти двести тысяч"), 0.5), size=28)
@sc("12b", cam_box(28.0, 75.0, 36.0, 60.0), dict(kh=KHm))
def _(fr, t):
    year(fr, "МАЙ 1944", a=fr.R(41.5, 0.4))
    arrow(fr, [(34.5, 45.4), (46.0, 45.0), (58.0, 42.5), (66.0, 40.6)], cue(12, "в среднюю азию"), 1.8, color=CREAM, width=5)
    arrow(fr, [(34.8, 45.8), (45.0, 52.5), (58.0, 57.2)], cue(12, "на урал") - 1.0, 1.0, color=CREAM, width=5)
    big(fr, 66.0, 41.8, "СРЕДНЯЯ АЗИЯ", a=fr.R(cue(12, "в среднюю азию"), 0.5), size=22, sp=5); big(fr, 59.5, 58.3, "УРАЛ", a=fr.R(cue(12, "на урал"), 0.5), size=22, sp=5)
@sc("12c", cam_box(28.0, 75.0, 36.0, 60.0), dict(kh=KHm))
def _(fr, t):
    year(fr, "1989", a=fr.R(65.4, 0.4))
    arrow(fr, [(66.0, 40.6), (58.0, 42.5), (46.0, 45.0), (35.0, 45.4)], cue(12, "начали возвращаться"), 2.0, color=KH, width=5)
    arrow(fr, [(58.0, 57.2), (45.0, 52.5), (35.2, 45.9)], cue(12, "начали возвращаться") + 0.3, 2.0, color=KH, width=5)
    PQ(fr, W / 2, 930, "ДОМОЙ", a=fr.R(cue(12, "домой"), 0.5), size=28)
@sc("12d", GH, dict(gh=GHm, kh=KHm))
def _(fr, t):
    terr(fr, "gh", HORDE, 0.65, border=True); terr(fr, "kh", KH)
    PQ(fr, W / 2, 930, "ПОСЛЕДНИЙ ОСКОЛОК ЗОЛОТОЙ ОРДЫ", a=fr.R(cue(12, "последним осколком"), 0.5), size=28)
@sc("12e", EU, dict(kh=KHm, plc=PLCm, mos=MOS71, ott=OTTm))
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
            im = s_.frame(s_.dur * 0.97).resize((768, 432), Image.LANCZOS); d = ImageDraw.Draw(im); d.rectangle([0, 0, 250, 20], fill=(17, 17, 17))
            d.text((6, 4), f"{n}  ch{s_.ch} {s_.t0 + s_.dur * 0.97:5.1f}", fill=(255, 255, 255)); ims.append(im)
            s_.masks = {}; s_._cam = None; s_.base = None; s_.rmask = None; s_.rm = None; s_.lm = None
        cols = 4; sh = Image.new("RGB", (cols * 768, ((len(ims) + cols - 1) // cols) * 432), (17, 17, 17))
        for i, im in enumerate(ims): sh.paste(im, (i % cols * 768, i // cols * 432))
        sh.save(out, quality=88)
    else:
        os.makedirs(f"{HERE}/out", exist_ok=True)
        for n in sys.argv[2:]:
            t0 = time.time(); SC[n].render(f"{HERE}/out"); print(n, round(time.time() - t0, 1), flush=True)
