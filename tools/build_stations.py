"""U- und S-Bahn-Haltestellen aus OpenStreetMap holen und als data/stations.geojson ablegen.

Holt die Linienrelationen (U1–U8, S1–S8, S20) über Overpass, nimmt deren Halte
(stop-Mitglieder) und fasst gleichnamige Halte in der Nähe zu einem Punkt zusammen.
Aufruf aus dem Repo-Wurzelverzeichnis:  python3 tools/build_stations.py
overpass-api.de sperrt den ursprünglichen Rechner, daher der Spiegel maps.mail.ru
(antwortet gelegentlich mit 504 → später erneut versuchen).
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request

URL = 'https://maps.mail.ru/osm/tools/overpass/api/interpreter'
BBOX = '47.80,11.00,48.45,12.15'
Q = f'''[out:json][timeout:180];
relation[type=route][route~"^(subway|train|light_rail)$"]({BBOX})->.r;
.r out body;
node(r.r)->.n;
.n out;'''
LINES = {'U': {f'U{i}' for i in range(1, 9)}, 'S': {f'S{i}' for i in range(1, 9)} | {'S20'}}
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'data', 'stations.geojson')


def fetch():
    data = urllib.parse.urlencode({'data': Q}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request(URL, data=data, headers={'User-Agent': 'ImmoAtlas-build/1.0'})
            with urllib.request.urlopen(req, timeout=240) as r:
                return json.load(r)
        except Exception as e:  # 504 usw.
            print('Versuch', attempt + 1, 'fehlgeschlagen:', e, file=sys.stderr)
            time.sleep(20)
    sys.exit('Overpass nicht erreichbar, später erneut versuchen.')


def clean(name):
    # „München Hbf (S-Bahn)“ / „Marienplatz (U)“ / Gleisangaben entfernen
    name = re.sub(r'\s*\((U|S|S-Bahn|U-Bahn|tief|Gleis[^)]*)\)\s*$', '', name or '').strip()
    name = re.sub(r',?\s*Gleis\s*\S+$', '', name).strip()
    # „München Hbf“, „München-Pasing“ → „Hauptbahnhof“, „Pasing“ (Flughafen bleibt)
    name = re.sub(r'\bHbf\b', 'Hauptbahnhof', name)
    if not name.startswith('München Flughafen'):
        name = re.sub(r'^München[- ]', '', name)
    return name


def main():
    d = fetch()
    nodes = {e['id']: e for e in d['elements'] if e['type'] == 'node'}
    rels = [e for e in d['elements'] if e['type'] == 'relation']
    stops = {}  # (kind, name) -> list of (lat, lon, ref)
    for r in rels:
        ref = (r.get('tags', {}).get('ref') or '').replace(' ', '')
        kind = next((k for k, s in LINES.items() if ref in s), None)
        if not kind:
            continue
        for m in r.get('members', []):
            if m['type'] != 'node' or not m.get('role', '').startswith('stop'):
                continue
            n = nodes.get(m['ref'])
            if not n:
                continue
            name = clean(n.get('tags', {}).get('name'))
            if not name:
                continue
            stops.setdefault((kind, name), []).append((n['lat'], n['lon'], ref))

    feats = []
    for (kind, name), pts in sorted(stops.items()):
        # Halte gleichen Namens können weit auseinander liegen (selten); in Gruppen < 1,5 km teilen
        groups = []
        for p in pts:
            for g in groups:
                if math.hypot((p[0] - g[0][0]) * 111, (p[1] - g[0][1]) * 74) < 1.5:
                    g.append(p); break
            else:
                groups.append([p])
        for g in groups:
            lat = sum(p[0] for p in g) / len(g); lon = sum(p[1] for p in g) / len(g)
            lines = sorted({p[2] for p in g}, key=lambda s: (len(s), s))
            feats.append({'type': 'Feature',
                          'properties': {'name': name, 'kind': kind, 'lines': lines},
                          'geometry': {'type': 'Point', 'coordinates': [round(lon, 5), round(lat, 5)]}})
    json.dump({'type': 'FeatureCollection', 'features': feats}, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(feats), 'Haltestellen →', os.path.normpath(OUT),
          {k: sum(f['properties']['kind'] == k for f in feats) for k in LINES})


if __name__ == '__main__':
    main()
