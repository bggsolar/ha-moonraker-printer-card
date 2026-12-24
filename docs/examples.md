# Beispielkarten

**Deutsch** | [English](examples.en.md)

Zum Kopieren: im Dashboard *Bearbeiten → Karte hinzufügen → Manuell* (ganz unten in der Liste) und den Block einfügen.
Alle Optionen der Druckerkarte stehen in der [README](../README.md#konfiguration).

Ersetze `mein_drucker` durch das Präfix deines Druckers. Das ist der Teil vor `_current_print_state`
im Namen des Sensors, zum Beispiel `mein_drucker` bei `sensor.mein_drucker_current_print_state`. Im visuellen
Editor wählst du stattdessen das Gerät.

## Druckerkarte, einfachste Form

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
```

## Druckerkarte mit gedrehter Kamera und Vorheizen

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
name: Neptune 4 Pro
camera: camera.mein_drucker_webcam
camera_rotation: 180
presets:
  - name: PLA
    nozzle: 210
    bed: 60
  - name: PETG
    nozzle: 240
    bed: 70
```

## Kompakt, ohne Reiter

Nur Status, Druck, Spule und Wartung, zum Beispiel für die Startseite:

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
layout: list
show_camera: false
show_temperatures: false
show_controls: false
show_stats: false
```

## Spulen aller Drucker mit Scan-Knopf

Zeigt alle Drucker dieser Integration und die vier Köpfe eines Snapmaker U1. Der QR-Knopf in einer Zeile scannt
direkt für diesen Platz. Antippen einer Spule oder der große Knopf öffnet den Dialog mit allen Plätzen.

```yaml
type: custom:moonraker-spool-scan-card
title: Spulen
```

<img src="spool-scan-card.png" width="320" alt="Karte mit den Spulen aller Drucker"> <img src="spool-dialog.png" width="320" alt="Dialog nach dem Scan eines Etiketts">

## Spulenetiketten drucken

Suchen, mehrere Spulen ankreuzen und die Etiketten nacheinander drucken. Vorher in der Integration den
Etikettendrucker wählen, siehe [README](../README.md#spulenetiketten-drucken).

```yaml
type: custom:moonraker-spool-label-card
title: Spulenetiketten
```

<img src="spool-label-card.png" width="320" alt="Karte mit Suche und angekreuzten Spulen">

## Seite „Filamente“ mit Etiketten und Druckerplätzen

Neue Ansicht im Dashboard anlegen, dort ⋮ → *In YAML bearbeiten* und den Inhalt ersetzen:

```yaml
title: Filamente
path: filamente
icon: mdi:printer-3d-nozzle
type: sections
max_columns: 2
sections:
  - type: grid
    cards:
      - type: custom:moonraker-spool-label-card
        title: Spulenetiketten
  - type: grid
    cards:
      - type: custom:moonraker-spool-scan-card
        title: Spulen an den Druckern
```

## Eigenes Skript für den Etikettendruck

Nur nötig für andere Drucker. Ein eigenes Layout geht einfacher über den Label-Designer von Spoolman, siehe
[README](../README.md#spulenetiketten-drucken). Beispiel für einen MarkLife P15 mit der Integration [hass-marklife](https://github.com/eigger/hass-marklife) und Etiketten
mit 50 × 15 mm. Adresse und Geräte-ID anpassen. Andere Drucker gehen genauso, solange das Skript `spool_id` annimmt.

```yaml
alias: Spulenetikett drucken
mode: queued
fields:
  spool_id:
    name: Spule
    required: true
    selector:
      number:
        min: 1
        max: 9999
        mode: box
sequence:
  - action: marklife.print
    target:
      device_id: GERÄTE_ID_DES_DRUCKERS
    data:
      width: 400    # 50 × 15 mm, 8 Punkte je mm
      height: 120
      rotate: 90
      paper_type: gap
      density: 3
      payload: >-
        {{ [
          {'type': 'qrcode', 'data': 'http://spoolman.local:7912/spool/show/' ~ (spool_id | int),
           'x': 20, 'y': 16, 'boxsize': 3, 'border': 0, 'eclevel': 'l'},
          {'type': 'text', 'value': '#' ~ (spool_id | int), 'font': 'ppb.ttf', 'x': 118, 'y': 14, 'size': 36}
        ] }}
```

## Nur während eines Drucks anzeigen

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
visibility:
  - condition: state
    entity: sensor.mein_drucker_current_print_state
    state:
      - printing
      - paused
```

## Ganze Ansicht für zwei Drucker

Als neue Ansicht im YAML-Editor des Dashboards (⋮ → *Raw-Konfigurationseditor*) unter `views:` einfügen:

```yaml
- title: 3D-Druck
  path: 3d-druck
  icon: mdi:printer-3d
  type: sections
  max_columns: 3
  sections:
    - type: grid
      cards:
        - type: custom:moonraker-printer-card
          prefix: mein_drucker
    - type: grid
      cards:
        - type: custom:moonraker-printer-card
          prefix: zweiter_drucker
    - type: grid
      cards:
        - type: custom:moonraker-spool-scan-card
          title: Spulen
```

Für einen Snapmaker U1 steht an der Stelle des zweiten Druckers die
[U1-Karte](https://github.com/Ironoxx/ha-snapmaker-u1-card).

## Spule und Wartung mit normalen HA-Karten

Die Integration legt am Drucker die Auswahl *Spule* und den Sensor *Wartung* an. Die genauen Namen stehen unter
*Einstellungen → Geräte & Dienste → Moonraker Printer Card*.

```yaml
type: entities
title: Neptune 4 Pro
entities:
  - entity: select.mein_drucker_spule
    name: Eingelegte Spule
  - entity: sensor.mein_drucker_wartung
    name: Fällige Wartungen
```

## Wartung per Knopf als erledigt melden

Die Kennung des Eintrags findest du unter *Entwicklerwerkzeuge → Aktionen*: Aktion *Wartung erledigt* wählen, den Drucker
auswählen und in den YAML-Modus wechseln.

```yaml
type: button
name: Druckplatte gereinigt
icon: mdi:spray-bottle
tap_action:
  action: perform-action
  perform_action: moonraker_printer_card.maintenance_done
  data:
    config_entry_id: KENNUNG_DES_EINTRAGS
    item: plate   # plate, nozzle, axes, z_screws, belts
```

## Drucker morgens einschalten

Eine Automation, die werktags einschaltet, auf den Drucker wartet und das Bett vorheizt. Der Smart Plug muss in der Integration
gewählt sein. Die Kennung findest du wie bei der Wartung oben.

```yaml
alias: Drucker morgens vorheizen
triggers:
  - trigger: time
    at: "07:30:00"
conditions:
  - condition: time
    weekday: [mon, tue, wed, thu, fri]
actions:
  - action: moonraker_printer_card.power_on
    data:
      config_entry_id: KENNUNG_DES_EINTRAGS
      wait: true
  - action: number.set_value
    target:
      entity_id: number.mein_drucker_bed_target
    data:
      value: 60
```

## Bei Verdacht auf Fehldruck pausieren

Die Integration pausiert nie von selbst. Wenn die [Spaghetti-Erkennung](../README.md#spaghetti-erkennung) bei deiner Kamera über
viele Drucke zuverlässig war, kann eine Automation das übernehmen. Ein Fehlalarm unterbricht dann den Druck.

```yaml
alias: Bei Fehldruck pausieren
triggers:
  - trigger: state
    entity_id: binary_sensor.mein_drucker_verdacht_auf_fehldruck
    to: "on"
actions:
  - action: button.press
    target:
      entity_id: button.mein_drucker_pause_print
```
