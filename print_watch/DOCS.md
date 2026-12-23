# Print Watch

Looks for failed prints (spaghetti) in the camera pictures that the integration
[Moonraker Printer Card](https://github.com/bggsolar/ha-moonraker-printer-card) sends during a print. Everything is calculated
on your device, no picture leaves it.

*Deutsch: [Anleitung im README](https://github.com/bggsolar/ha-moonraker-printer-card#spaghetti-erkennung)*

## Setup

1. Start the app. There is nothing to set; it tells the integration its address and token by itself.
2. *Settings → Devices & services → Moonraker Printer Card → Configure → Spaghetti detection*: switch it on, select the camera.

## Good to know

- The app does not use any port of your network and does not contact any server.
- The model is only in memory while a print is being checked (about 400 MB) and is removed two minutes later.
- The log tells when the model is loaded and unloaded. The integration sends no pictures outside of prints.
- The model comes from [Obico](https://github.com/TheSpaghettiDetective/obico-server) (AGPL-3.0) and is downloaded from there
  when the app is installed.
