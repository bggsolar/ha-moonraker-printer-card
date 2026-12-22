# Moonraker Printer Card

**Deutsch** | [English](#english)

Eine Lovelace-Karte für Klipper-Drucker, die über die
[Moonraker-Integration](https://github.com/marcolivierarsenault/moonraker-home-assistant)
in Home Assistant eingebunden sind. Im visuellen Editor wählst du nur das
Drucker-Gerät aus, die Karte findet alle Entitäten selbst.

<img src="docs/preview.png" width="420" alt="Vorschau der Karte während eines Drucks">

Entstanden für einen Elegoo Neptune 4 Pro, funktioniert aber mit jedem Drucker,
den die Moonraker-Integration anlegt.

## Funktionen

- Status, Lichtschalter (`output_pin …light…`) und Filamentsensor im Kopf
- Vier Reiter: Übersicht, Steuerung, Dateien, System (oder alles untereinander mit `layout: list`)
- Dateien auf dem Drucker mit Dauer, Gewicht und Material; Druckstart nach Rückfrage, mit Warnung bei falschem Material oder zu wenig Filament
- Vorheizen per Knopf, Abkühlen, Temperaturverlauf der letzten Stunde, G-Code-Zeile
- Systemwerte, Firmware-Neustart, Herunterfahren, optional Netzschalter
- Kamera live oder als Standbild, **drehbar (0/90/180/270°) und spiegelbar**, ohne card-mod
- Laufender Druck: Vorschaubild, Fortschrittsbalken, Datei, Schicht *x / y*
  (oder Z-Höhe, wenn der Slicer keine Schichtinfo liefert), Restzeit, Fertig-um-Uhrzeit,
  Laufzeit, Filamentverbrauch, Geschwindigkeit
- Pause / Fortsetzen / Abbrechen (mit Rückfrage)
- Alle Heizungen mit Ist-, Sollwert und Leistung; Sollwert per −/+ in 5-°C-Schritten,
  Antippen öffnet den genauen Regler. Mehrere Bettzonen (z. B. `heater_bed1`) und Extruder werden erkannt.
- Bauteillüfter, Geschwindigkeitsfaktor, Home, Not-Aus (mit Rückfrage)
- Optional: eingelegte Spule aus [Spoolman](https://github.com/Donkie/Spoolman) mit Farbe und Restgewicht, Antippen öffnet die Auswahl
- Sperre während des Drucks: Temperaturen, Lüfter und Geschwindigkeit erst nach Antippen des Schlosses, Home gar nicht.
  Pause, Abbrechen und Not-Aus bleiben immer bedienbar (mit Rückfrage bei Abbrechen und Not-Aus).
- Optional: Wartungsplaner nach Druckstunden, mit Fälligkeit und „Erledigt“
- Statistik: Anzahl Drucke, Gesamtdruckzeit, Filament, längster Druck
- Deutsch und Englisch, folgt dem HA-Theme (hell/dunkel)

## Installation

### HACS (benutzerdefiniertes Repository)

1. HACS → ⋮ → *Benutzerdefinierte Repositories* → `https://github.com/bggsolar/ha-moonraker-printer-card`, Typ **Dashboard**.
2. *Moonraker Printer Card* herunterladen und den Browser neu laden.

### Manuell

`moonraker-printer-card.js` nach `/config/www/` kopieren und unter
*Einstellungen → Dashboards → ⋮ → Ressourcen* als `/local/moonraker-printer-card.js`
(Typ *JavaScript-Modul*) hinzufügen.

## Konfiguration

Karte hinzufügen → *Moonraker Printer Card* und den Drucker auswählen. Oder in YAML:

```yaml
type: custom:moonraker-printer-card
device_id: 0123456789abcdef   # Drucker-Gerät aus der Moonraker-Integration
camera_rotation: 180
```

| Option | Standard | Beschreibung |
|---|---|---|
| `device_id` | – | Moonraker-Gerät (im Editor auswählbar) |
| `prefix` | – | Alternativ: Entitäts-Präfix, z. B. `hobbyraum_neptune_4_pro` |
| `name` | Gerätename | Überschrift |
| `camera` | automatisch | Kamera-Entität fest vorgeben (empfohlen, wenn der Drucker mehrere Kamera-Entitäten hat) |
| `camera_rotation` | `0` | `0`, `90`, `180` oder `270` |
| `camera_mirror` | `false` | Bild horizontal spiegeln |
| `camera_live` | `true` | Live-Video statt Standbilder. Liefert die Kamera keinen Stream, schaltet die Karte automatisch auf Standbilder um. |
| `camera_refresh` | `2` | Standbild-Intervall in Sekunden |
| `spool_entity` | – | Auswahlliste (`input_select`) mit der eingelegten Spule, siehe [Spoolman](#filamentverbrauch-in-spoolman-buchen) |
| `maintenance_entity` | – | Sensor mit Wartungspunkten, siehe [Wartung](#wartungsplaner) |
| `lock_while_printing` | `true` | Regler und Home während des Drucks sperren |
| `unlock_seconds` | `60` | So lange bleiben die Regler nach der letzten Bedienung entsperrt |
| `layout` | `tabs` | `tabs` = Reiter, `list` = alles untereinander (ohne Dateien, Verlauf, G-Code und System) |
| `presets` | PLA 210/60, PETG 240/70 | Vorheizen: Liste aus `name`, `nozzle`, `bed` (nur in YAML) |
| `power_entity` | – | Schaltbare Steckdose; Ausschalten ist während des Drucks gesperrt |
| `show_camera` | `true` | Kamera anzeigen |
| `show_temperatures` | `true` | Temperaturen anzeigen |
| `show_controls` | `true` | Lüfter, Geschwindigkeit, Home, Not-Aus anzeigen |
| `show_stats` | `true` | Statistik anzeigen |

### Filamentverbrauch in Spoolman buchen

[`examples/spoolman_package.yaml`](examples/spoolman_package.yaml) ist ein fertiges
Home-Assistant-Paket. Es füllt eine Auswahlliste mit den Spulen aus Spoolman und bucht den
Verbrauch des Drucks auf die gewählte Spule: bei Druckende, Abbruch und Spulenwechsel in der
Pause. Ist Spoolman nicht erreichbar, wird später nachgebucht.

Gegen Fehlbuchungen: Wird das Filament entnommen, springt die Auswahl auf „- keine -“. Nach dem
Einlegen fragt das Paket per Push nach der Spule. Passt das Material im Dateinamen nicht zur
gewählten Spule, wird nachgefragt und erst nach der Antwort gebucht.

1. Voraussetzung: Integrationen *Moonraker* und [*Spoolman*](https://github.com/Disane87/spoolman-homeassistant) (HACS).
2. Datei als `/config/packages/neptune_spoolman.yaml` ablegen, bei anderem Drucker das Präfix
   `hobbyraum_neptune_4_pro` ersetzen, Home Assistant neu starten. Pakete müssen aktiv sein
   (`homeassistant: packages: !include_dir_named packages`).
   Für Push-Nachrichten `notify.mobile_app_mein_handy` durch das eigene Gerät ersetzen.
3. In der Karte `spool_entity: input_select.neptune_spule` eintragen.

### Wartungsplaner

[`examples/maintenance_package.yaml`](examples/maintenance_package.yaml) zählt die Druckstunden seit der
letzten Wartung (Druckplatte, Düse, Achsen, Z-Spindeln, Riemen) und die Monate. Datei als
`/config/packages/neptune_wartung.yaml` ablegen, HA neu starten und
`maintenance_entity: sensor.neptune_wartung` eintragen. Druckstunden und Monate änderst du durch
Antippen des Wartungspunkts in der Karte.

### Push-Nachrichten

[`examples/notifications_package.yaml`](examples/notifications_package.yaml) meldet fertige, pausierte und
fehlgeschlagene Drucke mit Kamerabild, ein abgekühltes Bett und zu wenig Filament auf der Spule. Bei
Pause gibt es Knöpfe zum Fortsetzen und Abbrechen.

### Schichtanzeige mit OrcaSlicer

Viele Klipper-Firmwares bekommen die Schichtzahl nur, wenn der Slicer sie meldet.
In OrcaSlicer unter *Druckereinstellungen → Machine G-code*:

- Ende des Start-G-Codes: `SET_PRINT_STATS_INFO TOTAL_LAYER=[total_layer_count]`
- Layer change G-code: `SET_PRINT_STATS_INFO CURRENT_LAYER={layer_num + 1}`

Ohne diese Angaben zeigt die Karte die aktuelle Z-Höhe.

---

## English

A Lovelace card for Klipper printers connected through the
[Moonraker integration](https://github.com/marcolivierarsenault/moonraker-home-assistant).
Pick the printer device in the visual editor; the card finds all entities by itself.

Features: status, lights and filament sensor; camera (live or snapshots) that can be
**rotated and mirrored without card-mod**; running job with thumbnail, progress, layer
(or Z height), time left, finish time, elapsed time, filament and speed; pause / resume /
cancel; all heaters (multiple bed zones and extruders) with target −/+; part fan,
speed factor, home, emergency stop; controls locked while printing
(tap the lock; homing stays blocked); optional maintenance planner (`maintenance_entity`); statistics; tabs with files (start a print after checks),
preheat presets, temperature history, G-code line and system values; optional loaded spool from Spoolman (`spool_entity`), with a
Home Assistant package in `examples/` that books the filament used. German and English.

Install through HACS as a custom repository of type **Dashboard**, or copy
`moonraker-printer-card.js` to `/config/www/` and add it as a resource.
Options: see the table above.

## Releases

Neue Versionen entstehen automatisch: `CARD_VERSION` in `moonraker-printer-card.js` erhöhen, per Pull Request mergen, der Workflow *Release* legt das GitHub-Release `vX.Y.Z` an. HACS meldet es dann als Update.

## License

MIT, see [LICENSE](LICENSE). Not affiliated with Klipper, Moonraker or any printer vendor.
