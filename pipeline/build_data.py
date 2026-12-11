#!/usr/bin/env python3
"""Shoreprint data generator (the script that produced the shipped metrics).

Inputs: data/stac_scenes.json (Earth Search STAC search result, sentinel-2-l2a,
bbox Ravenswood, cloud<25%) and data/tides.json (NOAA CO-OPS 9414523 hourly
water_level at 19:00 UTC per scene date, metres MLLW; overpass ~19:04 UTC).
Method: windowed COG reads of green (10 m) and SWIR1 (20 m, nearest-upsampled
to the 10 m grid); MNDWI>0 share of valid pixels inside fixed AOI rectangles.
Imagery crops come from the visual COG, bbox [-122.188,37.476,-122.122,37.514],
JPEG quality 82. Requires rasterio/numpy/pillow/requests.
"""
import json, os, rasterio, numpy as np
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds
from concurrent.futures import ThreadPoolExecutor
os.environ["GDAL_HTTP_UNSAFESSL"]="YES"
os.environ["GDAL_DISABLE_READDIR_ON_OPEN"]="EMPTY_DIR"
os.environ["CPL_VSIL_CURL_ALLOWED_EXTENSIONS"]=".tif"
feats=json.load(open("/home/hatch/workspace/goals/shoreprint/data/stac_scenes.json"))
tides=json.load(open("/home/hatch/workspace/goals/shoreprint/data/tides.json"))
BIG=(-122.20,37.478,-122.124,37.512)
AOIS={"r4":(-122.170,37.4845,-122.143,37.4925),
      "control_marsh":(-122.152,37.496,-122.128,37.510),
      "control_pond_west":(-122.196,37.488,-122.178,37.500)}
def read_big(href):
    with rasterio.open(href) as ds:
        b=transform_bounds("EPSG:4326",ds.crs,*BIG)
        win=from_bounds(*b,transform=ds.transform)
        arr=ds.read(1,window=win).astype('float32')
        # pixel bounds of BIG in ds coords for slicing: return arr + win offsets + transform
        return arr, win, ds.transform, ds.crs
def slice_aoi(arr,win,transform,crs,bbox,scale=1):
    b=transform_bounds("EPSG:4326",crs,*bbox)
    w=from_bounds(*b,transform=transform)
    r0=int((w.row_off-win.row_off)); c0=int((w.col_off-win.col_off))
    r1=r0+int(w.height); c1=c0+int(w.width)
    return arr[max(r0,0):r1, max(c0,0):c1]
def process(f):
    sid=f["id"]; row={"id":sid,"date":f["properties"]["datetime"][:10],
      "cloud":f["properties"]["eo:cloud_cover"],"tide":tides[sid]["tide_m_mllw"]}
    g,gw,gt,gc=read_big(f["assets"]["green"]["href"])
    s,sw,st,sc=read_big(f["assets"]["swir16"]["href"])
    s_up=np.repeat(np.repeat(s,2,0),2,1)
    # align swir upsampled to green grid by cropping/padding to g shape (same BIG bounds, 20m vs 10m)
    s_up=s_up[:g.shape[0],:g.shape[1]]
    if s_up.shape!=g.shape:
        tmp=np.zeros_like(g); tmp[:s_up.shape[0],:s_up.shape[1]]=s_up; s_up=tmp
    for name,bbox in AOIS.items():
        ga=slice_aoi(g,gw,gt,gc,bbox); sa=slice_aoi(s_up,gw,gt,gc,bbox)
        m=(ga-sa)/(ga+sa+1e-6); valid=(ga>0)&(sa>0)
        row[name]=round(float((m[valid]>0).mean()),4)
    print(row,flush=True)
    return row
want={"2023-09-21","2023-10-06","2023-10-26","2023-11-20","2023-11-25","2024-01-04","2024-02-28","2024-03-14","2024-05-03","2024-06-27","2024-07-02","2024-09-30","2024-12-09","2025-01-13"}
sel=[f for f in feats if f["properties"]["datetime"][:10] in want]
print("scenes",len(sel),flush=True)
with ThreadPoolExecutor(max_workers=8) as ex:
    rows=list(ex.map(process,sel))
rows.sort(key=lambda r:r["date"])
json.dump(rows,open("/home/hatch/workspace/goals/shoreprint/data/validation_tight.json","w"),indent=1)
print("DONE",len(rows))
