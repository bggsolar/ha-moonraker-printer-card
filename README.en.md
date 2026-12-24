<img src="custom_components/moonraker_printer_card/brand/icon.png" width="96" align="right" alt="">

# Moonraker Printer Card

[Deutsch](README.md) | **English**

A Lovelace card for Klipper printers that are connected to Home Assistant through the
[Moonraker integration](https://github.com/marcolivierarsenault/moonraker-home-assistant).
In the visual editor you only pick the printer device, the card finds all entities by itself.

<img src="docs/preview.png" width="420" alt="Preview of the card during a print">

Made for an Elegoo Neptune 4 Pro, but it works with every printer the Moonraker integration creates.

## Thanks

Many features are modelled on the [Snapmaker U1 Card](https://github.com/Ironoxx/ha-snapmaker-u1-card) by
[Ironoxx](https://github.com/Ironoxx), for example the tabs, the lock while printing and the maintenance planner.
Thank you! If you have a Snapmaker U1, that is the card to use, and both cards work together on the spools.

Thanks also to the projects this card builds on: the
[Moonraker integration](https://github.com/marcolivierarsenault/moonraker-home-assistant),
[Spoolman](https://github.com/Donkie/Spoolman) and the
[Spoolman integration](https://github.com/Disane87/spoolman-homeassistant).

## Features

- Status, light switch (`output_pin …light…`) and filament sensor in the header
- Four tabs: overview, control, files, system (or everything in one list with `layout: list`)
- Files on the printer with duration, weight and material; a print only starts once you tick “The print bed is clear”,
  with a current camera picture and a warning about the wrong material or too little filament.
  If an older Moonraker does not know the slicer (e.g. OrcaSlicer on the Neptune 4), the integration reads the values from the print file
- Preheat buttons, cool down, temperatures of the last hour, G-code line
- System values, firmware restart, shutdown
- Smart plug (optional): switch on and wait, start a print while the printer is off, switch off after a print or when idle
- Spaghetti detection (optional): checks the camera picture during a print locally, without a cloud, and reports failed prints with a picture and a pause button
- Live camera or snapshots, **can be rotated (0/90/180/270°) and mirrored** without card-mod; during a print, progress, layer, time left, finish time and spool lie on the picture
- Running print: thumbnail, progress bar, file, layer *x / y*
  (or Z height if the slicer gives no layer information), time left, finish time,
  elapsed time, filament used, speed
- Pause / resume / cancel (with confirmation)
- All heaters with actual value, target and power; target with −/+ in steps of 5 °C,
  tapping opens the exact control. Several bed zones (e.g. `heater_bed1`) and extruders are detected.
- Part fan, speed factor, home, emergency stop (with confirmation)
- Loaded spool from [Spoolman](https://github.com/Donkie/Spoolman) with colour and remaining weight, tapping opens the selection
- Load and unload spools with their QR label, also for the Snapmaker U1
- Print spool labels: a card with search and multiple selection, plus a button on every spool of the Spoolman integration
- Lock while printing: temperatures, fan and speed only after tapping the lock, home not at all.
  Pause, cancel and emergency stop always work (cancel and emergency stop with confirmation).
- Maintenance planner by print hours and months, with due items and *Done*
- Statistics: number of prints, total print time, filament, longest print
- German and English, follows the Home Assistant theme (light/dark)

## Installation

You need the [Moonraker integration](https://github.com/marcolivierarsenault/moonraker-home-assistant) and,
to book filament, the [Spoolman integration](https://github.com/Disane87/spoolman-homeassistant).
Printing labels also needs [hass-marklife](https://github.com/eigger/hass-marklife) with a Marklife printer.
Tested with Home Assistant 2026.2.

1. HACS → ⋮ → *Custom repositories* → `https://github.com/bggsolar/ha-moonraker-printer-card`, type **Integration**.
2. Download *Moonraker Printer Card* and restart Home Assistant.
3. *Settings → Devices & services → Add integration → Moonraker Printer Card*, then choose printer, camera and
   phones. This also adds the card as a dashboard resource.

Without HACS: copy `custom_components/moonraker_printer_card` to `/config/custom_components/`, restart Home Assistant
and continue with step 3.

### After an update

Restart Home Assistant, preferably not during a print. Browser and app often keep the old card in their cache: reload
the browser with Ctrl + F5, close the app completely and open it again. A typical sign is the message
*Custom element doesn't exist* for a card that is new in the update, or fields under *Configure* that are empty or called
`power_switch` instead of “Smart plug of the printer”.

### Coming from 0.4.0 or older

Up to 0.4.0 the repository was a *Dashboard* element in HACS. HACS cannot change the type:

1. Remove *Moonraker Printer Card* in HACS and delete the entry under *Custom repositories*.
2. Install as above, with type **Integration**. The card on your dashboard keeps its settings.
3. **After that** delete the old packages `neptune_spoolman.yaml`, `neptune_wartung.yaml` and `neptune_meldungen.yaml`
   from `/config/packages/` and restart Home Assistant.

While the old packages are active, the integration only copies their values (spool, booked usage, maintenance,
intervals) and books nothing itself. A repair notice under *Settings* tells you so.
`spool_entity` and `maintenance_entity` in the card are no longer needed and are ignored.

## Configuration

Add a card → *Moonraker Printer Card* and pick the printer. Or in YAML:

```yaml
type: custom:moonraker-printer-card
device_id: 0123456789abcdef   # printer device of the Moonraker integration
camera_rotation: 180
```

Ready-made cards to copy are in [docs/examples.en.md](docs/examples.en.md).

| Option | Default | Description |
|---|---|---|
| `device_id` | – | Moonraker device (can be picked in the editor) |
| `prefix` | – | Alternative: entity prefix, e.g. `my_printer` |
| `name` | device name | Heading |
| `camera` | automatic | Use this camera entity (recommended if the printer has several) |
| `camera_rotation` | `0` | `0`, `90`, `180` or `270` |
| `camera_mirror` | `false` | Mirror the picture horizontally |
| `camera_live` | `true` | Live video instead of snapshots. If the camera has no stream, the card switches to snapshots by itself. |
| `camera_overlay` | `true` | During a print, state, file, preview, progress, layer, time left, finish time and spool lie on the camera picture. `false` shows them below it. |
| `camera_refresh` | `2` | Snapshot interval in seconds |
| `lock_while_printing` | `true` | Lock the controls and home while printing |
| `unlock_seconds` | `60` | How long the controls stay unlocked after the last use |
| `layout` | `tabs` | `tabs`, or `list` = everything in one list (without files, history, G-code and system) |
| `presets` | PLA 210/60, PETG 240/70 | Preheat: list of `name`, `nozzle`, `bed` (YAML only) |
| `power_entity` | – | Only a switch in the header of the card, blocked while printing. The [smart plug in the integration](#smart-plug-switch-on-wait-switch-off) is better and takes precedence |
| `show_camera` | `true` | Show the camera |
| `show_temperatures` | `true` | Show temperatures |
| `show_controls` | `true` | Show fan, speed, home, emergency stop |
| `show_stats` | `true` | Show statistics |

### Booking filament in Spoolman

The integration adds the selection *Spool* to the printer, with all spools from Spoolman. The usage is booked on the
selected spool when a print ends or is cancelled, and when the spool is changed during a pause. If Spoolman cannot be
reached, it is booked later.

Against wrong bookings: when the filament is removed, the selection changes to "- none -". After filament was inserted,
you are asked for the spool. If the material in the file name does not match the selected spool, you are asked and
nothing is booked before you answer. If the spool has too little filament for the print, you get a warning.

### Loading and unloading spools with the QR label

*Scan spool* opens the scanner of the Home Assistant app. It reads the labels made by Spoolman
(address `…/spool/show/5` or `web+spoolman:s-5`). Then you can load the spool, unload it from the printer, set its
location or archive it as empty. It asks first if the place is taken or a print is running.
In a browser on a PC you pick the spool from a list instead.

In the printer card the button is next to the spool. The target is already clear there: the dialog only offers this
printer. If the spool is still in another printer, the dialog names the place, for example the head of the U1, and
unloads it there.

For other dashboards there is a small card with all places. It also knows the four heads of a Snapmaker U1 if the
[U1 card](https://github.com/Ironoxx/ha-snapmaker-u1-card) is set up with Spoolman. The QR button in a row scans for
that place, with the large button you choose the place after the scan:

```yaml
type: custom:moonraker-spool-scan-card
title: Spools   # optional
```

Location and archiving need the Spoolman integration. Cards have no official access to the scanner of the app. If an
update changes that, the list still works.

### Printing spool labels

Labels are printed on a Marklife label printer, for example a P15, with the integration
[hass-marklife](https://github.com/eigger/hass-marklife). To set it up:

1. Add the printer in hass-marklife and load labels of 50 × 15 mm.
2. Open *Settings → Devices & services → Moonraker Printer Card → Configure → Label printing*. A single printer and the
   address of Spoolman are already filled in, so just save. With several 3D printers, one of them is enough.

The label shows the QR code, number and material, filament name, and vendor with the day of the first use.
If the spool has a text field with the key `anbruch` in Spoolman, its content is printed instead of that day.

Then there are three ways:

- The *Spool Label Card*: search, sort by newest or number, tick several spools, print. “Without label” selects all
  whose label has not been printed with these buttons yet. After an error it stops and the rest stays selected.
  The page has to stay open meanwhile. “Mark as printed” ticks labels off without printing, for example if the printer
  did not confirm a good label. If all selected spools are marked already, the button removes the marks. For automations
  there is the action `moonraker_printer_card.mark_label`.
- The button *Print label #5* on the device page of every spool in the
  [Spoolman integration](https://github.com/Disane87/spoolman-homeassistant). New spools get it automatically.
- *Print label* in the dialog after scanning or choosing a spool.

```yaml
type: custom:moonraker-spool-label-card
title: Spool labels   # optional
```

<img src="docs/spool-label-card.en.png" width="320" alt="Card with search, layout selection and ticked spools">

**Connection.** Printers such as the P15 offer classic Bluetooth and Bluetooth Low Energy under the same address. With a
Bluetooth adapter directly on Home Assistant, the integration chooses Low Energy before every print; otherwise connecting
often fails with `BREDR.ProfileUnavailable`. If prints have stripes or break off, a shorter distance usually helps.

**Layout from Spoolman (optional).** The built-in label is the default. If you have designed spool labels in the label
designer of Spoolman, the card shows a *Layout* field with all designs and their size. The choice applies to all print
buttons and is also available as the entity *Label layout* on the label printer. Editing is done in Spoolman only; every
print reads the saved design again. New designs appear within a minute.

- The size of the design has to match the labels in the printer (P15: 15 mm high at most).
- Text that is too long shrinks instead of being cut; it only wraps if the design leaves room below.
- The QR code gets dots of equal size, if necessary with less error correction, and the logo in its centre is left out.
- Dates include the year. Colours become black or white.

For other printers, choose a script on the same page. It receives the spool number as `spool_id`
(or `spule`, which is the same) and takes precedence. There is an example in
[docs/examples.en.md](docs/examples.en.md#your-own-script-for-printing-labels). If the script ends with `stop`, the label
still counts as printed; only errors of an action are reported.

### Several printers: each spool in only one place

Every printer books its own usage. A spool that is assigned twice would be charged for both prints. So with every
selection the integration checks all its other printers and the heads of a Snapmaker U1. This applies to the scan, the
selection *Spool*, buttons in notifications and automations:

| The spool is … | What happens |
|---|---|
| not assigned anywhere | it is loaded |
| on another printer that is not printing | it is unloaded there and loaded here, with a notice in Home Assistant (a scan asks first) |
| on another printer that is printing | refused until the print has ended |
| chosen by hand in the U1 card while loaded here | it is unloaded here, with a notice |
| assigned twice, for example because a print is running here or the U1 card assigned it by colour | only reported in Home Assistant and as a notification; please unload it from one of the places |

There is nothing to set up. The check covers all printers set up in this integration and every Snapmaker U1 whose
U1 card is connected to Spoolman. It does not know other printers, and the U1 card itself does not know the others.

### Maintenance planner

The sensor *Maintenance* counts print hours and months since the last maintenance (build plate, nozzle, axes, Z lead
screws, belts). Change the intervals by tapping an item in the card or under *Configure* of the integration.
0 = off. The initial values are guide values.

For automations and buttons of your own there are the actions `moonraker_printer_card.maintenance_done` (item is done) and
`moonraker_printer_card.set_maintenance_interval` (change an interval). There is an example in
[docs/examples.en.md](docs/examples.en.md#marking-maintenance-as-done-with-a-button).

### Smart plug: switch on, wait, switch off

If the printer is connected to a smart plug, select it under *Configure → Smart plug and switching off*. Without a smart
plug nothing changes, and even with one the printer only goes off by itself once you turn that on.

<img src="docs/power.en.png" width="640" alt="Card with the printer off and after a print">

- **Switch on and wait:** The card shows that the printer is starting and tells you if it is not ready after 5 minutes.
- **Print while the printer is off:** The *Files* tab keeps the last list with up to 40 files. After the question, the
  integration switches on, waits and starts the print. Until then you can cancel it in the card.
- **Switch off after a print:** a switch in the card. After a finished or cancelled print the integration waits at least
  5 minutes and until nozzle and bed are below 50 °C (both can be changed). If the room is too warm for that, it is enough
  that the temperature has not dropped for 30 minutes. A new print or *Keep on* cancels it, a heater that is on holds it.
  After an error the printer stays on.
- **Switch off when idle:** after a time without printing or heating that you choose, 0 = off. 5 minutes before, you get a
  notification with the button *Keep on*.

Before switching off, the filament is booked and the system of the printer is shut down (can be turned off). It never
switches off during a print, even if the printer does not answer at that moment. If it got stuck in the middle of a print,
use the action *Switch printer off* with *Force*. All this applies to the card and the switch *Power* of the printer. Switching
the smart plug itself bypasses the checks.

| Action | Effect |
|---|---|
| `moonraker_printer_card.power_on` | switch on; with `wait` only continue once the printer is ready |
| `moonraker_printer_card.start_print` | print a file, switch on first if necessary |
| `moonraker_printer_card.cancel_start` | do not start the waiting print after all |
| `moonraker_printer_card.keep_on` | do not switch off by itself this time |
| `moonraker_printer_card.power_off` | shut down and switch off |

There is an example in [docs/examples.en.md](docs/examples.en.md#switching-the-printer-on-in-the-morning).

### Spaghetti detection

During a print the integration checks the camera picture every 10 seconds. If the print looks failed, the card shows a warning
and you get a notification with a picture and the buttons *Pause* and *Everything is fine*. **It only pauses by itself if you
switch that on.**
The pictures stay on your Home Assistant.

<img src="docs/spaghetti.en.png" width="640" alt="Card with a suspected failure and card with active detection">

The model runs in the app **Print Watch** from this repository. It needs Home Assistant OS on a 64-bit device, about 800 MB
of disk space and about 400 MB of memory during a print, otherwise less than 50 MB.

1. [Add this repository to the app store](https://my.home-assistant.io/redirect/supervisor_add_addon_repository/?repository_url=https%3A%2F%2Fgithub.com%2Fbggsolar%2Fha-moonraker-printer-card).
   By hand: *Settings → Apps → App store → ⋮ → Repositories*, enter `https://github.com/bggsolar/ha-moonraker-printer-card`.
2. Install and start *Print Watch*. The app is built on your device, which takes a few minutes.
   There is nothing to set, it connects to the integration by itself.
3. Switch on *Configure → Spaghetti detection* of the printer and select the camera.

After that you can also change detection and sensitivity in the card under *System*, even in the middle of a print. It also
shows the current suspicion in percent; the message comes at 100 %. During a print the overview tells whether the detection
is running. This is how it works:

- The first 5 minutes of a print are not checked, purge line and heating up would disturb it.
- It only reports when several pictures in a row are suspicious, after about 40 seconds at the earliest.
- The message is critical and also arrives in Do Not Disturb. With the switch *Critical message with sound* (off by default) it
  makes a sound even if the iPhone is muted, without it the message is silent on the iPhone. The Home Assistant app must be
  allowed to send critical alerts in the iOS settings.
- *Pause automatically on suspicion* (off by default) pauses the print once at the first suspicion. If you resume it, the same
  print is not paused again. Switch it on only after several prints without a false alarm: a pause can leave a mark on the
  part, and Klipper may switch the heaters off after a long pause.
- *Everything is fine* switches the detection off for the current print; it is back for the next one.
- How many failures it finds depends on camera and light. It often misses parts that came loose without stray filament,
  clogged nozzles and layer shifts. **It replaces neither supervision nor a smoke detector.** It does not check whether the bed is clear.

For automations there is the sensor *Print looks failed* of the printer and the action
`moonraker_printer_card.ignore_warning`.

### Notifications

Under *Configure → Camera and notifications* you choose phones and events: print finished, part can be removed (bed below 35 °C), pause (with
buttons to resume and cancel), error, print looks failed, spool, maintenance, automatic switching off. Finished, pause, error and failed print come with a camera picture. The
finished message gives the filament used, what the slicer said and what is left on the spool; with a difference of
more than 10 % it adds a hint.

### Layers with OrcaSlicer

Many Klipper firmwares only know the layer if the slicer reports it. If it is missing, the integration works it out: at the
start of a print it reads the layer height and the number of layers from the print file, and every 10 seconds it asks for the
height of the nozzle. It also takes the preview from the file. Both are available as the entities *Layer from the print file*
and *Print preview*. There is nothing to set up.

With variable layer heights, and with objects printed one after the other, the card only shows the height. OrcaSlicer can
help here under *Printer settings → Machine G-code*:

- End of the start G-code: `SET_PRINT_STATS_INFO TOTAL_LAYER=[total_layer_count]`
- Layer change G-code: `SET_PRINT_STATS_INFO CURRENT_LAYER={layer_num + 1}`

## Releases

New versions are created automatically: raise `version` in `manifest.json` and `CARD_VERSION` in the card, merge by
pull request, and the workflow *Release* creates the GitHub release `vX.Y.Z`. HACS then offers the update.

## License

MIT, see [LICENSE](LICENSE). The detection model is not part of this repository; the app *Print Watch* downloads it from Obico (AGPL-3.0). Not affiliated with Klipper, Moonraker or any printer vendor.
