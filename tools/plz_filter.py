import json,sys
src,out=sys.argv[1],sys.argv[2]
LAT=(48.00,48.30); LON=(11.30,11.90)
def simp(ring,tol=0.0002):
    # radial distance simplification + rounding
    o=[ring[0]]
    for p in ring[1:-1]:
        if abs(p[0]-o[-1][0])>tol or abs(p[1]-o[-1][1])>tol: o.append(p)
    o.append(ring[-1])
    return [[round(x,5),round(y,5)] for x,y in o] if len(o)>=4 else None
feats=[]
d=json.load(open(src))
for f in d['features']:
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
    pts=[p for poly in polys for p in poly[0]]
    cx=sum(p[0] for p in pts)/len(pts); cy=sum(p[1] for p in pts)/len(pts)
    if not(LON[0]<cx<LON[1] and LAT[0]<cy<LAT[1]): continue
    np=[]
    for poly in polys:
        rings=[r for r in (simp(r) for r in poly) if r]
        if rings: np.append(rings)
    feats.append({'type':'Feature','properties':{'plz':f['properties']['postcode']},'geometry':{'type':'MultiPolygon','coordinates':np}})
json.dump({'type':'FeatureCollection','features':feats},open(out,'w'),separators=(',',':'))
print(len(feats), sorted(f['properties']['plz'] for f in feats))
