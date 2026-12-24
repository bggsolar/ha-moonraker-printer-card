# Example cards

[Deutsch](examples.md) | **English**

To copy: on the dashboard *Edit → Add card → Manual* (at the very bottom of the list), then paste the block.
All options of the printer card are in the [README](../README.en.md#configuration).

Replace `my_printer` with the prefix of your printer. This is the part before `_current_print_state`
in the name of the sensor, for example `my_printer` for `sensor.my_printer_current_print_state`. In the visual
editor you pick the device instead.

## Printer card, simplest form

```yaml
type: custom:moonraker-printer-card
prefix: my_printer
```

## Printer card with rotated camera and preheating

```yaml
type: custom:moonraker-printer-card
prefix: my_printer
name: Neptune 4 Pro
camera: camera.my_printer_webcam
camera_rotation: 180
presets:
  - name: PLA
    nozzle: 210
    bed: 60
  - name: PETG
    nozzle: 240
    bed: 70
```

## Compact, without tabs

Only status, print, spool and maintenance, for example for the start page:

```yaml
type: custom:moonraker-printer-card
prefix: my_printer
layout: list
show_camera: false
show_temperatures: false
show_controls: false
show_stats: false
```

## Spools of all printers with scan button

Shows all printers of this integration and the four heads of a Snapmaker U1. The QR button in a row scans for
that place. Tapping a spool or the large button opens the dialog with all places.

```yaml
type: custom:moonraker-spool-scan-card
title: Spools
```

<img src="spool-scan-card.en.png" width="320" alt="Card with the spools of all printers"> <img src="spool-dialog.en.png" width="320" alt="Dialog after scanning a label">

## Printing spool labels

Search, tick several spools and print their labels one after the other. First choose the
label printer in the integration, see the [README](../README.en.md#printing-spool-labels).

```yaml
type: custom:moonraker-spool-label-card
title: Spool labels
```

<img src="spool-label-card.en.png" width="320" alt="Card with search and ticked spools">

## A “Filament” page with labels and printer places

Add a new view to the dashboard, open ⋮ → *Edit in YAML* there and replace the content:

```yaml
title: Filament
path: filament
icon: mdi:printer-3d-nozzle
type: sections
max_columns: 2
sections:
  - type: grid
    cards:
      - type: custom:moonraker-spool-label-card
        title: Spool labels
  - type: grid
    cards:
      - type: custom:moonraker-spool-scan-card
        title: Spools on the printers
```

## Your own script for printing labels

Only needed for other printers. A layout of your own is easier with the label designer of Spoolman, see the
[README](../README.en.md#printing-spool-labels). Example for a MarkLife P15 with the [hass-marklife](https://github.com/eigger/hass-marklife) integration and labels of
50 × 15 mm. Adjust address and device ID. Other printers work the same way as long as the script accepts `spool_id`.

```yaml
alias: Print spool label
mode: queued
fields:
  spool_id:
    name: Spool
    required: true
    selector:
      number:
        min: 1
        max: 9999
        mode: box
sequence:
  - action: marklife.print
    target:
      device_id: DEVICE_ID_OF_THE_PRINTER
    data:
      width: 400    # 50 × 15 mm, 8 dots per mm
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

## Show only while printing

```yaml
type: custom:moonraker-printer-card
prefix: my_printer
visibility:
  - condition: state
    entity: sensor.my_printer_current_print_state
    state:
      - printing
      - paused
```

## Whole view for two printers

Add it as a new view in the YAML editor of the dashboard (⋮ → *Raw configuration editor*) under `views:`:

```yaml
- title: 3D printing
  path: 3d-printing
  icon: mdi:printer-3d
  type: sections
  max_columns: 3
  sections:
    - type: grid
      cards:
        - type: custom:moonraker-printer-card
          prefix: my_printer
    - type: grid
      cards:
        - type: custom:moonraker-printer-card
          prefix: second_printer
    - type: grid
      cards:
        - type: custom:moonraker-spool-scan-card
          title: Spools
```

For a Snapmaker U1, put the
[U1 card](https://github.com/Ironoxx/ha-snapmaker-u1-card) in the place of the second printer.

## Spool and maintenance with standard cards

The integration adds the selection *Spool* and the sensor *Maintenance* to the printer. You find the exact names under
*Settings → Devices & services → Moonraker Printer Card*.

```yaml
type: entities
title: Neptune 4 Pro
entities:
  - entity: select.my_printer_spool
    name: Loaded spool
  - entity: sensor.my_printer_maintenance
    name: Due maintenance
```

## Marking maintenance as done with a button

You find the id of the entry under *Developer tools → Actions*: choose the action *Maintenance done*, pick the printer
and switch to YAML mode.

```yaml
type: button
name: Build plate cleaned
icon: mdi:spray-bottle
tap_action:
  action: perform-action
  perform_action: moonraker_printer_card.maintenance_done
  data:
    config_entry_id: ID_OF_THE_ENTRY
    item: plate   # plate, nozzle, axes, z_screws, belts
```

## Switching the printer on in the morning

An automation that switches on on weekdays, waits for the printer and preheats the bed. The smart plug has to be selected in
the integration. You find the id as for the maintenance above.

```yaml
alias: Preheat the printer in the morning
triggers:
  - trigger: time
    at: "07:30:00"
conditions:
  - condition: time
    weekday: [mon, tue, wed, thu, fri]
actions:
  - action: moonraker_printer_card.power_on
    data:
      config_entry_id: ID_OF_THE_ENTRY
      wait: true
  - action: number.set_value
    target:
      entity_id: number.my_printer_bed_target
    data:
      value: 60
```

## Pause when the print looks failed

The integration never pauses by itself. Once the [spaghetti detection](../README.en.md#spaghetti-detection) has been reliable
with your camera for many prints, an automation can do that. A false alarm then interrupts the print.

```yaml
alias: Pause a failed print
triggers:
  - trigger: state
    entity_id: binary_sensor.my_printer_print_looks_failed
    to: "on"
actions:
  - action: button.press
    target:
      entity_id: button.my_printer_pause_print
```
