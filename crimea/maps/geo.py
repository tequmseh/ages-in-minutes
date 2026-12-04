# Границы и маршруты для карт «Крымского ханства».
# Границы держав — набор historical-basemaps (A. Ourednik, GPL-3.0, файлы в hb/), срезы 1400…1783; берег — по Natural Earth (маска суши движка).
# Маршруты: морские — только по воде, сухопутные — только по суше (кратчайший путь по растру суши 0,05°, затем сглаживание).
import json, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops as IC
from skimage.graph import MCP_Geometric
from scipy import ndimage as nd
import engine
from engine import proj, W, H, SS
HERE = os.path.dirname(os.path.abspath(__file__))
_HB = {}
def rings(year, *names, minpts=8):
    if year not in _HB: _HB[year] = json.load(open(f"{HERE}/hb/world_{year}.geojson"))["features"]
    out = []
    for f in _HB[year]:
        g = f["geometry"]
        if not g or f["properties"].get("NAME") not in names: continue
        for po in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            a = np.asarray(po[0], float)[:, :2]
            if len(a) >= minpts and a[:, 0].max() > -15 and a[:, 0].min() < 100: out.append(a)
    if not out: raise KeyError((year, names))
    return out
FEATHER = 1.2      # лёгкое сглаживание края, px при 1920; граница — тонкая линия тона заливки
def _poly(cam, rs, extra_add=(), extra_sub=(), feather=None):
    m = Image.new("L", (W * SS, H * SS), 0); d = ImageDraw.Draw(m)
    for r in rs: d.polygon(list(map(tuple, proj(cam, engine._chaikin(np.asarray(r, float), 3)))), fill=255)
    for r in extra_add: d.polygon(list(map(tuple, proj(cam, engine._chaikin(np.asarray(r, float), 3)))), fill=255)
    for r in extra_sub: d.polygon(list(map(tuple, proj(cam, np.asarray(r, float)))), fill=0)
    if len(rs) > 1:      # соседние куски одной державы (Синяя и Белая Орда и т. п.) после сглаживания расходятся щелью — закрываем
        q = 4; sm = m.resize((m.size[0] // q, m.size[1] // q), Image.BILINEAR); k = 2 * int(SS * 14 / q) + 1
        cl = sm.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.MinFilter(k)).resize(m.size, Image.BILINEAR)
        m = IC.lighter(m, cl.point(lambda v: 255 if v > 127 else 0))
    return m.filter(ImageFilter.GaussianBlur(SS * (FEATHER if feather is None else feather)))
def _mk(raw):
    """маска для terr (по суше) + .edge (граница только по суше) + .raw (многоугольник без обрезки по суше — для вычитаний)"""
    f = lambda cam, lm: IC.multiply(raw(cam), lm)
    f.raw = raw
    f.edge = lambda cam, lm: _edge(raw(cam), lm)
    return f
def G(year, *names, add=(), sub=()):
    """держава по набору historical-basemaps"""
    rs = rings(year, *names)
    return _mk(lambda cam: _poly(cam, rs, add, sub))
def P(poly, feather=None):
    """свой многоугольник (для мелких областей, где набора нет)"""
    pa = [np.asarray(poly, float)]
    return _mk(lambda cam: _poly(cam, pa, feather=feather))
def SUB(a, *bs):
    """a без bs; граница строится по результату, поэтому вырезанная часть получает свою кромку, а старая не просвечивает"""
    return _mk(lambda cam: _sub(a.raw(cam), [b.raw(cam) for b in bs]))
def AND(a, b):
    return _mk(lambda cam: IC.multiply(a.raw(cam), b.raw(cam)))
def _sub(m, bs):
    for b in bs: m = IC.subtract(m, b)
    return m
def _edge(m, lm, px=2.0):
    """граница державы только по суше (берег не обводится): тонкая линия по краю многоугольника"""
    q = 2; sm = m.resize((m.size[0] // q, m.size[1] // q), Image.BILINEAR)
    e = IC.subtract(sm.filter(ImageFilter.MaxFilter(2 * int(px * SS / q / 2) + 1)), sm.filter(ImageFilter.MinFilter(2 * int(px * SS / q / 2) + 1)))
    e = e.point(lambda v: 255 if v > 90 else int(v * 2.8)).resize(m.size, Image.BILINEAR)
    land = lm.filter(ImageFilter.MinFilter(2 * int(SS * 2) + 1))
    return IC.multiply(e, land)
# ---------------------------------------------------------------- растр суши для маршрутов
_G = {}
STEP = 0.05; LON0, LON1, LAT0, LAT1 = -12, 98, 22, 66
def _grid():
    if "land" in _G: return _G["land"]
    w = int((LON1 - LON0) / STEP); h = int((LAT1 - LAT0) / STEP)
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    pj = lambda a: [((x - LON0) / STEP, (LAT1 - y) / STEP) for x, y in a]
    for r in engine.LAND10: d.polygon(pj(r), fill=255)
    for r in list(engine.HOLES) + list(engine.LAKES): d.polygon(pj(r), fill=0)
    _G["land"] = np.asarray(m) > 127
    return _G["land"]
def _ij(lon, lat): return int(round((LAT1 - lat) / STEP)), int(round((lon - LON0) / STEP))
def _ll(i, j): return LON0 + j * STEP, LAT1 - i * STEP
def _ok(kind, margin_km):
    key = ("ok", kind, margin_km)
    if key not in _G:
        land = _grid(); m = ~land if kind == "sea" else land
        if margin_km > 0: m = nd.binary_erosion(m, iterations=max(1, int(margin_km / (STEP * 111))))
        _G[key] = m
    return _G[key]
def _los(ok, a, b, free_a=0.0, free_b=0.0):
    a = np.asarray(a); b = np.asarray(b); L = np.hypot(*(b - a)); n = max(2, int(L / (STEP * 0.5)))
    for k in range(n + 1):
        p = a + (b - a) * k / n
        if np.hypot(*(p - a)) < free_a or np.hypot(*(p - b)) < free_b: continue
        i, j = _ij(*p)
        if not (0 <= i < ok.shape[0] and 0 <= j < ok.shape[1]) or not ok[i, j]: return False
    return True
def _chaikin_open(p, n=3):
    p = np.asarray(p, float)
    for _ in range(n):
        q = [p[0]]
        for a, b in zip(p[:-1], p[1:]): q += [0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b]
        q.append(p[-1]); p = np.asarray(q)
    return p
def route(kind, *pts, margin_km=None, free=0.35, curve=3):
    """kind='sea' — путь только по воде (с отступом от берега), 'land' — только по суше; pts — опорные точки (lon, lat) по порядку.
    Кратчайший путь по растру → «натяжка нити» (прямые отрезки, пока они не выходят из своей среды) → скругление углов."""
    land = _grid(); mk = (8 if kind == "sea" else 0) if margin_km is None else margin_km
    ok = _ok(kind, mk); key = ("cost", kind, mk)
    if key not in _G: _G[key] = np.where(ok, 1.0, 1e5)
    out = []
    for a, b in zip(pts, pts[1:]):
        ia, ib = _ij(*a), _ij(*b)
        m = MCP_Geometric(_G[key]); m.find_costs([ia], [ib]); path = [_ll(i, j) for i, j in m.traceback(ib)]
        path[0] = a; path[-1] = b
        res = [path[0]]; i = 0; n = len(path)
        while i < n - 1:
            j = n - 1
            while j > i + 1 and not _los(ok, path[i], path[j], free if i == 0 else 0, free if j == n - 1 else 0): j -= 1
            res.append(path[j]); i = j
        out += res if not out else res[1:]
    p = _chaikin_open(out, curve) if curve and len(out) > 2 else np.asarray(out, float)
    return [tuple(x) for x in p]
