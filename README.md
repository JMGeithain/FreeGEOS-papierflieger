# Papierflieger für FreeGEOS

24 Papierflieger mit bebilderten Faltanleitungen, Schritt für Schritt am
Bildschirm oder als Blatt zum Ausdrucken.

![Übersicht](bilder/uebersicht.png)
![Schritt](bilder/schritt.png)
![Ausdruck](bilder/ausdruck.png)

## Installation

`fertig/PAPFL.GEO` in den Ordner `WORLD` kopieren und **Papierflieger** öffnen.
`PAPFLEC.GEO` ist die Fehlerprüf-Version für ein EC-System.

## Die Flieger

| Art | Flieger |
|---|---|
| Weitflug | Klassischer Pfeil, Bulldogge, Nadel, Delta, Rakete, Hammerhai, Hecht |
| Gleiter | Einfacher Gleiter, Nasenschloss, Falke, Rochen, Albatros, Schwalbe, Tarnkappe, Möwe, Segler |
| Kunstflug | Mops, Düsenjäger, Looping, Brummer, Spatz |
| Besondere | Ringflieger, Hubschrauber, Wirbler |

## Drucken

*Datei → Drucken* (Strg+P) druckt den gewählten Flieger. Im Druckdialog:

- **Anleitung mit allen Schritten** – eine A4-Seite mit Bildern und Texten
- **Faltvorlage 1:1** – ein A4-Blatt mit allen Falzlinien in Originalgröße.
  Die Zahl an der Linie ist der Schritt der Anleitung.

Als Papier im Druckdialog A4 einstellen. Passt das Papier nicht, bietet GEOS
eine Verkleinerung an; die Faltvorlage stimmt dann nicht mehr. Ränder, die der
Drucker nicht bedrucken kann, fehlen auf der Vorlage.

## Bedienung

Klick auf ein Bild öffnet den Flieger. **← →** blättern, **↑ ↓** wechseln den
Flieger, **Esc** Übersicht, **Pos1/Ende** Infoseite/fertiger Flieger,
Strg+A alle Schritte, Strg+N/V nächster/voriger Flieger, F1 Hilfe.
*Flieger → Anzeigen* beschränkt die Übersicht auf eine Art,
*Optionen → Papierfarbe* wählt Blau, Gelb, Rot oder Grün.

## Quelltext

| Datei | Inhalt |
|---|---|
| `papfl.goc` | Klassen, Menüs, Druckdialog, Zustand, Nachrichten – hier anfangen |
| `pbild.goh` | ein Schrittbild zeichnen, für Bildschirm und Drucker |
| `pseite.goh` | Bildschirmseiten |
| `pdruck.goh` | die beiden Druckseiten |
| `pablauf.goh` | Ablauf, Maus, Tastatur, Einstellungen |
| `pdaten.goh` | erzeugt aus `tools/flieger.py` |

## Eigene Flieger ergänzen

In `tools/flieger.py` steht jeder Flieger als Folge von Falzen in Millimetern
mit dem Text dazu. `tools/falten.py` faltet das Blatt rechnerisch nach und
bricht ab, wenn das Papier reißen oder sich durchdringen würde. Bilder,
Schlussansicht und Faltvorlage entstehen daraus von selbst.

```
pip install numpy shapely cairocffi
python3 tools/vorschau.py ausgabeordner     (Bilder zum Prüfen)
python3 tools/gen_flieger.py                (schreibt pdaten.goh)
```

Kommen Flieger dazu, in `papfl.gp` je eine Zeile `resource PlanNN` ergänzen.

`vorschau.py` schätzt auch die Lage des Schwerpunkts zum Neutralpunkt. Das ist
nur eine grobe Rechnung und ersetzt kein Probefliegen.

## Bauen

```
copy Papierflieger %LOCAL_ROOT%\Appl\Papierflieger
cd %LOCAL_ROOT%\Appl\Papierflieger
mkmf
pmake depend
pmake papflec.geo
pmake papfl.geo
```

Kennung `PAPF`, Hersteller-ID 16506.

2026 © Johannes Möller, Syhra – Apache-Lizenz 2.0
