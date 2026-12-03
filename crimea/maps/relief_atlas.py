# Атласы рельефа для карт «Крымского ханства»: цвета Natural Earth II (природный покров) × освещённый рельеф Copernicus DEM GLO-90.
# Запуск: python3 relief_atlas.py fetch | build   → /tmp/relief/atlas_{wide,core,detail}.npz (не в git; пересобирается этим скриптом)
import os, sys, glob, numpy as np
from concurrent.futures import ThreadPoolExecutor
CA = os.path.expanduser('~/.ccr/ca-bundle.crt')
os.environ.update(GDAL_CURL_CA_BUNDLE=CA, SSL_CERT_FILE=CA, CURL_CA_BUNDLE=CA, GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='3', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
import rasterio
from rasterio.windows import from_bounds
from PIL import Image
from scipy import ndimage as nd
R = '/tmp/relief'
ATL = {  # name: lon0, lon1, lat0, lat1, px/deg, z (вертикальное преувеличение)
    'wide':   (-12, 98, 22, 66, 40, 3.4),
    'core':   (8, 54, 40, 58, 120, 3.0),
    'detail': (31, 38, 43, 47, 480, 1.7),
    'local':  (33, 36, 44, 46, 1200, 1.4),
}
def fetch(name):
    lon0, lon1, lat0, lat1, px, z = ATL[name]; d = f'{R}/t_{name}'; os.makedirs(d, exist_ok=True)
    def get(ll):
        la, lo = ll; ew = 'E' if lo >= 0 else 'W'; n = f"Copernicus_DSM_COG_30_N{la:02d}_00_{ew}{abs(lo):03d}_00_DEM"; out = f"{d}/{la}_{lo}.npy"
        if os.path.exists(out) or os.path.exists(out + '.none'): return
        try:
            with rasterio.open(f"/vsicurl/https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif") as s:
                a = s.read(1, out_shape=(px, max(4, round(px * s.width / s.height))), resampling=rasterio.enums.Resampling.average)
            np.save(out, a.astype('f4'))
        except Exception as e: open(out + '.none', 'w').write(str(e)[:200])
    with ThreadPoolExecutor(8) as ex: list(ex.map(get, [(la, lo) for la in range(lat0, lat1) for lo in range(lon0, lon1)]))
def mosaic(name):
    lon0, lon1, lat0, lat1, px, z = ATL[name]; g = np.zeros(((lat1 - lat0) * px, (lon1 - lon0) * px), 'f4')
    for f in glob.glob(f'{R}/t_{name}/*.npy'):
        la, lo = map(int, os.path.basename(f)[:-4].split('_')); a = np.load(f); a[a < -500] = 0
        a = np.asarray(Image.fromarray(a).resize((px, px), Image.BILINEAR)); r = (lat1 - la - 1) * px; c = (lo - lon0) * px
        g[r:r + px, c:c + px] = a
    return g
M0 = np.array([0.52, 0.55, 0.42], 'f4')   # общий центр контраста (средний цвет широкого атласа) — одинаковый для всех атласов
def build(name):
    lon0, lon1, lat0, lat1, px, z = ATL[name]; g = mosaic(name)
    lat = lat1 - (np.arange(g.shape[0]) + .5) / px
    dx = (111320 / px) * np.cos(np.radians(lat))[:, None]; dy = 111320 / px
    gy = np.gradient(g, axis=0) / dy; gx = np.gradient(g, axis=1) / dx
    sl = np.arctan(z * np.hypot(gx, gy)); asp = np.arctan2(-gx, -gy); az, alt = np.radians(315), np.radians(42)
    hs = np.sin(alt) * np.cos(sl) + np.cos(alt) * np.sin(sl) * np.cos(az - asp)
    with rasterio.open(f'{R}/NE2_HR_LC.tif') as ne:
        win = from_bounds(lon0 - .5, lat0 - .5, lon1 + .5, lat1 + .5, ne.transform); rgb = ne.read(window=win).astype('f4') / 255; t = ne.window_transform(win)
    LAT = lat[:, None]; LON = lon0 + (np.arange(g.shape[1]) + .5)[None, :] / px
    nr = (LAT - t.f) / t.e - .5 + 0 * LON; nc = (LON - t.c) / t.a - .5 + 0 * LAT
    col = np.stack([nd.map_coordinates(nd.gaussian_filter(c, 1.0), [nr, nc], order=1) for c in rgb], -1)
    col = np.clip(M0 + (col - M0) * 1.45, 0, 1) ** 1.15
    gr = col.mean(-1, keepdims=True); col = np.clip(gr + (col - gr) * 1.35, 0, 1)
    gr = col.mean(-1, keepdims=True); col = np.clip(gr + (col - gr) * 0.85, 0, 1) ** 1.45 * .84
    hi = np.clip((g - 700) / 1800, 0, 1)[..., None]; col = col * (1 - .45 * hi) + np.array([.52, .49, .45]) * .45 * hi
    sh = np.clip(.70 + 1.05 * (hs - 0.669), .30, 1.32)[..., None]
    np.savez_compressed(f'{R}/atlas_{name}.npz', rgb=(np.clip(col * sh, 0, 1) * 255).astype('u1'), box=np.array([lon0, lon1, lat0, lat1, px], 'f8'))
    print(name, g.shape, flush=True)
if __name__ == '__main__':
    for n in (sys.argv[2:] or ATL):
        (fetch if sys.argv[1] == 'fetch' else build)(n)
