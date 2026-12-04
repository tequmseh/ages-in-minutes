# Карты «Крымского ханства» (RU): движок серии (persia/maps: engine + pe_base) с подложкой нового вида —
# рельеф Copernicus DEM + цвета Natural Earth II из атласов relief_atlas.py. Решение Рустама 3 дек: только для этого выпуска.
import sys, os, json, math
HERE_CR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE_CR, "../../persia/maps"))
from pe_base import *                     # helpers: scene, mover, terr, region, T, TL, PQ, PQL, gline, pline, pulse, M, I, U, Dm, EDGE, alpha_draw
import pe_base, engine, re
from scipy import ndimage as nd
HERE = HERE_CR
engine.K = math.cos(math.radians(48.0))
# ---------------------------------------------------------------- рельефная подложка
_ATL = []
for n in ("wide", "core", "detail", "local"):
    z = np.load(f"/tmp/relief/atlas_{n}.npz"); _ATL.append((z["rgb"].astype(np.float32) / 255, tuple(z["box"])))
SEA_SH = np.array([.21, .36, .40], np.float32); SEA_DP = np.array([.065, .12, .165], np.float32)
def _sample(atl, LON, LAT):
    rgb, (lon0, lon1, lat0, lat1, px) = atl
    r = (lat1 - LAT) * px - .5; c = (LON - lon0) * px - .5
    return np.stack([nd.map_coordinates(rgb[..., k], [r, c], order=1, mode="nearest") for k in range(3)], -1)
def _inside(atl, LON, LAT, fe=0.6):
    lon0, lon1, lat0, lat1, px = atl[1]
    return np.clip(np.minimum.reduce([LON - lon0, lon1 - LON, LAT - lat0, lat1 - LAT]) / fe, 0, 1)[..., None]
def base_image(cam, lm, desert=None):
    clon, clat, S = cam; w, h = W, H                           # подложка в W×H, потом ×SS (рельеф и так мягкий)
    X, Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    LON = clon + (X - W / 2) / (engine.K * S); LAT = clat - (Y - H / 2) / S
    col = _sample(_ATL[0], LON, LAT)
    for i, atl in enumerate(_ATL[1:], 1):
        if (i == 2 and S < 110) or (i == 3 and S < 500): continue
        m = _inside(atl, LON, LAT)
        if m.max() > 0: col = col * (1 - m) + _sample(atl, LON, LAT) * m
    L = np.asarray(lm.resize((w, h), Image.BILINEAR), np.float32) / 255
    q = 2; sm = (np.asarray(lm.resize((w // q, h // q), Image.BILINEAR)) > 127)
    km = nd.distance_transform_edt(~sm) * q * 111.0 / S
    tt = (np.clip(km / 45, 0, 1) ** .7)
    tt = np.asarray(Image.fromarray(tt.astype(np.float32)).resize((w, h), Image.BILINEAR))[..., None]
    sea = SEA_SH * (1 - tt) + SEA_DP * tt
    img = sea * (1 - L[..., None]) + col * L[..., None]
    return Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), "RGB").resize((W * SS, H * SS), Image.BICUBIC)
engine.base_image = base_image
# виньетка и зерно — как в серии, но виньетка сильнее (тёмный вид)
_yy, _xx = np.mgrid[0:H, 0:W].astype(np.float32)
_VIG = (1 - 0.30 * np.clip((((_xx - W / 2) / (W / 2)) ** 2 + ((_yy - H / 2) / (H / 2)) ** 2 - 0.35) / 1.65, 0, 1))[..., None]
_GR = (np.random.default_rng(5).normal(0, 2.6, (H, W, 1))).astype(np.float32)
def _out(self):
    a = np.asarray(self.im.resize((W, H), Image.LANCZOS), np.float32)
    return Image.fromarray(np.clip(a * _VIG + _GR, 0, 255).astype(np.uint8), "RGB")
engine.Frame.out = _out
# ---------------------------------------------------------------- реки и озёра выпуска
RN = {"Danube", "Donau", "Volga", "Dnipro", "Dnepre", "Don", "Dniester", "Vistula", "Oka", "Prut", "Southern Bug", "Kuban", "Kama", "Donets", "Desna",
      "Bratul Chillia", "Bratul Sulina", "Bratul Sfintu Gheorghe", "Ural", "Irtysh", "Tobol", "Nile", "Rosetta Branch", "Damietta Branch", "Daugava", "Neman", "Pripyat"}
def _rivers():
    out = []
    for f in json.load(open(engine.DATA + "/ne_10m_rivers_lake_centerlines.geojson"))["features"]:
        g = f["geometry"]
        if not g or f["properties"].get("name") not in RN: continue
        for l in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
            a = np.asarray(l, dtype=np.float64)[:, :2]
            if len(a) > 2: out.append(a)
    return out
engine.RIVERS = _rivers()
engine.RIVER = (92, 143, 158)
def _river_mask(cam, others=True):
    m = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(m); wd = int(round(max(1.6, min(3.2, cam[2] / 40)) * SS))
    for a in engine.RIVERS:
        p = proj(cam, a)
        if p[:, 0].max() < 0 or p[:, 0].min() > W * SS or p[:, 1].max() < 0 or p[:, 1].min() > H * SS: continue
        d.line(list(map(tuple, p)), fill=255, width=wd, joint="curve")
    return m.point(lambda v: int(v * 0.8))
engine.river_mask = _river_mask
# ---------------------------------------------------------------- камеры, цвета, места
def cam_at(lon, lat, S): return (lon, lat, S)
def cam_box(lon0, lon1, lat0, lat1, mx=40, my=45):
    S = min((H - SAFE - 2 * my) / (lat1 - lat0), (W - 2 * mx) / ((lon1 - lon0) * engine.K))
    return (( lon0 + lon1) / 2, (lat0 + lat1) / 2 - 0.5 * SAFE / S, S)
WHITE = (255, 255, 255); CREAM = (245, 240, 228); DARK = (18, 18, 18)
KH = (196, 150, 52); KH_D = (150, 110, 30)                # Крымское ханство — золотисто-охристый
HORDE = (150, 92, 60)                                     # Орда — бурый
MOS = (172, 64, 58)                                       # Москва / Россия — красный
LIT = (86, 120, 168); POL = (126, 96, 160)                # Литва — синий, Польша / Речь Посполитая — фиолетовый
OTT = (40, 150, 162)                                      # Османская империя — бирюзовый (зелёный сливался с сушей)
COS = (70, 132, 196)                                      # казаки / Гетманщина — синий (в главе 8 Литвы на карте нет)
C = dict(МОСКВА=(37.62, 55.75), КАЗАНЬ=(49.12, 55.79), АСТРАХАНЬ=(48.04, 46.35), КИЕВ=(30.52, 50.45), КРАКОВ=(19.94, 50.06), ВИЛЬНО=(25.28, 54.69),
         ВАРШАВА=(21.01, 52.23), СТАМБУЛ=(28.98, 41.01), БАХЧИСАРАЙ=(33.86, 44.75), КАФФА=(35.38, 45.03), МАНГУП=(33.81, 44.59), КЫРК_ЕР=(33.9255, 44.7405), ДВОРЕЦ=(33.8813, 44.7486),
         САЛАЧИК=(33.906, 44.745), АК_МЕЧЕТЬ=(34.10, 44.95), ПЕРЕКОП=(33.69, 46.16), КЕРЧЬ=(36.47, 45.35), ЕНИ_КАЛЕ=(36.62, 45.36), АЗОВ=(39.42, 47.11),
         САРАЙ=(47.07, 47.17), МОЛОДИ=(37.55, 55.28), РОГАТИН=(24.61, 49.41), КАИР=(31.24, 30.04), РОДОС=(28.22, 36.43), БЕРЕСТЕЧКО=(25.13, 50.36),
         ПРУТ=(27.9, 47.6), КЮЧУК_КАЙНАРДЖИ=(27.63, 44.0), ВОРОНЕЖ=(39.2, 51.67), КАЛУГА=(36.26, 54.51), СЕВАСТОПОЛЬ=(33.52, 44.62), ТАМАНЬ=(36.72, 45.21),
         СЕЧЬ=(35.13, 47.82), ТРАКАЙ=(24.93, 54.65), УГРА=(36.1, 54.45), ТУЛА=(37.62, 54.19), ФЕОДОРО=(33.81, 44.59), ДОНСКОЙ=(37.60, 55.71), ЛИВОНИЯ=(25.6, 57.6))
ICON = {"КИЕВ": "KYIV", "СТАМБУЛ": "CONSTANTINOPLE"}
def city(fr, name, a=1.0, side="r", size=21, label=None, dx=0, dy=0, r=5.5):
    """город: белая точка с тёмным кольцом, белая подпись с тенью (на тёмной подложке)"""
    if a <= 0: return
    lon, lat = C[name]; x, y = P(fr.cam, lon, lat)
    alpha_draw(fr, lambda d, c: d.ellipse([s(x - r - 2.5), s(y - r - 2.5), s(x + r + 2.5), s(y + r + 2.5)], fill=c), DARK, a)
    alpha_draw(fr, lambda d, c: d.ellipse([s(x - r), s(y - r), s(x + r), s(y + r)], fill=c), CREAM, a)
    txt = label if label is not None else name.replace("_", "-")
    if not txt: return
    off = r + 9; ax = {"r": (x + off, y, "l"), "l": (x - off, y, "r"), "t": (x, y - off - size * .5, "m"), "b": (x, y + off + size * .55, "m")}[side]
    WT(fr, ax[0] + dx, ax[1] + dy, txt, size=size, anchor=ax[2], a=a)
def WT(fr, x, y, txt, size=21, w="s", anchor="l", sp=1.4, a=1.0, color=CREAM):
    """белый текст с мягкой тёмной тенью (рисуется в маленьком окне, не во весь кадр)"""
    if a <= 0: return
    f = font(w, s(size)); tw = text_w(txt, f, sp); asc, desc = f.getmetrics(); pad = int(s(8))
    X, Y = s(x), s(y); x0 = X - (tw / 2 if anchor == "m" else tw if anchor == "r" else 0)
    bx, by = int(x0) - pad, int(Y - (asc + desc) / 2) - pad; bw, bh = int(tw) + 2 * pad, int(asc + desc) + 2 * pad
    m = Image.new("L", (bw, bh), 0)
    text_spaced(ImageDraw.Draw(m), (X - bx, Y - by), txt, f, 255, sp, anchor)
    sh = m.filter(ImageFilter.MaxFilter(2 * int(s(1.4)) + 1)).filter(ImageFilter.GaussianBlur(s(2.2)))
    fr.im.paste(DARK, (bx, by, bx + bw, by + bh), sh.point(lambda v: int(v * 0.85 * a)))
    fr.im.paste(color, (bx, by, bx + bw, by + bh), m.point(lambda v: int(v * a))); fr.d = ImageDraw.Draw(fr.im)
def WTL(fr, lon, lat, txt, dx=0, dy=0, **kw):
    x, y = P(fr.cam, lon, lat); WT(fr, x + dx, y + dy, txt, **kw)
def big(fr, lon, lat, txt, a=1.0, size=30, sp=7, dy=0, dx=0):
    WTL(fr, lon, lat, txt, dx=dx, dy=dy, size=size, w="b", anchor="m", sp=sp, a=a)
def sub(fr, lon, lat, txt, a=1.0, size=16, sp=4, dy=0, dx=0):
    WTL(fr, lon, lat, txt, dx=dx, dy=dy, size=size, w="m", anchor="m", sp=sp, a=a)
def sea(fr, lon, lat, txt, a=1.0, size=16):
    WTL(fr, lon, lat, txt, size=size, w="m", anchor="m", sp=6, a=a, color=(150, 182, 190))
def arrow(fr, pts, t0, d=1.6, color=CREAM, width=4.0, a=1.0, dash=None, bend=None):
    p = smooth(pts, 10) if len(pts) > 2 else (arc(pts[0], pts[1], bend) if bend else np.asarray(pts, float))
    gline(fr, p, width=width, frac=fr.R(t0, d), arrow=True, halo=DARK, color=color, a=a, dash=dash)
def year(fr, txt, a=1.0, y=110):
    w = text_w(txt, font("b", s(32)), 0) / SS
    PQ(fr, 64 + w / 2 + 18, y, txt, a=a, size=32)
# ---------------------------------------------------------------- время слов озвучки (из распознавания)
_TM = json.load(open(os.path.join(HERE, "../timing.json")))
def _n(sx): return re.findall(r"[а-яa-z0-9]+", sx.replace("́", "").lower().replace("ё", "е"))
def cue(ch, phrase, nth=1):
    tok = _TM[str(ch)]["tok"]; want = _n(phrase); k = 0
    for i in range(len(tok) - len(want) + 1):
        if [x for x, _ in tok[i:i + len(want)]] == want:
            k += 1
            if k == nth: return float(tok[i][1])
    raise KeyError((ch, phrase))
LAYOUT = json.load(open(os.path.join(HERE, "../layout.json")))
def win(mid, n=1):
    """окно сцены карты по раскладке: (глава, t0, t1) n-го показа"""
    k = 0
    for ch, v in LAYOUT.items():
        for t0, t1, ty, i, tx in v["segs"]:
            if ty == "MAP" and i == mid:
                k += 1
                if k == n: return int(ch), t0, t1
    raise KeyError(mid)
