"""Constants of the Moonraker Printer Card integration."""

from homeassistant.const import Platform

DOMAIN = "moonraker_printer_card"
PLATFORMS = [Platform.BUTTON, Platform.SELECT, Platform.SENSOR]

CARD_FILENAME = "moonraker-printer-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILENAME}"

CONF_CAMERA = "camera"
CONF_NOTIFY = "notify"
CONF_EVENTS = "events"
CONF_LABEL_PRINTER = "label_printer"
CONF_LABEL_SCRIPT = "label_script"
CONF_LABEL_URL = "label_url"

EVENT_DONE = "done"
EVENT_REMOVABLE = "removable"
EVENT_PAUSED = "paused"
EVENT_ERROR = "error"
EVENT_SPOOL = "spool"
EVENT_MAINTENANCE = "maintenance"
EVENTS = [EVENT_DONE, EVENT_REMOVABLE, EVENT_PAUSED, EVENT_ERROR, EVENT_SPOOL, EVENT_MAINTENANCE]

SERVICE_MAINTENANCE_DONE = "maintenance_done"
SERVICE_SET_INTERVAL = "set_maintenance_interval"
SERVICE_MARK_LABEL = "mark_label"

# Maintenance items: default interval in print hours and in months (0 = off).
# Elegoo only says "monthly with frequent use" for axes and lead screws; these are guide values.
MAINTENANCE = {
    "plate": (30, 0),
    "nozzle": (100, 0),
    "axes": (100, 3),
    "z_screws": (100, 3),
    "belts": (200, 6),
}
DAYS_PER_MONTH = 30.44

# States of a print that is not over yet
ACTIVE = ("printing", "paused")

# Part can be taken off once the bed is below this temperature
BED_COLD = 35

# YAML packages of the versions before 0.5.0. While they are active the integration
# only copies their values, otherwise every print would be booked twice.
LEGACY_AUTOMATIONS = {
    "neptune_spulenliste",
    "neptune_spule_merken",
    "neptune_spule_knopf",
    "neptune_filamentsensor",
    "neptune_verbrauch_buchen",
    "neptune_wartung_start",
    "neptune_intervall_startwerte",
    "neptune_wartung_faellig",
    "neptune_meldung_status",
    "neptune_meldung_knopf",
    "neptune_meldung_rest",
}
LEGACY_ITEMS = {
    "plate": "platte",
    "nozzle": "duese",
    "axes": "achsen",
    "z_screws": "spindel",
    "belts": "riemen",
}
