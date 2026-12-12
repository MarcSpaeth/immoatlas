"""Ältere Jahre je Wohnungsmarktgebiet aus den Wohnungsmarktbarometern der LHM.

Liest die Textfassung (pypdf) der Barometer 2021–2023 (und zur Kontrolle 2024),
sucht die Tabellen „… nach Teilgebieten“ und ergänzt data/preise.json um
gebiete.<Gebiet>.<kennzahl>.<Jahr> = {v, n}. Vorhandene Werte werden nicht
überschrieben, fehlende („–“) weggelassen.

Aufruf:
  python3 tools/build_historie.py <ordner-mit-wmbJJJJ.pdf> [--write]

Ohne --write nur Prüfung und Ausgabe. Das Barometer 2020 (und älter) wertet nur das
1. Halbjahr aus und wird deshalb nicht übernommen (nicht mit den Jahreswerten vergleichbar). PDFs (Internet Archive, siehe README):
  wmb2021.pdf  LHM_Wohnungsmarktbarometer2021.pdf
  wmb2022.pdf  LHM_Wohnungsmarktbarometer2022_web.pdf
  wmb2023.pdf  LHM_Wohnungsmarktbarometer2023_web.pdf
  wmb2024.pdf  LHM_Wohnungsmarktbarometer2024.pdf (nur Abgleich mit Bestand)
"""
import json, os, re, sys

import pypdf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREISE = os.path.join(ROOT, 'data', 'preise.json')

AREAS = ["Altstadt-Lehel", "Ludwigsvorstadt-Isarvorstadt", "Maxvorstadt", "Schwabing, Schwabing-West",
         "Au-Haidhausen", "Sendling, Sendling-Westpark", "Schwanthalerhöhe", "Neuhausen", "Nymphenburg",
         "Moosach", "Milbertshofen-Am Hart", "Bogenhausen", "Berg am Laim", "Trudering, Riem",
         "Ramersdorf-Perlach", "Giesing", "Harlaching", "Thalkirchen, Obersendling", "Forstenried, Fürstenried",
         "Solln", "Hadern", "Pasing", "Obermenzing", "Aubing-Lochhausen-Langwied", "Allach-Untermenzing",
         "Feldmoching-Hasenbergl", "Laim", "Freimann"]
KEY = {re.sub(r'\W', '', a): a for a in AREAS}
KEY['LHMünchen'] = 'LH München'

# Reihenfolge der Gebietstabellen mit genau einer Wert-/Fallzahl-Spalte je Ausgabe.
# 2021 hat die Wiedervermietung nur eine Tabelle nach Größenklassen;
# deren Spalte „Gesamt“ (letzte beiden Zahlen) wird separat gelesen.
# 2021 gibt es zusätzlich eine Tabelle „Möblierte Wohnungen Erstbezug“ (ungenutzt).
ORDER = {
    2021: ['miete_erstbezug', None, 'miete_moebliert', 'kauf_neubau', 'kauf_bestand'],
    2022: ['miete_erstbezug', 'miete_wieder', 'miete_moebliert', 'kauf_neubau', 'kauf_bestand'],
    2023: ['miete_erstbezug', 'miete_wieder', 'miete_moebliert', 'kauf_neubau', 'kauf_bestand'],
    2024: ['miete_erstbezug', 'miete_wieder', 'miete_moebliert', 'kauf_neubau', 'kauf_bestand'],
}
SIZECLASS = {2021}

ROW = re.compile(r'^([A-ZÄÖÜ][^\d–]+?)\*?\s+([\d.,]+|–)\s+([\d.]+|–)\s*$')
ROW12 = re.compile(r'^([A-ZÄÖÜ][^\d–]+?)\*?((?:\s+(?:[\d.,]+|–)){12})\s*$')


def num(s):
    return float(s.replace('.', '').replace(',', '.'))


def key(name):
    return KEY.get(re.sub(r'\W', '', name))


def text(pdf):
    return '\n'.join(p.extract_text() or '' for p in pypdf.PdfReader(pdf).pages).split('\n')


def runs(lines, pat, pick):
    """Blöcke aufeinanderfolgender Gebietszeilen; nur vollständige (28 Gebiete + Stadt)."""
    out, cur = [], {}
    for l in lines:
        m = pat.match(l.strip())
        k = key(m.group(1)) if m else None
        if not k:
            continue
        if k in cur:  # neues Gebiet doppelt -> neue Tabelle
            out.append(cur); cur = {}
        cur[k] = pick(m)
        if k == 'LH München':
            out.append(cur); cur = {}
    return [r for r in out if len(r) == 29]


def parse(pdf, yr):
    L = text(pdf)
    tabs = runs(L, ROW, lambda m: (m.group(2), m.group(3)))
    if yr in SIZECLASS:
        wieder = runs(L, ROW12, lambda m: tuple(m.group(2).split()[-2:]))
        assert len(wieder) == 1, (yr, len(wieder))
    assert len(tabs) == len(ORDER[yr]), (yr, len(tabs))
    res = {}
    for cat, t in zip(ORDER[yr], tabs):
        if cat: res[cat] = t
    if yr in SIZECLASS:
        res['miete_wieder'] = wieder[0]
    out = {}
    for cat, t in res.items():
        lo, hi = (8, 60) if cat.startswith('miete') else (3000, 40000)
        out[cat] = {}
        for a, (v, n) in t.items():
            if v == '–' or n == '–':
                continue
            val = num(v)
            assert lo <= val <= hi, (yr, cat, a, v)
            out[cat][a] = {'v': val, 'n': int(n.replace('.', ''))}
    return out


def main():
    src, write = sys.argv[1], '--write' in sys.argv
    d = json.load(open(PREISE))
    added, missing, problems = {}, [], []
    for yr in sorted(ORDER):
        pdf = os.path.join(src, f'wmb{yr}.pdf')
        if not os.path.exists(pdf):
            print('fehlt:', pdf); continue
        res = parse(pdf, yr)
        y = str(yr)
        for cat, t in res.items():
            # Plausibilität: Stadtzeile gegen stadtweite Reihe
            ref = d['stadt'].get(cat, {}).get(y)
            city = t.get('LH München', {}).get('v')
            if ref is not None and city is not None and abs(ref - city) > 0.005 * ref:
                problems.append(f'{y} {cat}: Stadtzeile {city} ≠ Reihe {ref}')
            for a in AREAS:
                if a not in t:
                    missing.append((y, cat, a)); continue
                cur = d['gebiete'][a][cat].get(y)
                if cur is not None:
                    if cur != t[a]:
                        problems.append(f'{y} {cat} {a}: Bestand {cur} ≠ PDF {t[a]}')
                    continue
                d['gebiete'][a][cat][y] = t[a]
                added[(y, cat)] = added.get((y, cat), 0) + 1
    for (y, cat), n in sorted(added.items()):
        print(f'neu {y} {cat}: {n} Gebiete')
    for y, cat, a in missing:
        print(f'kein Wert {y} {cat} {a}')
    for p in problems:
        print('PRÜFEN', p)
    if write:
        for a in AREAS:
            for cat in d['gebiete'][a]:
                d['gebiete'][a][cat] = dict(sorted(d['gebiete'][a][cat].items(), reverse=True))
        with open(PREISE, 'w') as f:
            json.dump(d, f, ensure_ascii=False, indent=1)
        print('geschrieben:', PREISE)


if __name__ == '__main__':
    main()
