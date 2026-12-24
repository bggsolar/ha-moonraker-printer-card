"""Constants of the Moonraker Printer Card integration."""

from homeassistant.const import Platform

DOMAIN = "moonraker_printer_card"
PLATFORMS = [Platform.BINARY_SENSOR, Platform.BUTTON, Platform.IMAGE, Platform.SELECT, Platform.SENSOR, Platform.SWITCH]

CARD_FILENAME = "moonraker-printer-card.js"
CARD_URL = f"/{DOMAIN}/{CARD_FILENAME}"

CONF_CAMERA = "camera"
CONF_NOTIFY = "notify"
CONF_EVENTS = "events"
CONF_LABEL_PRINTER = "label_printer"
CONF_LABEL_SCRIPT = "label_script"
CONF_LABEL_URL = "label_url"
CONF_POWER_SWITCH = "power_switch"
CONF_OFF_TEMP = "off_temperature"
CONF_OFF_DELAY = "off_delay"
CONF_IDLE_OFF = "idle_off"
CONF_SHUTDOWN = "shutdown"
CONF_WATCH = "watch"
CONF_SENSITIVITY = "sensitivity"
CONF_WATCH_CRITICAL = "watch_critical"
CONF_WATCH_PAUSE = "watch_pause"

# Changing these does not set up the printer again
LIVE_OPTIONS = (CONF_WATCH, CONF_SENSITIVITY, CONF_WATCH_CRITICAL, CONF_WATCH_PAUSE, CONF_EVENTS)

DEFAULT_OFF_TEMP = 50  # nozzle and bed, in degrees
DEFAULT_OFF_DELAY = 5  # minutes
DEFAULT_SENSITIVITY = "normal"
# Average sum of confidences from which a print counts as failed
SENSITIVITIES = {"low": 0.65, "normal": 0.4, "high": 0.25}

EVENT_DONE = "done"
EVENT_REMOVABLE = "removable"
EVENT_PAUSED = "paused"
EVENT_ERROR = "error"
EVENT_SPOOL = "spool"
EVENT_MAINTENANCE = "maintenance"
EVENT_POWER = "power"
EVENT_SPAGHETTI = "spaghetti"
EVENTS = [
    EVENT_DONE,
    EVENT_REMOVABLE,
    EVENT_PAUSED,
    EVENT_ERROR,
    EVENT_SPAGHETTI,
    EVENT_SPOOL,
    EVENT_MAINTENANCE,
    EVENT_POWER,
]

SERVICE_MAINTENANCE_DONE = "maintenance_done"
SERVICE_SET_INTERVAL = "set_maintenance_interval"
SERVICE_MARK_LABEL = "mark_label"
SERVICE_POWER_ON = "power_on"
SERVICE_POWER_OFF = "power_off"
SERVICE_START_PRINT = "start_print"
SERVICE_CANCEL_START = "cancel_start"
SERVICE_KEEP_ON = "keep_on"
SERVICE_IGNORE_WARNING = "ignore_warning"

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
