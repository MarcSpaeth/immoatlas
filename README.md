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
| `data/preise.json` | Preise je Wohnungsmarktgebiet (28 Gebiete, 5 Kennzahlen, 2024 und 2025) und stadtweite Reihen |
| `data/gebiete.geojson` | Stadtbezirksteile mit Zuordnung zum Wohnungsmarktgebiet |
| `data/gemeinden.geojson` | Gemeinden im Umland mit Angebotsmieten 2014–2024 |
| `data/plz.geojson` | 126 PLZ-Gebiete im Großraum München |
| `data/transit.geojson` | U1–U8, S1–S8, S20 |
| `storyboard/` | Storyboard und Animatic für ein 52-s-Erklärvideo |
| `tools/` | Skripte, mit denen die Daten und das Animatic gebaut wurden |

## Datenquellen

- **Stadt, fünf Kennzahlen:** Landeshauptstadt München, Referat für Stadtplanung und Bauordnung, Wohnungsmarktbarometer 2024, 2025 und 1. Halbjahr 2026 (Basis: ImmoScout24-Inserate). https://stadt.muenchen.de/infos/wohnungsmarktbeobachtung-muenchen.html
- **Angebotsmiete Stadt + Umland:** Bayerisches Staatsministerium der Justiz, „Auswertung der Angebotsmieten in Bayern“ (xlsx, 2014–2019 und 2020–2024, Methodenwechsel 2019/2020). https://www.justiz.bayern.de/ministerium/gesetzgebung/
- **Stadtbezirksteile:** Geoportal München (WFS `gsm_wfs:vablock_bezirksteil`), über opendata.muenchen.de.
- **PLZ:** github.com/yetzt/postleitzahlen (aus OpenStreetMap, ODbL).
- **Gemeindegrenzen, Bahnnetz, Karte:** © OpenStreetMap-Mitwirkende (ODbL), über die Overpass-API (Spiegel maps.mail.ru; overpass-api.de sperrt den ursprünglichen Rechner).

Alle Preise sind Angebotspreise, keine Abschlusspreise. ImmoScout24 wird nicht direkt ausgelesen.

## Bekannte Grenzen

- Werte je Stadtteil nur für 2024 und 2025. Ältere Barometer-Ausgaben (2023 und früher) sind auf der Stadtseite umgezogen; eine neue Adresse für 2023 ist `https://stadt.muenchen.de/dam/jcr:64836d97-f8a0-4945-8781-58ea454d01ae/LHM_Wohnungsmarktbarometer2023.pdf`.
- Die 28 Wohnungsmarktgebiete sind aus Stadtbezirksteilen genähert (Freimann, Nymphenburg, Giesing/Harlaching, Pasing/Obermenzing, Solln/Forstenried).
- Kaufpreise je Umlandgemeinde sind nicht frei veröffentlicht (Gutachterausschuss Landkreis München nur auf Anfrage).

## Skripte in `tools/`

Die Skripte wurden aus einem temporären Arbeitsordner heraus ausgeführt; die Pfade am Dateianfang (`P=`, `OUT=`, `IMG=`) müssen vor einem erneuten Lauf angepasst werden. Rohdaten (PDFs, xlsx, OSM-Exporte) liegen nicht im Repo, die Quellen oben nennen, woher sie kommen. Abhängigkeiten: Python 3 mit `pypdf`, `openpyxl`, `Pillow`; `ffmpeg`; für die Sprecherspur macOS `say`.

## Offene Punkte

1. Historie je Stadtteil aus älteren Wohnungsmarktbarometern
2. Kaufpreise Umland, sobald Daten vom Gutachterausschuss vorliegen
3. Echte Bildschirmaufnahme und Vertonung, 9:16-Fassung
4. Haltestellennamen, Adresssuche, Gemeindegrenzen ein-/ausblendbar
