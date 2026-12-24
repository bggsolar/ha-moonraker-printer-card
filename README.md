<img src="custom_components/moonraker_printer_card/brand/icon.png" width="96" align="right" alt="">

# Moonraker Printer Card

**Deutsch** | [English](README.en.md)

Eine Lovelace-Karte für Klipper-Drucker, die über die
[Moonraker-Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant)
in Home Assistant eingebunden sind. Im visuellen Editor wählst du nur das
Drucker-Gerät aus, die Karte findet alle Entitäten selbst.

<img src="docs/preview.png" width="420" alt="Vorschau der Karte während eines Drucks">

Entstanden für einen Elegoo Neptune 4 Pro, funktioniert aber mit jedem Drucker,
den die Moonraker-Integration anlegt.

## Dank

Vorbild für viele Funktionen ist die [Snapmaker U1 Card](https://github.com/Ironoxx/ha-snapmaker-u1-card) von
[Ironoxx](https://github.com/Ironoxx), zum Beispiel für die Reiter, die Sperre während des Drucks und den Wartungsplaner.
Danke dafür! Wer einen Snapmaker U1 hat, ist dort richtig, beide Karten arbeiten bei den Spulen zusammen.

Danke auch an die Projekte, auf denen diese Karte aufbaut: die
[Moonraker-Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant),
[Spoolman](https://github.com/Donkie/Spoolman) und die
[Spoolman-Integration](https://github.com/Disane87/spoolman-homeassistant). Das Modell der Spaghetti-Erkennung stammt von
[Obico](https://github.com/TheSpaghettiDetective/obico-server).

## Funktionen

- Status, Lichtschalter (`output_pin …light…`) und Filamentsensor im Kopf
- Vier Reiter: Übersicht, Steuerung, Dateien, System (oder alles untereinander mit `layout: list`)
- Dateien auf dem Drucker mit Dauer, Gewicht und Material; Druckstart erst, wenn du „Das Druckbett ist frei“ angehakt hast,
  mit aktuellem Kamerabild und Warnung bei falschem Material oder zu wenig Filament.
  Kennt eine ältere Moonraker-Version den Slicer nicht (z. B. OrcaSlicer am Neptune 4), liest die Integration die Werte direkt aus der Druckdatei
- Vorheizen per Knopf, Abkühlen, Temperaturverlauf der letzten Stunde, G-Code-Zeile
- Systemwerte, Firmware-Neustart, Herunterfahren
- Smart Plug (wahlweise): einschalten und warten, Druck bei ausgeschaltetem Drucker starten, nach dem Druck oder bei Leerlauf ausschalten
- Spaghetti-Erkennung (wahlweise): prüft das Kamerabild während des Drucks lokal, ohne Cloud, und meldet Fehldrucke mit Bild und Pause-Knopf
- Kamera live oder als Standbild, **drehbar (0/90/180/270°) und spiegelbar**, ohne card-mod; während des Drucks liegen Fortschritt, Schicht, Restzeit, Fertigzeit und Spule im Bild
- Laufender Druck: Vorschaubild, Fortschrittsbalken, Datei, Schicht *x / y*
  (oder Z-Höhe, wenn der Slicer keine Schichtinfo liefert), Restzeit, Fertig-um-Uhrzeit,
  Laufzeit, Filamentverbrauch, Geschwindigkeit
- Pause / Fortsetzen / Abbrechen (mit Rückfrage)
- Alle Heizungen mit Ist-, Sollwert und Leistung; Sollwert per −/+ in 5-°C-Schritten,
  Antippen öffnet den genauen Regler. Mehrere Bettzonen (z. B. `heater_bed1`) und Extruder werden erkannt.
- Bauteillüfter, Geschwindigkeitsfaktor, Home, Not-Aus (mit Rückfrage)
- Eingelegte Spule aus [Spoolman](https://github.com/Donkie/Spoolman) mit Farbe und Restgewicht, Antippen öffnet die Auswahl
- Spulen per QR-Etikett ein- und ausbuchen, auch für den Snapmaker U1
- Spulenetiketten drucken: eigene Karte mit Suche und Mehrfachauswahl, dazu ein Knopf an jeder Spule der Spoolman-Integration
- Sperre während des Drucks: Temperaturen, Lüfter und Geschwindigkeit erst nach Antippen des Schlosses, Home gar nicht.
  Pause, Abbrechen und Not-Aus bleiben immer bedienbar (mit Rückfrage bei Abbrechen und Not-Aus).
- Wartungsplaner nach Druckstunden und Monaten, mit Fälligkeit und „Erledigt“
- Statistik: Anzahl Drucke, Gesamtdruckzeit, Filament, längster Druck
- Deutsch und Englisch, folgt dem HA-Theme (hell/dunkel)

## Installation

Voraussetzung ist die [Moonraker-Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant),
für die Filamentbuchung zusätzlich die [Spoolman-Integration](https://github.com/Disane87/spoolman-homeassistant),
für den Etikettendruck außerdem [hass-marklife](https://github.com/eigger/hass-marklife) mit einem Marklife-Drucker.
Getestet mit Home Assistant 2026.2.

1. HACS → ⋮ → *Benutzerdefinierte Repositories* → `https://github.com/bggsolar/ha-moonraker-printer-card`, Typ **Integration**.
2. *Moonraker Printer Card* herunterladen und Home Assistant neu starten.
3. *Einstellungen → Geräte & Dienste → Integration hinzufügen → Moonraker Printer Card*, Drucker, Kamera und
   Handys wählen. Die Karte wird dabei automatisch als Dashboard-Ressource eingetragen.

Ohne HACS: `custom_components/moonraker_printer_card` nach `/config/custom_components/` kopieren, dann ab Schritt 2 (Neustart).

### Nach einem Update

Home Assistant neu starten, möglichst nicht während eines Drucks. Browser und App behalten die alte Karte oft im
Zwischenspeicher: im Browser mit Strg + F5 neu laden, die App ganz schließen und neu öffnen. Typisches Zeichen ist die
Meldung *Custom element doesn't exist* bei einer Karte, die mit dem Update neu dazugekommen ist, oder Felder unter
*Konfigurieren*, die leer sind oder `power_switch` statt „Smart Plug des Druckers“ heißen.

### Umstieg von 0.4.0 oder älter

Bis 0.4.0 war das Repository in HACS ein *Dashboard*-Element. HACS kann den Typ nicht ändern:

1. In HACS *Moonraker Printer Card* entfernen und den Eintrag unter *Benutzerdefinierte Repositories* löschen.
2. Installation wie oben, mit Typ **Integration**. Die Karte im Dashboard bleibt mit ihren Einstellungen erhalten.
3. **Danach** die alten Pakete `neptune_spoolman.yaml`, `neptune_wartung.yaml` und `neptune_meldungen.yaml` aus
   `/config/packages/` löschen und Home Assistant neu starten.

Solange die alten Pakete aktiv sind, übernimmt die Integration nur deren Werte (Spule, gebuchter Verbrauch,
Wartungsstände, Intervalle) und bucht selbst nichts. Unter *Einstellungen* erscheint dazu ein Reparaturhinweis.
`spool_entity` und `maintenance_entity` in der Karte werden nicht mehr gebraucht und ignoriert.

## Konfiguration

Karte hinzufügen → *Moonraker Printer Card* und den Drucker auswählen. Oder in YAML:

```yaml
type: custom:moonraker-printer-card
device_id: 0123456789abcdef   # Drucker-Gerät aus der Moonraker-Integration
camera_rotation: 180
```

Fertige Beispiele zum Kopieren stehen in [docs/examples.md](docs/examples.md).

| Option | Standard | Beschreibung |
|---|---|---|
| `device_id` | – | Moonraker-Gerät (im Editor auswählbar) |
| `prefix` | – | Alternativ: Entitäts-Präfix, z. B. `mein_drucker` |
| `name` | Gerätename | Überschrift |
| `camera` | automatisch | Kamera-Entität fest vorgeben (empfohlen, wenn der Drucker mehrere Kamera-Entitäten hat) |
| `camera_rotation` | `0` | `0`, `90`, `180` oder `270` |
| `camera_mirror` | `false` | Bild horizontal spiegeln |
| `camera_live` | `true` | Live-Video statt Standbilder. Liefert die Kamera keinen Stream, schaltet die Karte automatisch auf Standbilder um. |
| `camera_overlay` | `true` | Während des Drucks liegen Status, Datei, Vorschaubild, Fortschritt, Schicht, Restzeit, Fertigzeit und Spule über dem Kamerabild. `false` zeigt sie darunter. |
| `camera_refresh` | `2` | Standbild-Intervall in Sekunden |
| `lock_while_printing` | `true` | Regler und Home während des Drucks sperren |
| `unlock_seconds` | `60` | So lange bleiben die Regler nach der letzten Bedienung entsperrt |
| `layout` | `tabs` | `tabs` = Reiter, `list` = alles untereinander (ohne Dateien, Verlauf, G-Code und System) |
| `presets` | PLA 210/60, PETG 240/70 | Vorheizen: Liste aus `name`, `nozzle`, `bed` (nur in YAML) |
| `power_entity` | – | Nur ein Schalter im Kopf der Karte, während des Drucks gesperrt. Besser ist der [Smart Plug in der Integration](#smart-plug-einschalten-warten-ausschalten), er hat Vorrang |
| `show_camera` | `true` | Kamera anzeigen |
| `show_temperatures` | `true` | Temperaturen anzeigen |
| `show_controls` | `true` | Lüfter, Geschwindigkeit, Home, Not-Aus anzeigen |
| `show_stats` | `true` | Statistik anzeigen |

### Filamentverbrauch in Spoolman buchen

Die Integration legt am Drucker die Auswahl *Spule* mit allen Spulen aus Spoolman an. Der Verbrauch
wird bei Druckende, Abbruch und Spulenwechsel in der Pause auf die gewählte Spule gebucht. Ist
Spoolman nicht erreichbar, wird später nachgebucht.

Gegen Fehlbuchungen: Wird das Filament entnommen, springt die Auswahl auf „- keine -“. Nach dem
Einlegen wird nach der Spule gefragt. Passt das Material im Dateinamen nicht zur gewählten Spule,
wird nachgefragt und erst nach der Antwort gebucht. Reicht der Rest nicht für den Druck, kommt eine Warnung.

### Spulen per QR-Etikett ein- und ausbuchen

*Spule scannen* öffnet in der Home-Assistant-App den Scanner. Gelesen werden die Etiketten aus Spoolman
(Adresse `…/spool/show/5` oder `web+spoolman:s-5`). Danach lässt sich die Spule einbuchen, aus dem Drucker ausbuchen,
einem Lagerort zuordnen oder als leer archivieren. Ist der Platz belegt oder läuft ein Druck, wird vorher nachgefragt.
Im Browser am PC wählst du die Spule stattdessen aus einer Liste.

Der Knopf sitzt in der Druckerkarte bei der Spule. Dort steht das Ziel schon fest: Der Dialog bietet nur diesen Drucker
an. Steckt die Spule noch in einem anderen Drucker, nennt er den Platz, zum Beispiel den Kopf des U1, und bucht sie dort aus.

Für andere Dashboards gibt es eine kleine Karte mit allen Plätzen. Sie kennt auch die vier Köpfe des Snapmaker U1,
wenn dort die [U1-Karte](https://github.com/Ironoxx/ha-snapmaker-u1-card) mit Spoolman eingerichtet ist. Mit dem
QR-Knopf in einer Zeile scannst du direkt für diesen Platz, mit dem großen Knopf wählst du den Platz nach dem Scan:

```yaml
type: custom:moonraker-spool-scan-card
title: Spulen   # optional
```

Lagerort und Archivieren brauchen die Spoolman-Integration. Für Karten gibt es keinen offiziellen Zugang zum Scanner
der App. Sollte ein Update das ändern, bleibt die Auswahl aus der Liste.

### Spulenetiketten drucken

Gedruckt wird auf einem Marklife-Etikettendrucker, zum Beispiel einem P15, über die Integration
[hass-marklife](https://github.com/eigger/hass-marklife). Einrichten:

1. Drucker in hass-marklife hinzufügen, Etiketten mit 50 × 15 mm einlegen.
2. *Einstellungen → Geräte & Dienste → Moonraker Printer Card → Konfigurieren → Etikettendruck* öffnen. Ein einzelner
   Drucker und die Adresse von Spoolman sind schon vorgeschlagen, nur noch speichern. Bei mehreren 3D-Druckern reicht einer.

Auf dem Etikett stehen der QR-Code, Nummer und Material, Filamentname sowie Hersteller mit dem Tag der ersten Verwendung.
Gibt es in Spoolman an der Spule ein Textfeld mit dem Schlüssel `anbruch`, steht stattdessen dessen Inhalt dort.

Danach gibt es drei Wege:

- Die Karte *Spool Label Card*: suchen, nach Neueste oder Nummer sortieren, mehrere Spulen ankreuzen, drucken.
  „Ohne Etikett“ wählt alle, deren Etikett noch nicht über diese Knöpfe gedruckt wurde. Bei einem Fehler hält sie an,
  der Rest bleibt ausgewählt. Die Seite muss dabei offen bleiben. Mit „Als gedruckt vermerken“ hakst du Etiketten ab,
  ohne zu drucken, zum Beispiel wenn der Drucker ein gutes Etikett nicht bestätigt hat. Haben alle gewählten schon
  einen Vermerk, entfernt der Knopf ihn. Für Automationen gibt es dafür die Aktion `moonraker_printer_card.mark_label`.
- Den Knopf *Etikett #5 drucken* auf der Geräteseite jeder Spule in der
  [Spoolman-Integration](https://github.com/Disane87/spoolman-homeassistant). Neue Spulen bekommen ihn automatisch.
- *Etikett drucken* im Dialog nach dem Scannen oder Auswählen einer Spule.

```yaml
type: custom:moonraker-spool-label-card
title: Spulenetiketten   # optional
```

<img src="docs/spool-label-card.png" width="320" alt="Karte mit Suche, Layout-Auswahl und angekreuzten Spulen">

**Verbindung.** Drucker wie der P15 beherrschen klassisches Bluetooth und Bluetooth Low Energy unter derselben Adresse.
Bei einem Bluetooth-Adapter direkt an Home Assistant wählt die Integration vor jedem Druck Low Energy, sonst scheitert die
Verbindung oft mit `BREDR.ProfileUnavailable`. Bei Streifen im Druck oder Abbrüchen hilft meist ein kürzerer Abstand.

**Layout aus Spoolman (wahlweise).** Voreingestellt ist das eingebaute Etikett. Hast du im Label-Designer von Spoolman
eigene Etiketten für Spulen entworfen, erscheint in der Karte das Feld *Layout* mit allen Entwürfen und ihrer Größe.
Die Auswahl gilt für alle Druckknöpfe und steht auch als Entität *Etikettenlayout* am Etikettendrucker bereit. Bearbeitet
wird nur in Spoolman; jeder Druck liest den gespeicherten Entwurf neu. Neue Entwürfe erscheinen nach höchstens einer Minute.

- Die Größe im Entwurf muss zu den eingelegten Etiketten passen (P15: höchstens 15 mm Höhe).
- Zu langer Text wird verkleinert statt abgeschnitten, mehrzeilig wird er nur, wenn der Entwurf darunter Platz lässt.
- Der QR-Code bekommt gleich große Punkte und dafür bei Bedarf weniger Fehlerkorrektur, das Logo in der Mitte entfällt.
- Ein Datum erscheint mit Jahr. Farben werden schwarz oder weiß.

Für andere Drucker lässt sich auf derselben Seite ein eigenes Skript wählen. Es bekommt die
Spulennummer als `spool_id` (gleichbedeutend: `spule`) und hat Vorrang. Ein Beispiel steht in
[docs/examples.md](docs/examples.md#eigenes-skript-für-den-etikettendruck). Bricht das Skript mit `stop` ab, gilt das
Etikett trotzdem als gedruckt, nur Fehler einer Aktion werden gemeldet.

### Mehrere Drucker: jede Spule nur an einem Platz

Jeder Drucker bucht seinen Verbrauch selbst. Wäre eine Spule zweimal eingebucht, würde bei beiden Drucken von ihr
abgezogen. Deshalb prüft die Integration bei jeder Auswahl alle anderen Drucker dieser Integration und die Köpfe eines
Snapmaker U1. Das gilt für den Scan, die Auswahl *Spule*, Knöpfe in Push-Nachrichten und Automationen:

| Die Spule ist … | Das passiert |
|---|---|
| nirgends eingebucht | wird eingebucht |
| an einem anderen Drucker, der nicht druckt | wird dort ausgebucht und hier eingebucht, mit Hinweis in Home Assistant (beim Scan wird vorher gefragt) |
| an einem anderen Drucker, der gerade druckt | wird abgelehnt, bis der Druck beendet ist |
| in der U1-Karte von Hand gewählt, aber hier eingebucht | wird hier ausgebucht, mit Hinweis |
| doppelt eingebucht, zum Beispiel weil hier gerade gedruckt wird oder die U1-Karte sie nach Farbe selbst zugeordnet hat | nur Meldung in Home Assistant und als Push; bitte an einem Platz ausbuchen |

Die Prüfung braucht keine Einstellung. Erkannt werden alle Drucker, die in dieser Integration eingerichtet sind, und
Snapmaker U1, deren U1-Karte mit Spoolman verbunden ist. Andere Drucker kennt sie nicht. Die U1-Karte selbst kennt die anderen Drucker nicht.

### Wartungsplaner

Der Sensor *Wartung* zählt Druckstunden und Monate seit der letzten Wartung (Druckplatte, Düse, Achsen,
Z-Spindeln, Riemen). Die Intervalle änderst du durch Antippen des Wartungspunkts in der Karte oder unter
*Konfigurieren* bei der Integration. 0 = aus. Die Startwerte sind Richtwerte.

Für Automationen und eigene Knöpfe gibt es die Aktionen `moonraker_printer_card.maintenance_done` (Wartungspunkt
erledigt) und `moonraker_printer_card.set_maintenance_interval` (Intervall ändern). Ein Beispiel steht in
[docs/examples.md](docs/examples.md#wartung-per-knopf-als-erledigt-melden).

### Smart Plug: einschalten, warten, ausschalten

Hängt der Drucker an einem Smart Plug, wähle ihn unter *Konfigurieren → Smart Plug und Ausschalten*. Ohne Smart Plug
ändert sich nichts, und auch mit ihm geht der Drucker erst dann von selbst aus, wenn du es einschaltest.

<img src="docs/power.png" width="640" alt="Karte bei ausgeschaltetem Drucker und nach einem Druck">

- **Einschalten und warten:** Die Karte zeigt, dass der Drucker startet, und meldet, wenn er nach 5 Minuten nicht bereit ist.
- **Drucken bei ausgeschaltetem Drucker:** Im Reiter *Dateien* bleibt die letzte Liste mit bis zu 40 Dateien sichtbar. Nach
  der Rückfrage schaltet die Integration ein, wartet und startet den Druck. Bis dahin lässt er sich in der Karte abbrechen.
- **Nach dem Druck ausschalten:** Schalter in der Karte. Nach einem fertigen oder abgebrochenen Druck wartet die Integration
  mindestens 5 Minuten und bis Düse und Bett unter 50 °C sind (beides einstellbar). Wird es im Raum nicht kälter, reicht es,
  wenn die Temperatur 30 Minuten lang nicht mehr sinkt. Ein neuer Druck oder *Anlassen* hebt das auf, eine eingeschaltete
  Heizung hält es an. Nach einem Fehler bleibt der Drucker an.
- **Bei Leerlauf ausschalten:** nach einstellbarer Zeit ohne Druck und Heizung, 0 = aus. 5 Minuten vorher kommt eine
  Push-Nachricht mit dem Knopf *Anlassen*.

Vor dem Ausschalten wird der Verbrauch gebucht und das System des Druckers heruntergefahren (abschaltbar). Während eines
Drucks wird nicht ausgeschaltet, auch wenn der Drucker gerade nicht antwortet. Ist er mitten im Druck hängen geblieben,
hilft die Aktion *Drucker ausschalten* mit *Erzwingen*. Das alles gilt für die Karte und den Schalter *Strom* am Drucker. Wer den
Smart Plug selbst schaltet, umgeht die Prüfungen.

| Aktion | Wirkung |
|---|---|
| `moonraker_printer_card.power_on` | einschalten, mit `wait` erst weitermachen, wenn der Drucker bereit ist |
| `moonraker_printer_card.start_print` | Datei drucken, vorher bei Bedarf einschalten |
| `moonraker_printer_card.cancel_start` | den wartenden Druck doch nicht starten |
| `moonraker_printer_card.keep_on` | diesmal nicht von selbst ausschalten |
| `moonraker_printer_card.power_off` | herunterfahren und ausschalten |

Ein Beispiel steht in [docs/examples.md](docs/examples.md#drucker-morgens-einschalten).

### Spaghetti-Erkennung

Während eines Drucks prüft die Integration alle 10 Sekunden das Kamerabild. Sieht der Druck misslungen aus, zeigt die Karte
eine Warnung, und du bekommst eine Push-Nachricht mit Bild und den Knöpfen *Pausieren* und *Alles in Ordnung*. **Von selbst
pausiert sie nur, wenn du das einschaltest.** Die Bilder bleiben auf deinem Home Assistant.

<img src="docs/spaghetti.png" width="640" alt="Karte mit Verdacht auf Fehldruck und Karte mit aktiver Erkennung">

Das Modell läuft in der App **Print Watch** aus diesem Repository. Sie braucht Home Assistant OS auf einem 64-Bit-Gerät,
etwa 800 MB Platz und während eines Drucks rund 400 MB Arbeitsspeicher, sonst unter 50 MB.

1. [Dieses Repository im App-Store hinzufügen](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fbggsolar%2Fha-moonraker-printer-card).
   Von Hand: *Einstellungen → Apps → App Store → ⋮ → Repositories*, dort `https://github.com/bggsolar/ha-moonraker-printer-card` eintragen.
2. *Print Watch* installieren und starten. Die App wird dabei auf deinem Gerät gebaut, das dauert ein paar Minuten.
   Einzustellen ist nichts, sie verbindet sich von selbst mit der Integration.
3. Beim Drucker *Konfigurieren → Spaghetti-Erkennung* einschalten und die Kamera wählen.

Danach lassen sich Erkennung und Empfindlichkeit auch in der Karte unter *System* umstellen, sogar mitten im Druck. Dort
steht auch der aktuelle Verdacht in Prozent, bei 100 % kommt die Meldung. Während eines Drucks zeigt die Übersicht, ob die
Erkennung läuft. So arbeitet sie:

- Die ersten 5 Minuten eines Drucks werden nicht geprüft, dort stören Reinigungslinie und Aufheizen.
- Gemeldet wird erst, wenn mehrere Bilder nacheinander verdächtig sind, frühestens nach etwa 40 Sekunden.
- Die Nachricht ist kritisch und kommt auch bei „Nicht stören“ an. Mit dem Schalter *Kritische Nachricht mit Ton* (ab Werk aus)
  hat sie auch bei stummem iPhone einen Ton, ohne ihn kommt sie auf dem iPhone lautlos. Die Home-Assistant-App muss dafür in
  den iOS-Einstellungen kritische Hinweise senden dürfen.
- *Bei Verdacht automatisch pausieren* (ab Werk aus) hält den Druck beim ersten Verdacht einmal an. Setzt du ihn fort, wird
  derselbe Druck nicht noch einmal pausiert. Schalte es erst ein, wenn einige Drucke ohne Fehlalarm gelaufen sind: Eine Pause
  kann eine Stelle am Teil hinterlassen, und nach langer Pause kann Klipper die Heizungen abschalten.
- *Alles in Ordnung* schaltet die Erkennung für den laufenden Druck ab, beim nächsten ist sie wieder da.
- Wie viele Fehldrucke sie findet, hängt von Kamera und Licht ab. Abgelöste Teile ohne lose Fäden, verstopfte Düsen und
  Schichtversatz erkennt sie oft nicht. **Sie ersetzt weder Aufsicht noch Rauchmelder.** Ob das Druckbett frei ist, prüft sie nicht.

Für Automationen gibt es den Sensor *Verdacht auf Fehldruck* am Drucker und die Aktion
`moonraker_printer_card.ignore_warning`.

### Push-Nachrichten

Unter *Konfigurieren → Kamera und Push-Nachrichten* wählst du Handys und Anlässe: Druck fertig, Teil entnehmbar (Bett unter 35 °C),
Pause (mit Knöpfen zum Fortsetzen und Abbrechen), Fehler, Verdacht auf Fehldruck, Spule, Wartung, automatisches Ausschalten. Fertig, Pause, Fehler
und Fehldruck kommen mit Kamerabild. Die Fertig-Nachricht nennt den Verbrauch, die Angabe des Slicers und den Rest auf der Spule;
bei mehr als 10 % Abweichung kommt ein Hinweis dazu.

### Schichtanzeige mit OrcaSlicer

Viele Klipper-Firmwares bekommen die Schichtzahl nur, wenn der Slicer sie meldet. Fehlt sie, rechnet die Integration sie
selbst aus: Sie liest Schichthöhe und Schichtzahl am Druckbeginn aus der Druckdatei und fragt alle 10 Sekunden die Höhe der
Düse ab. Auch das Vorschaubild holt sie aus der Datei. Beides gibt es als Entitäten *Schicht aus der Druckdatei* und
*Vorschau des Drucks*. Du musst dafür nichts einstellen.

Bei variabler Schichthöhe und bei Objekten, die nacheinander gedruckt werden, zeigt die Karte nur die Höhe. Hier hilft
OrcaSlicer unter *Druckereinstellungen → Machine G-code*:

- Ende des Start-G-Codes: `SET_PRINT_STATS_INFO TOTAL_LAYER=[total_layer_count]`
- Layer change G-code: `SET_PRINT_STATS_INFO CURRENT_LAYER={layer_num + 1}`

## Releases

Neue Versionen entstehen automatisch: `version` in `manifest.json` und `CARD_VERSION` in der Karte erhöhen, per Pull Request mergen, der Workflow *Release* legt das GitHub-Release `vX.Y.Z` an. HACS meldet es dann als Update.
Die App *Print Watch* hat eine eigene Version in `print_watch/config.yaml`. Home Assistant meldet ein Update, sobald sie sich ändert.

## License

MIT, see [LICENSE](LICENSE). The detection model is not part of this repository; the app *Print Watch* downloads it from Obico (AGPL-3.0). Not affiliated with Klipper, Moonraker or any printer vendor.
