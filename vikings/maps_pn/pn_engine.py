"""Pantheon-style maps for the Russian Vikings film: Cliopatria polities (CC BY 4.0) over Natural Earth, 2560x1440, 60 fps.
Keyframes (one per year) are drawn with geopandas/matplotlib 10 % oversize; camera, crossfades, hand-drawn routes, labels and plaques are composited per frame in PIL.
Data paths: AIM_GEO (default /home/claude/data). Borders come from the dataset; routes and markers are drawn by hand from the script's sources."""
import warnings; warnings.filterwarnings("ignore")
import os, subprocess, numpy as np, geopandas as gpd, shapely
from shapely.geometry import box
from pyproj import Transformer
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont

GEO = os.environ.get("AIM_GEO", "/home/claude/data"); HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 2560, 1440, 60; KW, KH = 2816, 1584; S = W / 1920
SEA, LAND, EDGE = "#0b1114", "#2b2721", "#1a1713"
GOLD = (212, 169, 79); GOLD_HI = (243, 220, 154); CREAM = (241, 231, 208); MUTED = (176, 160, 128); INK = (15, 12, 9)
FD = "/usr/share/fonts/opentype/inter/"; FORUM = os.environ.get("AIM_FORUM", "/home/claude/fonts/Forum-Regular.ttf")
def F(name, size): return ImageFont.truetype(FD + f"Inter-{name}.otf", int(size * S))
def FF(size): return ImageFont.truetype(FORUM, int(size * S))
def ease(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)

_G = None
def polities():
    global _G
    if _G is None:
        p = f"{GEO}/geo/viking_age.gpkg"
        if not os.path.exists(p):
            g = gpd.read_file(f"{GEO}/geo/cliopatria.geojson"); g = g[(g.Type == "POLITY") & (~g.Name.str.startswith("(")) & (g.FromYear <= 1100) & (g.ToYear >= 700)]
            g = g[g.intersects(box(-80, 30, 70, 75))]; g.to_file(p, driver="GPKG")
        _G = gpd.read_file(p)
    return _G

def _chaikin(c, it=3):
    c = np.asarray(c, float)[:-1]
    for _ in range(it):
        n = np.roll(c, -1, axis=0); q = 0.75 * c + 0.25 * n; r = 0.25 * c + 0.75 * n; c = np.empty((2 * len(q), 2)); c[0::2] = q; c[1::2] = r
    return np.vstack([c, c[:1]])
def _round(g):
    if g.is_empty: return g
    if g.geom_type == "Polygon":
        if len(g.exterior.coords) < 5: return g
        return shapely.Polygon(_chaikin(g.exterior.coords), [_chaikin(i.coords) for i in g.interiors if len(i.coords) >= 5])
    if hasattr(g, "geoms"): return shapely.unary_union([_round(p) for p in g.geoms if p.geom_type in ("Polygon", "MultiPolygon")])
    return g
def smooth(geoms, tol):
    """Cliopatria polygons are traced from raster maps and their borders run in 6-9 km stair steps. Simplify all polities of one year together
    (shared borders stay shared), then round the corners. Positions move by less than the tolerance."""
    try: gs = list(shapely.coverage_simplify(np.array(geoms, dtype=object), tol))
    except Exception: gs = [g.simplify(tol, preserve_topology=True) for g in geoms]
    return [_round(g).buffer(0) for g in gs]

class Map:
    def __init__(s, name, crs, center, width_km, gold, tone, dim="#45403a", tol_km=14):
        """center = (lon, lat) of the key frame, width_km = its width; gold = names drawn as the main object; tone = {name: colour} for neighbours"""
        s.name, s.crs, s.gold, s.tone, s.dim, s.tol = name, crs, set(gold), tone, dim, tol_km * 1e3
        s.tr = Transformer.from_crs(4326, crs, always_xy=True); cx, cy = s.tr.transform(*center)
        s.VW = width_km * 1e3; s.VH = s.VW * KH / KW; s.x0, s.x1, s.y0, s.y1 = cx - s.VW / 2, cx + s.VW / 2, cy - s.VH / 2, cy + s.VH / 2
        m = 6; lo0, la0, lo1, la1 = Transformer.from_crs(crs, 4326, always_xy=True).transform_bounds(s.x0, s.y0, s.x1, s.y1); bb = box(lo0 - m, la0 - m, lo1 + m, la1 + m)
        g = polities(); g = g[g.intersects(bb)].copy(); g["geometry"] = g.geometry.intersection(bb); s.g = g[~g.is_empty].to_crs(crs)
        def ne(f):
            d = gpd.read_file(f"{GEO}/{f}.geojson"); d["geometry"] = d.geometry.intersection(bb); return d[~d.is_empty].to_crs(crs)
        s.land, s.lakes = ne("ne_50m_land"), ne("ne_50m_lakes")
        s.lu = s.land.union_all(); s.g["geometry"] = s.g.geometry.buffer(0)          # dataset coastlines are coarse: cut polities by the Natural Earth coast
        s.dir = f"{HERE}/key_{name}"; os.makedirs(s.dir, exist_ok=True); s._k = {}
    def px(s, lon, lat):
        x, y = s.tr.transform(lon, lat); return ((x - s.x0) / s.VW * KW, (s.y1 - y) / s.VH * KH)
    def at(s, y): return s.g[(s.g.FromYear <= y) & (s.g.ToYear >= y)]
    def key(s, y):
        if y in s._k: return s._k[y]
        p = f"{s.dir}/{y}.png"
        if not os.path.exists(p):
            fig = plt.figure(figsize=(KW / 100, KH / 100), dpi=100); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off(); fig.patch.set_facecolor(SEA)
            s.land.plot(ax=ax, color=LAND, linewidth=0); cur = s.at(y).copy()
            cur["geometry"] = smooth(list(cur.geometry), s.tol); cur["geometry"] = cur.geometry.buffer(0).intersection(s.lu); cur = cur[~cur.is_empty]          # smooth, then cut by the Natural Earth coast
            for r in cur.itertuples():
                if r.Name not in s.gold: gpd.GeoSeries([r.geometry]).plot(ax=ax, color=s.tone.get(r.Name, s.dim), edgecolor=EDGE, linewidth=1.1)
            gg = cur[cur.Name.isin(s.gold)]
            if len(gg): gg.plot(ax=ax, color="#d4a94f", edgecolor="#f3dc9a", linewidth=2.2)
            s.lakes.plot(ax=ax, color=SEA, linewidth=0)
            ax.set_xlim(s.x0, s.x1); ax.set_ylim(s.y0, s.y1); ax.set_aspect("auto")          # geopandas.plot resets the aspect: without this the map is squeezed
            fig.savefig(p, facecolor=fig.get_facecolor()); plt.close(fig)
        s._k[y] = Image.open(p).convert("RGB"); return s._k[y]

_vig = None
def vignette(im):
    global _vig
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; _vig = np.clip(1 - 0.55 * (((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H / 2) / (H * 0.62)) ** 2), 0.35, 1)[..., None].astype(np.float32)
    return Image.fromarray((np.asarray(im) * _vig).astype(np.uint8))

def wrap(d, text, font, maxw):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + [cur]

def plaque(d, title, text, a, corner="bl", width=680):
    """event plaque: gold bar, title in Forum, text in Inter; corner bl/br/tl/tr so that it never covers the place of the event"""
    if a <= 0: return
    ft, fx = FF(54), F("Medium", 34); lines = wrap(d, text, fx, (width - 80) * S) if text else []; ph = (92 + 46 * len(lines)) * S if lines else 104 * S; pw = width * S; m = 60 * S
    x0 = m if corner[1] == "l" else W - m - pw; y0 = H - 50 * S - ph if corner[0] == "b" else 210 * S; A = int(255 * a)
    d.rectangle((x0, y0, x0 + pw, y0 + ph), fill=(10, 9, 7, int(242 * a))); d.rectangle((x0, y0, x0 + 5 * S, y0 + ph), fill=GOLD + (A,))
    d.text((x0 + 36 * S, y0 + 62 * S), title, font=ft, fill=GOLD + (A,), anchor="ls")
    for k, ln in enumerate(lines): d.text((x0 + 36 * S, y0 + (110 + 46 * k) * S), ln, font=fx, fill=CREAM + (A,), anchor="ls")

def label(d, xy, text, size, a, color=(220, 208, 182), bold=False, anchor="mm", sp=0):
    if a <= 0: return
    f = F("Bold" if bold else "SemiBold", size); A = int(255 * a)
    d.text(xy, text, font=f, fill=color + (A,), anchor=anchor, stroke_width=int(3 * S), stroke_fill=INK + (A,))

def city(d, xy, name, a, side="r", size=24, color=CREAM):
    if a <= 0: return
    x, y = xy; r = 6 * S; A = int(255 * a); d.ellipse((x - r, y - r, x + r, y + r), fill=color + (A,), outline=INK + (A,), width=int(2 * S))
    d.text((x + (-12 if side == "l" else 12) * S, y - 6 * S), name, font=F("Medium", size), fill=color + (A,), anchor="rm" if side == "l" else "lm", stroke_width=int(3 * S), stroke_fill=INK + (A,))

def route(d, pts, frac, a, color=CREAM, width=5, dash=None):
    """hand-drawn route through screen points, revealed up to frac, with an arrow head"""
    if a <= 0 or frac <= 0: return
    P = np.array(pts, float); seg = np.hypot(*np.diff(P, axis=0).T); L = np.concatenate([[0], np.cumsum(seg)]); tot = L[-1] * min(1.0, frac)
    n = max(2, int(tot / 3)); t = np.linspace(0, tot, n); X = np.interp(t, L, P[:, 0]); Y = np.interp(t, L, P[:, 1]); A = int(255 * a); w = int(width * S)
    if dash:
        for i in range(0, n - 1):
            if (t[i] // (dash * S)) % 2 == 0: d.line([(X[i], Y[i]), (X[i + 1], Y[i + 1])], fill=INK + (A,), width=w + int(4 * S))
        for i in range(0, n - 1):
            if (t[i] // (dash * S)) % 2 == 0: d.line([(X[i], Y[i]), (X[i + 1], Y[i + 1])], fill=color + (A,), width=w)
    else:
        d.line(list(zip(X, Y)), fill=INK + (A,), width=w + int(4 * S), joint="curve"); d.line(list(zip(X, Y)), fill=color + (A,), width=w, joint="curve")
    k = max(0, n - 6); ang = np.arctan2(Y[-1] - Y[k], X[-1] - X[k]); hl = 22 * S
    tip = (X[-1] + np.cos(ang) * hl * 0.6, Y[-1] + np.sin(ang) * hl * 0.6); l = (X[-1] + np.cos(ang + 2.5) * hl, Y[-1] + np.sin(ang + 2.5) * hl); r = (X[-1] + np.cos(ang - 2.5) * hl, Y[-1] + np.sin(ang - 2.5) * hl)
    d.polygon([tip, l, r], fill=color + (A,), outline=INK + (A,))

def bezier(p0, p1, p2, n=40):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * np.array(p0) + 2 * (1 - t) * t * np.array(p1) + t ** 2 * np.array(p2)

def writer(path, crf=14):
    return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", str(crf),
                             "-pix_fmt", "yuv420p", "-movflags", "+faststart", path], stdin=subprocess.PIPE)
