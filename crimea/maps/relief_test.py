import json, glob, os, numpy as np, rasterio
from rasterio.windows import from_bounds
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as nd
D='/home/claude/ages-in-minutes/maps/data'
W,H,SS=2560,1440,2
LAT0,LAT1=40.5,57.3; KL=np.cos(np.radians(48.5))
LON0=30.6-(LAT1-LAT0)*W/H/KL/2; LON1=30.6+(LAT1-LAT0)*W/H/KL/2
def proj(a,ss=1):
    a=np.asarray(a,float); return np.stack([(a[:,0]-LON0)/(LON1-LON0)*W*ss,(LAT1-a[:,1])/(LAT1-LAT0)*H*ss],1)
# ---- DEM mosaic, 120 px / degree
PX=120; g=np.zeros(((58-40)*PX,(54-8)*PX),'f4')
for f in glob.glob('/tmp/relief/w/*.npy'):
    la,lo=map(int,os.path.basename(f)[:-4].split('_')); a=np.load(f); a[a<-500]=0
    a=np.asarray(Image.fromarray(a).resize((PX,PX),Image.BILINEAR))
    r=(58-la-1)*PX; c=(lo-8)*PX; g[r:r+PX,c:c+PX]=a
lat_r=58-(np.arange(g.shape[0])+.5)/PX
dx=(111320/PX)*np.cos(np.radians(lat_r))[:,None]; dy=111320/PX
gy=np.gradient(g,axis=0)/dy; gx=np.gradient(g,axis=1)/dx
z=3.0; sl=np.arctan(z*np.hypot(gx,gy)); asp=np.arctan2(-gx,-gy)
az,alt=np.radians(315),np.radians(42)
hs=np.sin(alt)*np.cos(sl)+np.cos(alt)*np.sin(sl)*np.cos(az-asp)
# sample onto output grid
yy,xx=np.mgrid[0:H,0:W]; lon=LON0+(xx+.5)/W*(LON1-LON0); lat=LAT1-(yy+.5)/H*(LAT1-LAT0)
R=(58-lat)*PX-.5; C=(lon-8)*PX-.5
hs=nd.map_coordinates(nd.gaussian_filter(hs,0.7),[R,C],order=1)
el=nd.map_coordinates(g,[R,C],order=1)
# ---- land mask from Natural Earth (same geometry as series), Caspian cut out
m=Image.new('L',(W*SS,H*SS),0); d=ImageDraw.Draw(m)
def polys(path,flt=lambda p:True):
    for f in json.load(open(path))['features']:
        gg=f['geometry']
        if not gg or not flt(f['properties']): continue
        for p in ([gg['coordinates']] if gg['type']=='Polygon' else gg['coordinates']):
            a=np.asarray(p[0])[:,:2]
            if a[:,0].max()<LON0-2 or a[:,0].min()>LON1+2 or a[:,1].max()<LAT0-2 or a[:,1].min()>LAT1+2: continue
            yield a,[np.asarray(h)[:,:2] for h in p[1:]]
for a,hs_ in polys(D+'/ne_10m_land.geojson'):
    d.polygon(list(map(tuple,proj(a,SS))),fill=255)
    for h in hs_: d.polygon(list(map(tuple,proj(h,SS))),fill=0)
for a,_ in polys(D+'/ne_10m_lakes.geojson',lambda p:any(k in (p.get('name') or '') for k in ('Caspian','Ladoga','Onega','Peipus','Balaton'))):
    d.polygon(list(map(tuple,proj(a,SS))),fill=0)
land=np.asarray(m.resize((W,H),Image.LANCZOS)).astype('f4')/255
# ---- Natural Earth II colours
with rasterio.open('/tmp/relief/NE2_HR_LC.tif') as ne:
    win=from_bounds(LON0-1,LAT0-1,LON1+1,LAT1+1,ne.transform); rgb=ne.read(window=win).astype('f4')/255; t=ne.window_transform(win)
nr=(lat-t.f)/t.e-.5; nc=(lon-t.c)/t.a-.5
col=np.stack([nd.map_coordinates(nd.gaussian_filter(c,1.0),[nr,nc],order=1) for c in rgb],-1)
# a little more life in the colour, keep it natural
gr=col.mean(-1,keepdims=True); m0=col.mean((0,1),keepdims=True); col=np.clip(m0+(col-m0)*1.45,0,1)**1.15; gr=col.mean(-1,keepdims=True); col=np.clip(gr+(col-gr)*1.35,0,1)
hi=np.clip((el-700)/1800,0,1)[...,None]; col=col*(1-.45*hi)+np.array([.52,.49,.45])*.45*hi
gr=col.mean(-1,keepdims=True); col=np.clip(gr+(col-gr)*0.85,0,1)**1.45*.84
shade=np.clip(.70+1.05*(hs-np.median(hs[land>.5])),.30,1.32)[...,None]
landc=np.clip(col*shade,0,1)
# ---- sea: deep dark, lighter shallows by distance to shore
dist=nd.distance_transform_edt(land<.5)*(LON1-LON0)*111*KL/W
tt=np.clip(dist/45,0,1)[...,None]**.7
sea=np.array([.21,.36,.40])*(1-tt)+np.array([.065,.12,.165])*tt
img=sea*(1-land[...,None])+landc*land[...,None]
# ---- rivers (only the main ones), coast line
RN={'Danube','Donau','Volga','Dnipro','Dnepre','Don','Dniester','Vistula','Oka','Prut','Southern Bug','Kuban','Kama','Donets','Desna','Bratul Chillia','Bratul Sulina','Bratul Sfintu Gheorghe'}
rm=Image.new('L',(W*SS,H*SS),0); rd=ImageDraw.Draw(rm)
for f in json.load(open(D+'/ne_10m_rivers_lake_centerlines.geojson'))['features']:
    gg=f['geometry']
    if not gg or f['properties'].get('name') not in RN: continue
    for l in ([gg['coordinates']] if gg['type']=='LineString' else gg['coordinates']):
        if len(l)>1: rd.line(list(map(tuple,proj(np.asarray(l)[:,:2],SS))),fill=255,width=int(2.2*SS),joint='curve')
rv=np.asarray(rm.resize((W,H),Image.LANCZOS)).astype('f4')[...,None]/255*land[...,None]
img=img*(1-rv*.85)+np.array([.36,.56,.62])*rv*.85
# ---- grain + vignette
rng=np.random.default_rng(1); img=img+rng.normal(0,.011,img.shape)
v=1-.32*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)**1.5
img=np.clip(img*v[...,None],0,1)
im=Image.fromarray((img*255).astype('u1'))
# ---- a few test labels (city icons in the real engine)
dr=ImageDraw.Draw(im); F=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',30)
for n,lo,la in [('МОСКВА',37.62,55.75),('КРАКОВ',19.94,50.06),('ВИЛЬНО',25.28,54.69),('КИЕВ',30.52,50.45),('БАХЧИСАРАЙ',33.86,44.75),('СТАМБУЛ',28.98,41.01),('КАЗАНЬ',49.12,55.79),('АСТРАХАНЬ',48.04,46.35)]:
    x,y=proj([[lo,la]])[0]; dr.ellipse((x-6,y-6,x+6,y+6),fill=(245,240,228),outline=(20,20,20),width=2)
    tx=x+12 if x<W-260 else x-12-dr.textlength(n,font=F)
    dr.text((tx+2,y-18+2),n,font=F,fill=(0,0,0)); dr.text((tx,y-18),n,font=F,fill=(245,240,228))
im.save('/tmp/relief/vostok_test.png'); print(LON0,LON1)
