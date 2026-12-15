#!/usr/bin/env python3
"""Global Shoreprint via Planetary Computer titiler (free, no key):
Sentinel-2 L2A visual preview crops + MNDWI expression preview pixel count,
Open-Meteo marine model sea level at overpass hour. Scenes picked by tide extremes."""
import json, os, io, requests, numpy as np
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
ROOT="/home/hatch/workspace/goals/shoreprint/app"
PC="https://planetarycomputer.microsoft.com/api"
SITES={
 "wadden":{"name":"Wadden Sea, Netherlands","continent":"Europe",
   "bbox":[5.90,53.38,6.12,53.52],"aoi":[6.00,53.42,6.15,53.50],
   "lat":53.46,"lon":6.07,"note":"Tidal flats and channels south of Schiermonnikoog"},
 "ariake":{"name":"Ariake Sea, Japan","continent":"Asia",
   "bbox":[130.20,33.05,130.45,33.20],"aoi":[130.24,33.12,130.38,33.19],
   "lat":33.12,"lon":130.32,"note":"Japan's largest tidal flats, Saga coast"},
 "roebuck":{"name":"Roebuck Bay, Australia","continent":"Oceania",
   "bbox":[122.15,-18.05,122.40,-17.90],"aoi":[122.28,-18.04,122.39,-17.96],
   "lat":-18.0,"lon":122.33,"note":"Broome's 9-metre tides over red mudflats"},
}
def stac(bbox):
    r=requests.post(f"{PC}/stac/v1/search",json={
      "collections":["sentinel-2-l2a"],"bbox":bbox,
      "datetime":"2023-06-01T00:00:00Z/2025-06-01T00:00:00Z",
      "query":{"eo:cloud_cover":{"lt":15}},"limit":100,
      "sortby":[{"field":"properties.datetime","direction":"asc"}]},timeout=60)
    r.raise_for_status(); return r.json()["features"]
def tide(lat,lon,dt):
    r=requests.get("https://marine-api.open-meteo.com/v1/marine",params={
      "latitude":lat,"longitude":lon,"hourly":"sea_level_height_msl",
      "start_date":dt[:10],"end_date":dt[:10],"timezone":"UTC"},timeout=30)
    j=r.json(); hour=int(dt[11:13])
    for t,v in zip(j["hourly"]["time"],j["hourly"]["sea_level_height_msl"]):
        if int(t[11:13])==hour: return v
def preview(item,bbox_str,w,h,params):
    r=requests.get(f"{PC}/data/v1/item/bbox/{bbox_str}/{w}x{h}.png",params={
      "collection":"sentinel-2-l2a","item":item,**params},timeout=90)
    r.raise_for_status(); return Image.open(io.BytesIO(r.content))
def one(args):
    key,site,f=args; dt=f["properties"]["datetime"]; date=dt[:10]
    try:
        aoi=",".join(map(str,site["aoi"])); bbox=",".join(map(str,site["bbox"]))
        m=preview(f["id"],aoi,512,512,{"expression":"(B03-B11)/(B03+B11)","asset_as_band":"true","rescale":"-1,1"})
        a=np.array(m); g=a[:,:,0]; valid=a[:,:,1]>0 if a.ndim==3 and a.shape[2]>1 else np.ones_like(g,bool)
        if valid.mean()<0.7: raise ValueError(f"valid {valid.mean():.2f}")
        water=round(float((g[valid]>127).mean()),4)
        img=f"assets/{key}/{date}.jpg"
        vis=preview(f["id"],bbox,900,640,{"assets":"visual"}).convert("RGB")
        vis.save(f"{ROOT}/{img}",quality=82)
    except Exception as e:
        print("skip",key,date,e,flush=True); return None
    row={"id":f["id"],"date":date,"datetime":dt,
         "cloud":round(f["properties"]["eo:cloud_cover"],2),
         "tide_model_m":f["_tide"],"water":water,"image":img}
    print(key,row,flush=True); return row
result={}
import sys
ONLY=sys.argv[1:] or list(SITES)
for key,site in SITES.items():
    if key not in ONLY: continue
    cand=stac(site["bbox"])
    # dedupe by date keep lowest cloud
    by={}
    for f in cand:
        d=f["properties"]["datetime"][:10]
        if d not in by or f["properties"]["eo:cloud_cover"]<by[d]["properties"]["eo:cloud_cover"]: by[d]=f
    cand=list(by.values())
    with ThreadPoolExecutor(max_workers=8) as ex:
        tides=list(ex.map(lambda f:tide(site["lat"],site["lon"],f["properties"]["datetime"]),cand))
    for f,t in zip(cand,tides): f["_tide"]=t
    cand=[f for f in cand if f["_tide"] is not None]
    cand.sort(key=lambda f:f["_tide"])
    feats=cand[:5]+cand[-5:]
    print(key,"picked tides",[f["_tide"] for f in feats],flush=True)
    os.makedirs(f"{ROOT}/assets/{key}",exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as ex:
        scenes=[r for r in ex.map(one,[(key,site,f) for f in feats]) if r]
    scenes.sort(key=lambda r:r["date"])
    result[key]={**{k:site[k] for k in ("name","continent","bbox","aoi","note")},"scenes":scenes}
try: prev=json.load(open(f"{ROOT}/global-data.json"))
except Exception: prev={}
prev.update(result); result=prev
json.dump(result,open(f"{ROOT}/global-data.json","w"),indent=1)
for k,v in result.items():
    s=v["scenes"]
    if len(s)>2:
        t=np.array([x["tide_model_m"] for x in s]); w=np.array([x["water"] for x in s])
        print(k,len(s),"tide",t.min(),t.max(),"water",w.min(),w.max(),"r",round(float(np.corrcoef(t,w)[0,1]),3))
print("DONE")
