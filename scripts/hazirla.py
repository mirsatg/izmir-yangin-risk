import sys, json, base64, io, numpy as np, rasterio, shapefile
from rasterio.warp import calculate_default_transform, reproject, Resampling
from shapely.geometry import shape
from PIL import Image
src=sys.argv[1]  # girdi: <ad>.tif, <ad>.shp/.dbf/.shx (risk sınıfı); out=sys.argv[2]
with rasterio.open(src+'.tif') as d:
    a=d.read(1).astype('float32'); a[(a<0)]=np.nan
    T,W,H=calculate_default_transform(d.crs,'EPSG:3857',d.width,d.height,*d.bounds)
    dst=np.full((H,W),np.nan,'float32')
    reproject(a,dst,src_transform=d.transform,src_crs=d.crs,dst_transform=T,dst_crs='EPSG:3857',resampling=Resampling.nearest,src_nodata=np.nan,dst_nodata=np.nan)
print('nan frac', np.isnan(a).mean(), W,H)
# class thresholds from polygon centroids
r=shapefile.Reader(src.replace('r','r'))
from rasterio.transform import rowcol
vals={k:[] for k in range(1,6)}
with rasterio.open(src+'.tif') as d:
    from pyproj import Transformer
    tr=Transformer.from_crs(4326,d.crs,always_xy=True)
    for s,rec in zip(r.shapes(),r.records()):
        c=shape(s.__geo_interface__).representative_point()
        x,y=tr.transform(c.x,c.y); rr,cc=rowcol(d.transform,x,y)
        if 0<=rr<d.height and 0<=cc<d.width and np.isfinite(a[rr,cc]): vals[rec[0]].append(a[rr,cc])
for k,v in vals.items(): print(k,len(v),np.percentile(v,[1,50,99]).round(3))
th=[float(np.percentile(vals[k],50)+np.percentile(vals[k+1],50))/2 for k in range(1,5)]
# use boundaries: max of class k vs min of k+1
th=[float((np.percentile(vals[k],99.5)+np.percentile(vals[k+1],0.5))/2) for k in range(1,5)]
print('th',th)
cls=np.digitize(dst,th)+1; cls=np.where(np.isnan(dst),0,cls).astype('uint8')
# geo bounds
from pyproj import Transformer
t2=Transformer.from_crs(3857,4326,always_xy=True)
x0,y1=T*(0,0); x1,y0=T*(W,H)
lo0,la0=t2.transform(x0,y0); lo1,la1=t2.transform(x1,y1)
# pixel area km2 in 3857 scaled
pal=[(0,0,0,0),(255,241,196,235),(254,205,120,235),(250,146,66,235),(222,74,44,240),(140,20,30,245)]
img=np.array(pal,'uint8')[cls]
buf=io.BytesIO(); Image.fromarray(img,'RGBA').save(buf,'PNG')
# continuous
q=np.where(np.isnan(dst),0,np.clip(np.round(dst*250),1,250)).astype('uint8')
stops=[(0.40,(255,247,214)),(0.55,(254,205,120)),(0.68,(250,146,66)),(0.80,(222,74,44)),(0.90,(120,15,28))]
lut=np.zeros((256,4),'uint8')
for i in range(1,251):
    v=i/250; 
    for j in range(len(stops)-1):
        if v<=stops[j+1][0] or j==len(stops)-2:
            f=np.clip((v-stops[j][0])/(stops[j+1][0]-stops[j][0]),0,1)
            c=np.array(stops[j][1])*(1-f)+np.array(stops[j+1][1])*f; break
    lut[i]=[*c.astype(int),240]
buf2=io.BytesIO(); Image.fromarray(lut[q],'RGBA').resize((W*3,H*3),Image.BILINEAR).save(buf2,'PNG')
km2=(abs(T.a)*abs(T.e))*np.cos(np.radians((la0+la1)/2))**2/1e6
area={int(k):round(float((cls==k).sum()*km2),1) for k in range(1,6)}
print(area, sum(area.values()), np.nanmean(dst))
json.dump({'b':[[la0,lo0],[la1,lo1]],'W':W,'H':H,'th':th,'area':area,'mean':float(np.nanmean(dst)),
 'cls':'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),
 'cont':'data:image/png;base64,'+base64.b64encode(buf2.getvalue()).decode(),
 'q':base64.b64encode(q.tobytes()).decode()},open(out,'w'))
