import json, openpyxl
P='/private/tmp/claude-501/s/973902124357/scratchpad/'
OUT='/Users/marcspaeth/Claude/20261127 HelloFresh_HarryPotter/ImmoAtlas/data/'
def rings(ways):
    segs=[[tuple(p) for p in w] for w in ways]; out=[]
    while segs:
        r=segs.pop(0)
        while r[0]!=r[-1]:
            for i,s in enumerate(segs):
                if s[0]==r[-1]: r+=s[1:]
                elif s[-1]==r[-1]: r+=s[::-1][1:]
                elif s[-1]==r[0]: r=s[:-1]+r
                elif s[0]==r[0]: r=s[::-1][:-1]+r
                else: continue
                segs.pop(i); break
            else: break
        if len(r)>3 and r[0]==r[-1]: out.append(r)
    return out
def inring(pt,ring):
    c=False; j=len(ring)-1
    for i in range(len(ring)):
        xi,yi=ring[i]; xj,yj=ring[j]
        if (yi>pt[1])!=(yj>pt[1]) and pt[0]<(xj-xi)*(pt[1]-yi)/(yj-yi)+xi: c=not c
        j=i
    return c
def simp(r,tol=0.00025):
    o=[r[0]]
    for p in r[1:-1]:
        if abs(p[0]-o[-1][0])>tol or abs(p[1]-o[-1][1])>tol: o.append(p)
    o.append(r[-1]); return [[round(x,5),round(y,5)] for x,y in o]
# rents
rent={}
wb=openpyxl.load_workbook(P+'xl/am.xlsx',read_only=True,data_only=True); ws=wb['Angebotsmieten 2020']
rows=list(ws.iter_rows(values_only=True)); h=rows[1]
for r in rows[2:]:
    if not r[0]: continue
    d=rent.setdefault(str(r[0]).zfill(8),{'name':r[1],'v':{},'n':{},'ebene_alt':r[h.index('Auswertungsebene')]})
    for y in range(2014,2020):
        v=r[h.index(f'Mittelwert {y}')]; 
        if v: d['v'][str(y)]=round(v,2)
    for y,k in zip(range(2014,2020),['N 2014','N2015','N 2016','N 2017','N 2018','N 2019']): d['n'][str(y)]=r[h.index(k)]
wb=openpyxl.load_workbook(P+'xl/am2025.xlsx',read_only=True,data_only=True); ws=wb.worksheets[0]
rows=list(ws.iter_rows(values_only=True)); h=rows[0]
for r in rows[1:]:
    if not r[0]: continue
    d=rent.setdefault(str(r[0]).zfill(8),{'name':r[1],'v':{},'n':{}})
    d['ok_neu']=r[h.index('Anforderung erfÃ¼llt')]
    for y in range(2020,2025):
        v=r[h.index(f'Preis aus Mittelwert {y}')]
        if v: d['v'][str(y)]=round(v,2)
        d['n'][str(y)]=r[h.index(f'Fallzahl {y}')]
g=json.load(open(P+'osm/gem.json')); feats=[]
for e in g['elements']:
    t=e['tags']; ags=t.get('de:amtlicher_gemeindeschluessel','')
    outer=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e['members'] if m['type']=='way' and m.get('role')=='outer' and 'geometry' in m]
    inner=[[(p['lon'],p['lat']) for p in m['geometry']] for m in e['members'] if m['type']=='way' and m.get('role')=='inner' and 'geometry' in m]
    O=rings(outer); I=rings(inner)
    polys=[[simp(o)]+[simp(i) for i in I if inring(i[0],o)] for o in O]
    R=rent.get(ags)
    feats.append({'type':'Feature','properties':{'name':t.get('name'),'ags':ags,'miete':R['v'] if R else {},'n':R['n'] if R else {},'gemeindefrei':ags not in rent},'geometry':{'type':'MultiPolygon','coordinates':polys}})
json.dump({'type':'FeatureCollection','features':feats},open(OUT+'gemeinden.geojson','w'),separators=(',',':'),ensure_ascii=False)
mu=rent['09162000']; print('München',mu['v'])
print('ohne Daten:',[f['properties']['name'] for f in feats if not f['properties']['miete']])
print('Beispiel',[(f['properties']['name'],f['properties']['miete'].get('2024')) for f in feats][:12])
json.dump(mu['v'],open(P+'muc_rent.json','w'))
