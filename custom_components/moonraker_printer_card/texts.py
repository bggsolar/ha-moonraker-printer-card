"""Texts for notifications, the spool list and the maintenance items."""

from __future__ import annotations

import contextlib

from homeassistant.core import HomeAssistant
from homeassistant.helpers import translation

TEXTS = {
    "de": {
        "none": "- keine -",
        "plate": "Druckplatte reinigen",
        "nozzle": "Düse reinigen und prüfen",
        "axes": "X/Y-Achsen reinigen und fetten",
        "z_screws": "Z-Spindeln reinigen und fetten",
        "belts": "Riemenspannung prüfen",
        "done": "{name}: Druck fertig",
        "used": "Verbraucht: {used}, laut Slicer {planned}.",
        "used_only": "Verbraucht: {used}.",
        "used_differs": "Abweichung {percent} %, bitte Filament und Spule prüfen.",
        "left": "Rest auf Spule #{spool}: {left} g.",
        "removable": "{name}: Teil entnehmbar",
        "removable_text": "{file}: Das Bett ist unter {temp} °C.",
        "paused": "{name} pausiert",
        "error": "{name}: Fehler",
        "resume": "Fortsetzen",
        "cancel": "Abbrechen …",
        "cancel_ask": "Druck wirklich abbrechen?",
        "cancel_ask_text": "Das lässt sich nicht rückgängig machen.",
        "cancel_yes": "Ja, abbrechen",
        "maintenance": "{name}: Wartung fällig",
        "which_spool": "{name}: Welche Spule ist drin?",
        "which_spool_text": "Es wurde Filament eingelegt. Bitte die Spule wählen.",
        "no_spool": "{name}: keine Spule gewählt",
        "no_spool_text": "Der Druck läuft. Bitte die eingelegte Spule wählen, dann wird der ganze Druck richtig gebucht.",
        "wrong": "{name}: Spule passt nicht zum Druck",
        "wrong_text": "Die Datei ist für {material}, gewählt ist {spool}. Bitte die richtige Spule wählen, vorher wird nicht gebucht.",
        "material_ok": "Spule stimmt trotzdem",
        "printing": "{name} druckt",
        "printing_text": "Gebucht wird auf {spool}. Falls das nicht stimmt, jetzt die richtige Spule wählen.",
        "open": "{name}: {length} m noch nicht gebucht",
        "open_text": "Bitte die Spule wählen, mit der gedruckt wurde.",
        "open_text_material": "Bitte die Spule wählen, mit der gedruckt wurde ({material}).",
        "lost": "{name}: Verbrauch nicht gebucht",
        "lost_text": "Vom vorigen Druck wurden {length} m keiner Spule zugeordnet. Bitte in Spoolman von Hand abziehen.",
        "gone_text": "{length} m gehören zu Spule #{spool}, die es in Spoolman nicht mehr gibt.",
        "head": "Kopf",
        "moved": "Spule #{spool} umgebucht",
        "moved_text": "Sie ist jetzt auf {new} eingebucht, vorher war es {old}.",
        "twice": "Spule #{spool} ist doppelt eingebucht",
        "twice_text": "Sie ist auf {name} und auf {old} eingebucht. Bitte an einem der Plätze ausbuchen, sonst wird der Verbrauch falsch gebucht.",
        "in_use": "Spule #{spool} nicht umgebucht",
        "in_use_text": "Sie wird gerade auf {old} gedruckt. Das geht erst nach dem Druck.",
        "short": "{name}: Filament reicht nicht",
        "short_text": "Der Druck braucht {need} g, auf der Spule sind noch {left} g.",
        "keep_on": "Anlassen",
        "power_idle": "{name} wird gleich ausgeschaltet",
        "power_idle_text": "Seit {minutes} min kein Druck. Ausgeschaltet wird in {left} min.",
        "power_off": "{name} ausgeschaltet",
        "power_off_text": "Der Drucker wurde automatisch ausgeschaltet.",
        "power_off_warm": "{name} ausgeschaltet",
        "power_off_warm_text": "Das Bett hatte noch {temp} °C. Bitte vor dem Entnehmen des Teils etwas warten.",
        "power_not_off": "{name}: nicht ausgeschaltet",
        "power_not_off_text": "{error}",
        "power_no_print": "{name}: Druck nicht gestartet",
        "power_no_print_text": "{file}: {error}",
        "spaghetti": "{name}: Sieht nach Fehldruck aus",
        "spaghetti_text": "Bitte das Kamerabild ansehen. Der Druck läuft weiter, bis du ihn pausierst.",
        "spaghetti_paused": "Der Druck wird pausiert. Bitte das Kamerabild ansehen und dann fortsetzen oder abbrechen.",
        "pause": "Pausieren",
        "ignore": "Alles in Ordnung",
    },
    "en": {
        "none": "- none -",
        "plate": "Clean the build plate",
        "nozzle": "Clean and check the nozzle",
        "axes": "Clean and grease the X/Y axes",
        "z_screws": "Clean and grease the Z lead screws",
        "belts": "Check the belt tension",
        "done": "{name}: print finished",
        "used": "Used: {used}, slicer said {planned}.",
        "used_only": "Used: {used}.",
        "used_differs": "Difference {percent} %, please check filament and spool.",
        "left": "Left on spool #{spool}: {left} g.",
        "removable": "{name}: part can be removed",
        "removable_text": "{file}: the bed is below {temp} °C.",
        "paused": "{name} paused",
        "error": "{name}: error",
        "resume": "Resume",
        "cancel": "Cancel …",
        "cancel_ask": "Really cancel the print?",
        "cancel_ask_text": "This cannot be undone.",
        "cancel_yes": "Yes, cancel",
        "maintenance": "{name}: maintenance due",
        "which_spool": "{name}: which spool is loaded?",
        "which_spool_text": "Filament was inserted. Please select the spool.",
        "no_spool": "{name}: no spool selected",
        "no_spool_text": "The print is running. Select the loaded spool and the whole print is booked correctly.",
        "wrong": "{name}: spool does not match the print",
        "wrong_text": "The file is for {material}, selected is {spool}. Please select the right spool, nothing is booked before that.",
        "material_ok": "The spool is right anyway",
        "printing": "{name} is printing",
        "printing_text": "Booked on {spool}. If that is wrong, select the right spool now.",
        "open": "{name}: {length} m not booked yet",
        "open_text": "Please select the spool that was used.",
        "open_text_material": "Please select the spool that was used ({material}).",
        "lost": "{name}: usage not booked",
        "lost_text": "{length} m of the previous print were not assigned to a spool. Please subtract them in Spoolman by hand.",
        "gone_text": "{length} m belong to spool #{spool}, which no longer exists in Spoolman.",
        "head": "head",
        "moved": "Spool #{spool} moved",
        "moved_text": "It is now assigned to {new}, before it was {old}.",
        "twice": "Spool #{spool} is assigned twice",
        "twice_text": "It is assigned to {name} and to {old}. Please unload it from one of them, otherwise the usage is booked wrongly.",
        "in_use": "Spool #{spool} not moved",
        "in_use_text": "It is being printed on {old}. Possible once the print has ended.",
        "short": "{name}: not enough filament",
        "short_text": "The print needs {need} g, the spool has {left} g left.",
        "keep_on": "Keep on",
        "power_idle": "{name} will be switched off soon",
        "power_idle_text": "No print for {minutes} min. It goes off in {left} min.",
        "power_off": "{name} switched off",
        "power_off_text": "The printer was switched off automatically.",
        "power_off_warm": "{name} switched off",
        "power_off_warm_text": "The bed was still at {temp} °C. Please wait a little before taking the part off.",
        "power_not_off": "{name}: not switched off",
        "power_not_off_text": "{error}",
        "power_no_print": "{name}: print not started",
        "power_no_print_text": "{file}: {error}",
        "spaghetti": "{name}: looks like a failed print",
        "spaghetti_text": "Please look at the camera picture. The print goes on until you pause it.",
        "spaghetti_paused": "The print is being paused. Please look at the camera picture, then resume or cancel.",
        "pause": "Pause",
        "ignore": "Everything is fine",
    },
}


def text(hass: HomeAssistant, key: str, **values: object) -> str:
    """Text in the language of Home Assistant, English as fallback."""
    lang = "de" if (hass.config.language or "").startswith("de") else "en"
    return TEXTS[lang][key].format(**values)


def reason(hass: HomeAssistant, err: Exception) -> str:
    """Message of an error in the language of Home Assistant; str() is always English."""
    if domain := getattr(err, "translation_domain", None):
        name = f"component.{domain}.exceptions.{err.translation_key}.message"
        known = translation.async_get_cached_translations(hass, hass.config.language, "exceptions", domain)
        if name in known:
            with contextlib.suppress(KeyError, IndexError):
                return known[name].format(**(err.translation_placeholders or {}))
    return str(err) or type(err).__name__
