import os, sys, numpy as np, rasterio
from concurrent.futures import ThreadPoolExecutor
os.environ.update(GDAL_CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'),SSL_CERT_FILE=os.path.expanduser('~/.ccr/ca-bundle.crt'),CURL_CA_BUNDLE=os.path.expanduser('~/.ccr/ca-bundle.crt'), GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', GDAL_HTTP_MAX_RETRY='3', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
PX=120  # px per degree latitude
def get(ll):
    la,lo=ll; ew='E' if lo>=0 else 'W'
    n=f"Copernicus_DSM_COG_30_N{la:02d}_00_{ew}{abs(lo):03d}_00_DEM"
    out=f"/tmp/relief/w/{la}_{lo}.npy"
    if os.path.exists(out) or os.path.exists(out+'.none'): return
    try:
        with rasterio.open(f"/vsicurl/https://copernicus-dem-90m.s3.amazonaws.com/{n}/{n}.tif") as s:
            a=s.read(1,out_shape=(PX,max(4,round(PX*s.width/s.height))),resampling=rasterio.enums.Resampling.average)
        np.save(out,a.astype('f4'))
    except Exception as e:
        open(out+'.none','w').write(str(e)[:200])
tiles=[(la,lo) for la in range(40,58) for lo in range(8,54)]
with ThreadPoolExecutor(8) as ex: list(ex.map(get,tiles))
print(len(os.listdir('/tmp/relief/w')))
