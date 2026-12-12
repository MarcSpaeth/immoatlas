import json,re
P='/private/tmp/claude-501/s/973902124357/scratchpad/'
OUT='/Users/marcspaeth/Claude/20261127 HelloFresh_HarryPotter/ImmoAtlas/data/'
num=lambda s: float(s.replace('.','').replace(',','.'))
# category -> table numbers (same in 2024 + 2025 editions)
CAT={'miete_erstbezug':(1,2),'miete_wieder':(3,4),'miete_moebliert':(6,7),'kauf_neubau':(9,10),'kauf_bestand':(11,12)}
AREAS=["Altstadt-Lehel","Ludwigsvorstadt-Isarvorstadt","Maxvorstadt","Schwabing, Schwabing-West","Au-Haidhausen","Sendling, Sendling-Westpark","Schwanthalerhöhe","Neuhausen","Nymphenburg","Moosach","Milbertshofen-Am Hart","Bogenhausen","Berg am Laim","Trudering, Riem","Ramersdorf-Perlach","Giesing","Harlaching","Thalkirchen, Obersendling","Forstenried, Fürstenried","Solln","Hadern","Pasing","Obermenzing","Aubing-Lochhausen-Langwied","Allach-Untermenzing","Feldmoching-Hasenbergl","Laim","Freimann"]
def blocks(txt):
    L=txt.split('\n'); idx={}
    for i,l in enumerate(L):
        m=re.match(r'Tabelle (\d+):',l)
        if m and i>200: idx.setdefault(int(m.group(1)),i)
    return L,idx
areas={a:{c:{} for c in CAT} for a in AREAS}; city={c:{} for c in CAT}
for yr in (2025,2024):
    L,idx=blocks(open(P+f'pdf/wmb{yr}.txt').read())
    for c,(ts,ta) in CAT.items():
        # area table
        for l in L[idx[ta]:idx[ta]+60]:
            for a in AREAS:
                m=re.match(re.escape(a)+r' ([\d.,]+) ([\d.]+)\s*$',l.strip())
                if m: areas[a][c][str(yr)]={'v':num(m.group(1)),'n':int(m.group(2).replace('.',''))}
        for l in L[idx[ts]:idx[ts]+40]:
            m=re.match(r'^(20[12]\d)\*? (.+)$',l.strip())
            if m:
                toks=m.group(2).split()
                if len(toks)>=4 and ',' in ''.join(toks) or '.' in toks[0]:
                    try: city[c].setdefault(m.group(1),num(toks[-2]))
                    except: pass
city['kauf_neubau'].setdefault('2021',10689.0); city['kauf_bestand'].setdefault('2021',9338.0); city['miete_moebliert'].setdefault('2025',28.85)
for c in city: city[c]=dict(sorted(city[c].items()))
# H1 2026 citywide (Wohnungsmarktbarometer 1. Halbjahr 2026)
for c,v in {'miete_erstbezug':26.20,'miete_wieder':22.93,'miete_moebliert':29.80,'kauf_neubau':12400,'kauf_bestand':8800}.items(): city[c]['2026 H1']=v
miss=[(a,c,y) for a in AREAS for c in CAT for y in ('2024','2025') if y not in areas[a][c]]
print('missing',miss); print(json.dumps(city,indent=0))
# Bezirksteil -> Wohnungsmarktgebiet
SB={'01':"Altstadt-Lehel",'02':"Ludwigsvorstadt-Isarvorstadt",'03':"Maxvorstadt",'04':"Schwabing, Schwabing-West",'05':"Au-Haidhausen",'06':"Sendling, Sendling-Westpark",'07':"Sendling, Sendling-Westpark",'08':"Schwanthalerhöhe",'09':"Neuhausen",'10':"Moosach",'11':"Milbertshofen-Am Hart",'12':"Schwabing, Schwabing-West",'13':"Bogenhausen",'14':"Berg am Laim",'15':"Trudering, Riem",'16':"Ramersdorf-Perlach",'17':"Giesing",'18':"Harlaching",'19':"Thalkirchen, Obersendling",'20':"Hadern",'21':"Pasing",'22':"Aubing-Lochhausen-Langwied",'23':"Allach-Untermenzing",'24':"Feldmoching-Hasenbergl",'25':"Laim"}
BT={'09.1':"Nymphenburg",'09.2':"Nymphenburg",'12.1':"Freimann",'12.2':"Freimann",'18.1':"Giesing",'19.3':"Forstenried, Fürstenried",'19.4':"Forstenried, Fürstenried",'19.5':"Solln",'21.1':"Obermenzing",'21.4':"Obermenzing"}
bt=json.load(open(P+'osm/bt.json'))
def r(c): return [[round(x,5),round(y,5)] for x,y in c]
feats=[]
for f in bt['features']:
    n=f['properties']['bt_nummer']; a=BT.get(n,SB[n[:2]]); g=f['geometry']
    polys=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
    feats.append({'type':'Feature','properties':{'bt':n,'gebiet':a},'geometry':{'type':'MultiPolygon','coordinates':[[r(ring) for ring in p] for p in polys]}})
json.dump({'type':'FeatureCollection','features':feats},open(OUT+'gebiete.geojson','w'),separators=(',',':'))
json.dump({'quelle':'Landeshauptstadt München, Referat für Stadtplanung und Bauordnung: Wohnungsmarktbarometer 2024 und 2025 sowie 1. Halbjahr 2026; Datenbasis: Inserate ImmoScout24 (Immobilien Scout GmbH). Angebotspreise, nettokalt bzw. Kaufpreis je m².',
  'kategorien':{'miete_wieder':'Miete Bestand (Wiedervermietung)','miete_erstbezug':'Miete Neubau (Erstbezug)','miete_moebliert':'Miete möbliert (Bestand)','kauf_bestand':'Kauf Bestandswohnung','kauf_neubau':'Kauf Neubauwohnung'},
  'gebiete':areas,'stadt':city},open(OUT+'preise.json','w'),ensure_ascii=False,indent=1)
