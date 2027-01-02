# Papierflieger für FreeGEOS

**Version 1.0.4 (2. Januar 2027):** F1 öffnet die Hilfe jetzt über denselben Weg wie das Fragezeichen in der Titelleiste (`MSG_META_BRING_UP_HELP`) statt über `HelpSendHelpNotification()`.

**Version 1.0.3 (29. Dezember 2026):** Ursache der Schraffur im Info-Fenster behoben: Der GString des Info-Logos fehlte die Endemarke `GSEndString()` (die Programmsymbole hatten sie schon). Minimal-App unter ISUI 1280×1024: ohne Endemarke 8/8 Varianten mit Artefakten ab dem 2. Öffnen, mit Endemarke zweimal 5× pixelgleich sauber, Logo sichtbar und transparent. Nur diese eine Zeile im Logo plus Versionsnummer geändert, sonst unverändert. Von Johannes auf seinem System bestätigt und hochgeladen.

Version 1.0.2 (28. Dezember 2026): Das JME-Logo im Info-Fenster ist jetzt durchsichtig (transparent) statt auf einem grauen Quadrat zu stehen – `Papierflieger/plogo.goh` hat dafür eine Masken-Ebene (`BMT_MASK`) bekommen, übernommen vom GeoWeihnacht-Logo, dessen Farb-Ebene byte-identisch zum bisherigen Papierflieger-Logo ist; kein Logo-Pixel wurde geändert, ohne Maske malte GEOS den grauen Bildhintergrund (Farbindex 7) als Quadrat mit. Sonst unverändert.

Version 1.0.1 (28. Dezember 2026): Im Info-Fenster steht jetzt „Programmiert mit Hilfe von KI (Muse, ChatGPT und Claude)“; sonst unverändert.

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

## Echte GeoWrite-Hilfe (25. Dezember 2026)

Aus `hilfe/papierflieger.txt` wurde die compilierte Hilfedatei `fertig/PAPFLH.000` („Papierflieger Hilfe“) erzeugt (mit `tools/hilfe.py`; Inhaltsverzeichnis mit blauen Pfeilen). Sie gehört nach `USERDATA\HELP`; F1 bzw. das Fragezeichen öffnet sie. Nur eine Sprachfassung mit demselben Langnamen darf dort liegen.
