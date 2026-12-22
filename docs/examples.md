# Beispielkarten

Zum Kopieren: im Dashboard *Bearbeiten → Karte hinzufügen → Manuell* (ganz unten in der Liste) und den Block einfügen.
Alle Optionen der Druckerkarte stehen in der [README](../README.md#konfiguration).

Ersetze `mein_drucker` durch das Präfix deines Druckers. Das ist der Teil vor `_current_print_state`
im Namen des Sensors, zum Beispiel `mein_drucker` bei `sensor.mein_drucker_current_print_state`. Im visuellen
Editor wählst du stattdessen das Gerät.

*English: copy a block into a manual card and replace `mein_drucker` with the prefix of your printer,
the part before `_current_print_state` in the sensor name.*

## Druckerkarte, einfachste Form

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
```

## Druckerkarte mit gedrehter Kamera, Vorheizen und Steckdose

```yaml
type: custom:moonraker-printer-card
prefix: mein_drucker
name: Neptune 4 Pro
camera: camera.mein_drucker_webcam
camera_rotation: 180
power_entity: switch.steckdose_drucker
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
