# ImmoAtlas München

Interaktive Karte mit Miet- und Kaufpreisen (Angebotspreise je m²) für München und das Umland, mit Straßen, Postleitzahlen und U-/S-Bahn-Netz.

## Starten

Statische Seite ohne Build-Schritt. Wegen `fetch()` über einen lokalen Server öffnen, nicht per Doppelklick:

```bash
python3 -m http.server 8766
```

Dann http://localhost:8766 öffnen. Das Storyboard liegt unter `/storyboard/`.

**Online:** https://marcspaeth.github.io/immoatlas/ (Storyboard: https://marcspaeth.github.io/immoatlas/storyboard/). Jeder Push auf `main` veröffentlicht die Seite neu über den Workflow `.github/workflows/pages.yml`; in den Repo-Einstellungen muss unter *Pages* die Quelle „GitHub Actions“ gewählt sein. GitHub-Pages-Seiten sind immer öffentlich erreichbar, auch wenn das Repo privat ist.

## Aufbau

| Datei | Inhalt |
|---|---|
| `index.html` | Die ganze App (Leaflet 1.9.4 von unpkg, Kacheln von tile.openstreetmap.org) |
| `data/preise.json` | Preise je Wohnungsmarktgebiet (28 Gebiete, 5 Kennzahlen, 2021–2025) und stadtweite Reihen |
| `data/gebiete.geojson` | Stadtbezirksteile mit Zuordnung zum Wohnungsmarktgebiet |
| `data/gemeinden.geojson` | Gemeinden im Umland mit Angebotsmieten 2014–2024 |
| `data/plz.geojson` | 126 PLZ-Gebiete im Großraum München |
| `data/transit.geojson` | U1–U8, S1–S8, S20 |
| `storyboard/` | Storyboard und Animatic für ein 52-s-Erklärvideo |
| `tools/` | Skripte, mit denen die Daten und das Animatic gebaut wurden |

## Datenquellen

- **Stadt, fünf Kennzahlen:** Landeshauptstadt München, Referat für Stadtplanung und Bauordnung, Wohnungsmarktbarometer 2021 bis 2025 und 1. Halbjahr 2026 (Basis: ImmoScout24-Inserate). https://stadt.muenchen.de/infos/wohnungsmarktbeobachtung-muenchen.html
  - Die Ausgaben 2021–2023 sind auf der Stadtseite nicht mehr verlinkt; abgerufen über das Internet Archive (web.archive.org), Originaladressen:
    - 2021: `https://stadt.muenchen.de/dam/jcr:32e38424-d0d8-43f5-a84a-ce1823401b0b/LHM_Wohnungsmarktbarometer2021.pdf` (Archiv 2023-04-18)
    - 2022: `https://stadt.muenchen.de/dam/jcr:def73a5c-c698-4d62-b7b2-6bb302019f02/LHM_Wohnungsmarktbarometer2022_web.pdf` (Archiv 2024-02-09)
    - 2023: `https://stadt.muenchen.de/dam/jcr:64836d97-f8a0-4945-8781-58ea454d01ae/LHM_Wohnungsmarktbarometer2023_web.pdf` (Archiv 2024-08-03)
  - Ausgelesen mit `tools/build_historie.py` (Tabellen „… nach Teilgebieten“; 2021 Wiedervermietung aus der Spalte „Gesamt“ der Tabelle nach Wohnungsgrößen). Das Skript gleicht 2024 gegen die vorhandenen Werte ab (identisch) und die Stadtzeile jeder Tabelle gegen die stadtweite Reihe.
- **Angebotsmiete Stadt + Umland:** Bayerisches Staatsministerium der Justiz, „Auswertung der Angebotsmieten in Bayern“ (xlsx, 2014–2019 und 2020–2024, Methodenwechsel 2019/2020). https://www.justiz.bayern.de/ministerium/gesetzgebung/
- **Stadtbezirksteile:** Geoportal München (WFS `gsm_wfs:vablock_bezirksteil`), über opendata.muenchen.de.
- **PLZ:** github.com/yetzt/postleitzahlen (aus OpenStreetMap, ODbL).
- **Gemeindegrenzen, Bahnnetz, Karte:** © OpenStreetMap-Mitwirkende (ODbL), über die Overpass-API (Spiegel maps.mail.ru; overpass-api.de sperrt den ursprünglichen Rechner).

Alle Preise sind Angebotspreise, keine Abschlusspreise. ImmoScout24 wird nicht direkt ausgelesen.

## Bekannte Grenzen

- Werte je Stadtteil für 2021–2025. Die Gebietseinteilung (28 Wohnungsmarktgebiete) ist in allen Ausgaben gleich; alle Gebiete wurden übernommen, kein Wert fehlt.
- 2021–2023 sind die Werte so, wie sie im jeweiligen Barometer standen. Spätere Ausgaben haben die stadtweiten Werte teils revidiert, deutlich bei 2022 (Stadtzeile 2022er-Bericht vs. heutige Reihe: Erstbezug 22,27 vs. 22,05 €, möbliert 26,46 vs. 25,35 €, Kauf Neubau 13.500 vs. 12.868 €, Kauf Bestand 9.889 vs. 9.690 €). Revidierte Werte je Gebiet gibt es nicht; Vergleiche 2022 mit anderen Jahren daher mit Vorsicht.
- Datenaufbereitung 2021 durch F+B (statt direkt Immobilien Scout GmbH); die Barometer nennen für Kaufpreise 2021 einen Methodenwechsel.
- 2020 und früher nicht übernommen: Das Barometer 2020 wertet nur das 1. Halbjahr aus, die Stadtzeilen weichen bis 8 % von der Jahresreihe ab. Das Barometer 2017 ist auch im Archiv nicht abrufbar (404).
- Die 28 Wohnungsmarktgebiete sind aus Stadtbezirksteilen genähert (Freimann, Nymphenburg, Giesing/Harlaching, Pasing/Obermenzing, Solln/Forstenried).
- Kaufpreise je Umlandgemeinde sind nicht frei veröffentlicht (Gutachterausschuss Landkreis München nur auf Anfrage).

## Skripte in `tools/`

Die Skripte erwarten, aus dem Repo-Hauptordner gestartet zu werden; Rohdaten gehören in `raw/` (nicht im Repo, siehe `.gitignore`). Rohdaten (PDFs, xlsx, OSM-Exporte) liegen nicht im Repo, die Quellen oben nennen, woher sie kommen. Abhängigkeiten: Python 3 mit `pypdf`, `openpyxl`, `Pillow`; `ffmpeg`; für die Sprecherspur macOS `say`.

## Offene Punkte

1. Historie je Stadtteil vor 2021 (nur Halbjahreswerte, siehe Bekannte Grenzen)
2. Kaufpreise Umland, sobald Daten vom Gutachterausschuss vorliegen
3. Echte Bildschirmaufnahme und Vertonung, 9:16-Fassung
