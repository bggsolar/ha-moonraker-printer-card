# Security policy

## Supported versions

Only the latest release is supported.

## Reporting a vulnerability

Please do **not** open a public issue. Use GitHub's private reporting instead:
*Security → Report a vulnerability* in this repository.
You will get an answer within a few days.

## Design notes

- The card is a single JavaScript file without dependencies and loads nothing from external hosts.
- The card only talks to Home Assistant, through the frontend's own connection.
- The integration works through the Home Assistant integrations of the printer, Spoolman and the label printer. It makes
  four kinds of direct, local connections itself: it reads the beginning and the end of a print file and, during a print, the
  height of the nozzle from Moonraker, it reads label designs and spool data from Spoolman if a design from there is selected, it sends camera pictures
  to the app *Print Watch* if the spaghetti detection is switched on (only to the host name that follows from the slug the
  Supervisor reports), and it tells the local
  Bluetooth service (BlueZ, over D-Bus) to use Low Energy for the label printer while a label is printed.
- The integration itself contacts no other hosts. Push notifications are sent through the Home Assistant app.
- The app *Print Watch* publishes no port, so it can only be reached inside Home Assistant, and every request needs a random
  token that it hands to the integration through the Supervisor. It never fetches addresses, it only reads the picture in the
  request. The server runs without root rights. The telemetry of its library ONNX Runtime is switched off. The image is
  built from pinned versions with checksums, including the model.
- All text that comes from entity states (file names, friendly names) is HTML-escaped before rendering.
- The repository contains no secrets, tokens or personal data.
