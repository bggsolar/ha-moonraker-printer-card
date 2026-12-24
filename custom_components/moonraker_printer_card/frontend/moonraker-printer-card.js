/*
 * Moonraker Printer Card
 * A Lovelace card for Klipper printers that are connected through the
 * Moonraker integration (https://github.com/marcolivierarsenault/moonraker-home-assistant).
 * Pick the printer device in the editor; the card finds all entities itself.
 * MIT License
 */

const CARD_VERSION = "0.12.0";

const T = {
  de: {
    printing: "Druckt", paused: "Pausiert", complete: "Fertig", cancelled: "Abgebrochen",
    error: "Fehler", standby: "Bereit", offline: "Offline",
    light: "Licht", filament: "Filament", file: "Datei", layer: "Schicht", height: "Höhe",
    left: "Restzeit", eta: "Fertig um", tomorrow: "morgen", elapsed: "Läuft seit",
    used: "Filament", speed: "Tempo", pause: "Pause", resume: "Fortsetzen", cancel: "Abbrechen",
    confirmCancel: "Druck wirklich abbrechen?", nozzle: "Düse", bed: "Bett", bedOuter: "Bett außen",
    heater: "Heizung", partFan: "Bauteillüfter", speedFactor: "Geschwindigkeit", home: "Home",
    estop: "NOT-AUS", confirmEstop: "Not-Aus auslösen? Danach ist ein Firmware-Neustart nötig.",
    jobs: "Drucke", printTime: "Druckzeit", longest: "Längster Druck", stats: "Statistik",
    noDevice: "Bitte im Editor einen Moonraker-Drucker auswählen.",
    notFound: "Keine Moonraker-Entitäten gefunden für", haStarting: "Home Assistant startet noch. Der Drucker erscheint gleich.",
    temps: "Temperaturen", controls: "Steuerung", camOff: "Kamera nicht erreichbar",
    edDevice: "Drucker (Moonraker-Gerät)", edPrefix: "oder Entitäts-Präfix (z. B. mein_drucker)",
    edName: "Name", edCamera: "Kamera", edRotate: "Kamera drehen", edFlip: "Kamera spiegeln",
    edShowCam: "Kamera anzeigen", edShowStats: "Statistik anzeigen", edShowControls: "Steuerung anzeigen",
    edShowTemps: "Temperaturen anzeigen", edLive: "Live-Video statt Standbild", edOverlay: "Druckdaten im Kamerabild", edRefresh: "Standbild-Intervall",
    spool: "Spule", noSpool: "Keine Spule gewählt", remaining: "Rest",
    locked: "Gesperrt", unlocked: "Entsperrt", unlockHint: "Während des Drucks gesperrt. Zum Entsperren antippen.",
    homeLocked: "Referenzfahrt ist während des Drucks gesperrt.",
    maint: "Wartung", due: "fällig", inHours: "in", done: "Erledigt", confirmDone: "Als erledigt eintragen?",
    edLock: "Regler während des Drucks sperren", edUnlock: "Entsperrt bleiben für",
    tabOverview: "Übersicht", tabControl: "Steuerung", tabFiles: "Dateien", tabSystem: "System",
    cooldown: "Abkühlen", history: "Temperaturverlauf, letzte Stunde", noHistory: "Noch keine Verlaufsdaten.",
    console: "G-Code", send: "Senden", sent: "gesendet", failed: "Fehler", consoleLocked: "Während des Drucks gesperrt.",
    system: "System", fwRestart: "Firmware neu starten", shutdown: "Drucker herunterfahren",
    confirmFw: "Firmware neu starten?", confirmShutdown: "Drucker herunterfahren? Einschalten geht danach nur am Gerät.",
    powerOff: "Drucker ausschalten?", powerBusy: "Während des Drucks nicht ausschaltbar.", powerHot: "Die Düse ist noch heiß. Trotzdem ausschalten?",
    isOff: "Der Drucker ist aus.", onWait: "Einschalten und warten", starting: "Wird eingeschaltet, wartet auf den Drucker …", thenPrint: "Danach startet:", noStart: "Druck nicht starten",
    stoppingPower: "Wird heruntergefahren und ausgeschaltet …", offWaiting: "Geht aus, sobald Düse und Bett unter {t} °C sind.", keepOn: "Anlassen", spaghetti: "Sieht nach Fehldruck aus. Bitte das Kamerabild ansehen.", spOk: "Alles in Ordnung",
    spTitle: "Spaghetti-Erkennung", spSwitch: "Drucke überwachen", spSens: "Empfindlichkeit", spLow: "Niedrig", spNormal: "Normal", spHigh: "Hoch",
    spLevel: "Aktueller Verdacht", spIdle: "Beginnt mit dem nächsten Druck, nach 5 Minuten.", spPaused: "Der Druck ist pausiert.", spNote: "Hoch meldet früher, aber auch öfter falsch.", spCritical: "Kritische Nachricht, auch bei stummem iPhone", spPause: "Bei Verdacht automatisch pausieren",
    spWatch: "Spaghetti-Erkennung aktiv", spWait: "Spaghetti-Erkennung beginnt nach 5 Minuten", spOff: "Spaghetti-Erkennung für diesen Druck aus",
    spFail: "Spaghetti-Erkennung: Das Kamerabild lässt sich gerade nicht prüfen.", spApp: "Spaghetti-Erkennung: Die App „Print Watch“ fehlt oder wurde noch nie gestartet.", spCam: "Spaghetti-Erkennung: Es ist keine Kamera gewählt.", autoOff: "Nach dem Druck ausschalten",
    goOn: "Einschalten und drucken", goWait: "Warten und drucken", savedFiles: "Der Drucker ist aus. Das ist die zuletzt geladene Liste.",
    files: "Dateien", loading: "Wird geladen …", reload: "Aktualisieren", more: "Mehr anzeigen", noFiles: "Keine Dateien gefunden.",
    filesErr: "Dateien konnten nicht geladen werden. Ist der Drucker eingeschaltet?", print: "Drucken", close: "Schließen", save: "Speichern",
    startPrint: "Druck starten?", bedFree: "Das Druckbett ist frei", duration: "Dauer", needs: "Filament", material: "Material",
    warnNoSpool: "Es ist keine Spule gewählt.", warnMaterial: "Material passt nicht zur gewählten Spule", warnWeight: "Filament reicht nicht: Rest",
    warnName: "Dieser Dateiname lässt sich nicht starten.", warnBusy: "Der Drucker ist nicht bereit.",
    hoursInt: "Druckstunden", monthsInt: "Monate", zeroOff: "0 = aus", inDays: "Tagen", edLayout: "Aufteilung", edPower: "Netzschalter (Steckdose)",
    scan: "Spule scannen", scanHint: "QR-Code auf dem Etikett in den Rahmen halten.", fromList: "Aus Liste wählen", scanNext: "Weitere scannen",
    notSpool: "Das ist kein Spulen-Etikett aus Spoolman.", noScanner: "Scannen geht nur in der Home-Assistant-App auf dem Handy. Bitte die Spule wählen:",
    choose: "Spule wählen", search: "Suchen", unknownSpool: "gibt es in Spoolman nicht, oder die Spule ist archiviert.", head: "Kopf", empty: "leer",
    putOn: "Einbuchen auf", putHere: "Auf {place} einbuchen", scanFor: "Spule scannen für", isOn: "Eingebucht auf", takeOff: "Aus {place} ausbuchen", takeOffHint: "Für Spulen, die du herausnimmst. Am Drucker selbst passiert nichts.", location: "Lagerort", spoolEmpty: "Spule ist leer",
    askSwap: "{old} liegt noch auf {place} und wird ausgebucht.", askMove: "Auf {place} wird die gescannte Spule ausgebucht.", askEmpty: "Die Spule wird in Spoolman archiviert. Rückgängig geht das dort jederzeit.",
    inPrint: "Diese Spule wird gerade gedruckt. Das geht erst nach dem Druck.", printMove: "Es läuft ein Druck. Er wird am Ende komplett auf die neue Spule gebucht.",
    pauseMove: "Der Druck ist pausiert. Der bisherige Verbrauch wird auf die alte Spule gebucht.", splitMove: "Es läuft ein Druck. Der Verbrauch wird ab jetzt auf die neue Spule gebucht.",
    printOff: "Es läuft ein Druck. Ohne Spule wird er nicht gebucht.", ok: "Bestätigen", back: "Zurück",
    doneOn: "ist eingebucht auf", doneOff: "ist ausgebucht.", doneLoc: "Lagerort gespeichert:", doneEmpty: "ist archiviert.", labels: "Spulenetiketten", newest: "Neueste", pickAll: "Alle", pickNone: "Keine", pickOpen: "Ohne Etikett", labelIs: "Etikett gedruckt am", layout: "Layout", builtIn: "Eingebaut (50 × 15 mm)", layoutGone: "In Spoolman gelöscht, bitte wählen",
    printOne: "1 Etikett drucken", printMany: "{n} Etiketten drucken", pickSome: "Spulen auswählen", askMany: "{n} Etiketten drucken? Bitte prüfen, ob die Rolle reicht.",
    labelOf: "Etikett {i} von {n}", stopAfter: "Nach diesem anhalten", stopping: "Hält nach diesem Etikett an …", doneMany: "Gedruckt: {n}", restPicked: "Nicht gedruckte bleiben ausgewählt.", mark: "Als gedruckt vermerken", unmark: "Vermerk entfernen",
    noLabels: "Der Etikettendruck ist noch nicht eingerichtet: Einstellungen → Geräte & Dienste → Moonraker Printer Card → Konfigurieren → Etikettendruck.", noMatch: "Keine Spule gefunden.",
    label: "Etikett drucken", labelRun: "Etikett wird gedruckt …", labelDone: "Etikett gedruckt:", places: "Spulen an den Druckern", noPlaces: "Kein Drucker mit Spulenverwaltung gefunden.",
  },
  en: {
    printing: "Printing", paused: "Paused", complete: "Complete", cancelled: "Cancelled",
    error: "Error", standby: "Ready", offline: "Offline",
    light: "Light", filament: "Filament", file: "File", layer: "Layer", height: "Height",
    left: "Time left", eta: "Done at", tomorrow: "tomorrow", elapsed: "Elapsed",
    used: "Filament", speed: "Speed", pause: "Pause", resume: "Resume", cancel: "Cancel",
    confirmCancel: "Really cancel the print?", nozzle: "Nozzle", bed: "Bed", bedOuter: "Bed outer",
    heater: "Heater", partFan: "Part fan", speedFactor: "Speed factor", home: "Home",
    estop: "E-STOP", confirmEstop: "Trigger emergency stop? A firmware restart is needed afterwards.",
    jobs: "Prints", printTime: "Print time", longest: "Longest print", stats: "Statistics",
    noDevice: "Please pick a Moonraker printer in the editor.",
    notFound: "No Moonraker entities found for", haStarting: "Home Assistant is still starting. The printer will appear shortly.",
    temps: "Temperatures", controls: "Controls", camOff: "Camera not reachable",
    edDevice: "Printer (Moonraker device)", edPrefix: "or entity prefix (e.g. my_printer)",
    edName: "Name", edCamera: "Camera", edRotate: "Rotate camera", edFlip: "Mirror camera",
    edShowCam: "Show camera", edShowStats: "Show statistics", edShowControls: "Show controls",
    edShowTemps: "Show temperatures", edLive: "Live video instead of snapshots", edOverlay: "Print data on the camera picture", edRefresh: "Snapshot interval",
    spool: "Spool", noSpool: "No spool selected", remaining: "Left",
    locked: "Locked", unlocked: "Unlocked", unlockHint: "Locked while printing. Tap to unlock.",
    homeLocked: "Homing is locked while printing.",
    maint: "Maintenance", due: "due", inHours: "in", done: "Done", confirmDone: "Mark as done?",
    edLock: "Lock controls while printing", edUnlock: "Stay unlocked for",
    tabOverview: "Overview", tabControl: "Control", tabFiles: "Files", tabSystem: "System",
    cooldown: "Cool down", history: "Temperatures, last hour", noHistory: "No history yet.",
    console: "G-code", send: "Send", sent: "sent", failed: "Error", consoleLocked: "Locked while printing.",
    system: "System", fwRestart: "Restart firmware", shutdown: "Shut down printer",
    confirmFw: "Restart the firmware?", confirmShutdown: "Shut down the printer? It can only be switched on again at the device.",
    powerOff: "Switch the printer off?", powerBusy: "Cannot be switched off while printing.", powerHot: "The nozzle is still hot. Switch off anyway?",
    isOff: "The printer is off.", onWait: "Switch on and wait", starting: "Switching on, waiting for the printer …", thenPrint: "Starts after that:", noStart: "Do not start the print",
    stoppingPower: "Shutting down and switching off …", offWaiting: "Goes off once nozzle and bed are below {t} °C.", keepOn: "Keep on", spaghetti: "This looks like a failed print. Please check the camera picture.", spOk: "Everything is fine",
    spTitle: "Spaghetti detection", spSwitch: "Watch prints", spSens: "Sensitivity", spLow: "Low", spNormal: "Normal", spHigh: "High",
    spLevel: "Current suspicion", spIdle: "Starts with the next print, after 5 minutes.", spPaused: "The print is paused.", spNote: "High reports earlier, but is also wrong more often.", spCritical: "Critical message, even if the iPhone is muted", spPause: "Pause automatically on suspicion",
    spWatch: "Spaghetti detection active", spWait: "Spaghetti detection starts after 5 minutes", spOff: "Spaghetti detection is off for this print",
    spFail: "Spaghetti detection: the camera picture cannot be checked right now.", spApp: "Spaghetti detection: the app “Print Watch” is missing or was never started.", spCam: "Spaghetti detection: no camera is selected.", autoOff: "Switch off after a print",
    goOn: "Switch on and print", goWait: "Wait and print", savedFiles: "The printer is off. This is the list from last time.",
    files: "Files", loading: "Loading …", reload: "Refresh", more: "Show more", noFiles: "No files found.",
    filesErr: "Could not load the files. Is the printer switched on?", print: "Print", close: "Close", save: "Save",
    startPrint: "Start print?", bedFree: "The print bed is clear", duration: "Duration", needs: "Filament", material: "Material",
    warnNoSpool: "No spool selected.", warnMaterial: "Material does not match the selected spool", warnWeight: "Not enough filament: left",
    warnName: "This file name cannot be started.", warnBusy: "The printer is not ready.",
    hoursInt: "Print hours", monthsInt: "Months", zeroOff: "0 = off", inDays: "days", edLayout: "Layout", edPower: "Power switch (smart plug)",
    scan: "Scan spool", scanHint: "Hold the QR code of the label inside the frame.", fromList: "Choose from list", scanNext: "Scan another",
    notSpool: "This is not a Spoolman spool label.", noScanner: "Scanning only works in the Home Assistant app on a phone. Please choose the spool:",
    choose: "Choose spool", search: "Search", unknownSpool: "does not exist in Spoolman, or the spool is archived.", head: "Head", empty: "empty",
    putOn: "Load on", putHere: "Load on {place}", scanFor: "Scan spool for", isOn: "Loaded on", takeOff: "Unload from {place}", takeOffHint: "For spools you take out. Nothing happens on the printer itself.", location: "Location", spoolEmpty: "Spool is empty",
    askSwap: "{old} is still loaded on {place} and will be unloaded.", askMove: "The scanned spool will be unloaded from {place}.", askEmpty: "The spool will be archived in Spoolman. You can undo this there at any time.",
    inPrint: "This spool is being printed. Possible once the print has ended.", printMove: "A print is running. At the end all of it is booked on the new spool.",
    pauseMove: "The print is paused. The usage so far is booked on the old spool.", splitMove: "A print is running. From now on the usage is booked on the new spool.",
    printOff: "A print is running. Without a spool it is not booked.", ok: "Confirm", back: "Back",
    doneOn: "is loaded on", doneOff: "is unloaded.", doneLoc: "Location saved:", doneEmpty: "is archived.", labels: "Spool labels", newest: "Newest", pickAll: "All", pickNone: "None", pickOpen: "Without label", labelIs: "Label printed on", layout: "Layout", builtIn: "Built-in (50 × 15 mm)", layoutGone: "Deleted in Spoolman, please select",
    printOne: "Print 1 label", printMany: "Print {n} labels", pickSome: "Select spools", askMany: "Print {n} labels? Please check that the roll is long enough.",
    labelOf: "Label {i} of {n}", stopAfter: "Stop after this one", stopping: "Stopping after this label …", doneMany: "Printed: {n}", restPicked: "The others stay selected.", mark: "Mark as printed", unmark: "Remove mark",
    noLabels: "Label printing is not set up yet: Settings → Devices & services → Moonraker Printer Card → Configure → Label printing.", noMatch: "No spool found.",
    label: "Print label", labelRun: "Printing label …", labelDone: "Label printed:", places: "Spools on the printers", noPlaces: "No printer with spool management found.",
  },
};

const tr = (hass, key) => {
  const lang = (hass?.locale?.language || hass?.language || "en").slice(0, 2);
  return (T[lang] || T.en)[key] ?? T.en[key] ?? key;
};

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

const fmt = (hass, n, digits = 0) =>
  n === null ? "–" : n.toLocaleString(hass?.locale?.language || "en", { minimumFractionDigits: digits, maximumFractionDigits: digits });

const hassState = (hass, id) => (id ? hass.states[id]?.state : undefined);

const num = (v) => {
  const n = parseFloat(v);
  return Number.isFinite(n) ? n : null;
};

/* Find the entity prefix of a Moonraker device: "sensor.<prefix>_current_print_state" */
function prefixFromDevice(hass, deviceId) {
  if (!hass?.entities || !deviceId) return null;
  for (const [eid, ent] of Object.entries(hass.entities)) {
    if (ent.device_id === deviceId && eid.startsWith("sensor.") && eid.endsWith("_current_print_state")) {
      return eid.slice("sensor.".length, -"_current_print_state".length);
    }
  }
  return null;
}

/* Spoolman sensor (HACS integration "Spoolman") for a selection such as "#5 PETG Blue (Brand)" */
function spoolSensor(hass, selectId) {
  const nr = /^#(\d+) /.exec(hass.states[selectId]?.state || "")?.[1];
  if (!nr) return null;
  return Object.keys(hass.states).find((id) => {
    if (!id.startsWith("sensor.")) return false;
    const a = hass.states[id].attributes;
    return String(a.id) === nr && a.filament_id !== undefined && a.remaining_weight !== undefined;
  }) || null;
}

/* Collect all entities belonging to a prefix */
function resolveEntities(hass, prefix, config) {
  const p = prefix;
  const has = (id) => id && hass.states[id] !== undefined;
  const pick = (...ids) => ids.find(has) || null;
  const all = Object.keys(hass.states).filter((id) => id.split(".")[1]?.startsWith(p + "_"));
  const suffix = (id) => id.split(".")[1].slice(p.length + 1);

  // Spool selection and maintenance come from the integration that ships this card
  const own = (domain) => Object.keys(hass.states).find((id) =>
    id.startsWith(`${domain}.`) && hass.states[id].attributes.printer_prefix === p) || null;
  const spoolSelect = own("select");
  const spaghetti = own("binary_sensor");
  // Only there if a smart plug is selected in the options of the integration
  const ownSwitch = (kind) => Object.keys(hass.states).find((id) => id.startsWith("switch.")
    && hass.states[id].attributes.printer_prefix === p && hass.states[id].attributes.printer_switch === kind) || null;
  const plug = ownSwitch("power");

  // Heaters: every "<x>_temperature" sensor that has a matching "number.<x>_target"
  const heaters = [];
  for (const id of all) {
    if (!id.startsWith("sensor.") || !id.endsWith("_temperature")) continue;
    const base = suffix(id).replace(/_temperature$/, "");
    const target = `number.${p}_${base}_target`;
    if (!has(target)) continue;
    heaters.push({ base, temp: id, target, power: pick(`sensor.${p}_${base}_power`) });
  }
  const order = (b) => (b.startsWith("extruder") ? 0 : b === "bed" ? 1 : b.startsWith("heater_bed") ? 2 : 3);
  heaters.sort((a, b) => order(a.base) - order(b.base) || a.base.localeCompare(b.base));

  // Cameras: everything of the device except the thumbnail; prefer an available one
  const cams = all.filter((id) => id.startsWith("camera.") && !id.endsWith("_thumbnail"));
  cams.sort((a, b) => (hass.states[a].state === "unavailable") - (hass.states[b].state === "unavailable"));

  return {
    state: pick(`sensor.${p}_current_print_state`),
    printerState: pick(`sensor.${p}_printer_state`),
    message: pick(`sensor.${p}_current_display_message`),
    filename: pick(`sensor.${p}_filename`),
    progress: pick(`sensor.${p}_progress`),
    timeLeft: pick(`sensor.${p}_print_time_left`),
    eta: pick(`sensor.${p}_print_eta`),
    duration: pick(`sensor.${p}_print_duration`),
    filamentUsed: pick(`sensor.${p}_filament_used`),
    printSpeed: pick(`sensor.${p}_print_speed`),
    layer: pick(`sensor.${p}_current_layer`),
    totalLayer: pick(`sensor.${p}_total_layer`),
    z: pick(`sensor.${p}_toolhead_position_z`),
    thumbnail: pick(`camera.${p}_thumbnail`),
    camera: config.camera && has(config.camera) ? config.camera : cams[0] || null,
    lights: all.filter((id) => id.startsWith("switch.") && /light|led/i.test(id)).sort(),
    runout: all.filter((id) => id.startsWith("binary_sensor.") && id !== spaghetti && !id.endsWith("_update_available")),
    heaters,
    partFan: pick(`number.${p}_fan_speed`),
    speedFactor: pick(`number.${p}_speed_factor`),
    pauseBtn: pick(`button.${p}_pause_print`),
    resumeBtn: pick(`button.${p}_resume_print`),
    cancelBtn: pick(`button.${p}_cancel_print`),
    homeBtn: pick(`button.${p}_home_all_axes`),
    estopBtn: pick(`button.${p}_emergency_stop`),
    jobs: pick(`sensor.${p}_totals_jobs`),
    totalTime: pick(`sensor.${p}_totals_print_time`),
    totalFilament: pick(`sensor.${p}_totals_filament_used`),
    longest: pick(`sensor.${p}_longest_print`),
    maint: own("sensor"),
    ownLayer: Object.keys(hass.states).find((id) => id.startsWith("sensor.") && hass.states[id].attributes.layer_of === p) || null,
    preview: Object.keys(hass.states).find((id) => id.startsWith("image.") && hass.states[id].attributes.preview_of === p) || null,
    plug,
    autoOff: ownSwitch("auto_off"),
    spaghetti,
    watch: ownSwitch("watch"),
    watchCritical: ownSwitch("watch_critical"),
    watchPause: ownSwitch("watch_pause"),
    sensitivity: Object.keys(hass.states).find((id) => id.startsWith("select.") && hass.states[id].attributes.sensitivity_of === p) || null,
    power: plug || pick(config.power_entity),
    fwBtn: pick(`button.${p}_firmware_restart`),
    shutdownBtn: pick(`button.${p}_host_shutdown`),
    system: all.filter((id) => id.startsWith("sensor.") && /_(system_load|memory_used|load|temp)$/.test(id)).sort(),
    spoolSelect,
    spool: spoolSensor(hass, spoolSelect),
  };
}

/* The address of a picture expires after some minutes, its content does not */
function pictureData(img) {
  try {
    const canvas = document.createElement("canvas");
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    canvas.getContext("2d").drawImage(img, 0, 0);
    return canvas.toDataURL();
  } catch {
    return null;
  }
}

/* Quick heating; override with the option "presets" */
const PRESETS = [{ name: "PLA", nozzle: 210, bed: 60 }, { name: "PETG", nozzle: 240, bed: 70 }];
const TABS = [["overview", "mdi:printer-3d", "tabOverview"], ["control", "mdi:tune-variant", "tabControl"],
  ["files", "mdi:file-document-multiple-outline", "tabFiles"], ["system", "mdi:chip", "tabSystem"]];
const CHART_MS = 3600e3;
const FILES_STEP = 8;

/* "PLA+" and "PLA" are the same material for the check, "PETG" and "PLA" are not */
const baseMaterial = (m) => /^[A-Z]+/.exec(String(m || "").trim().toUpperCase())?.[0] || "";

function heaterName(hass, base) {
  if (base === "extruder") return tr(hass, "nozzle");
  if (base.startsWith("extruder")) return `${tr(hass, "nozzle")} ${base.replace("extruder", "")}`;
  if (base === "bed") return tr(hass, "bed");
  if (base === "heater_bed1") return tr(hass, "bedOuter");
  return base.replace(/^heater_generic_/, "").replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());
}

function hoursOf(hass, id) {
  const s = hass.states[id];
  const v = num(s?.state);
  if (v === null) return null;
  const f = { h: 1, min: 1 / 60, s: 1 / 3600, d: 24 }[s.attributes.unit_of_measurement] ?? 1;
  return v * f;
}

function fmtDuration(h) {
  if (h === null) return "–";
  const m = Math.round(h * 60);
  return m >= 60 ? `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, "0")} min` : `${m} min`;
}

function fmtEta(hass, id) {
  const s = hass.states[id]?.state;
  const d = s ? new Date(s) : null;
  if (!d || isNaN(d)) return "–";
  const lang = hass.locale?.language || "de";
  const time = d.toLocaleTimeString(lang, { hour: "2-digit", minute: "2-digit" });
  return d.toDateString() === new Date().toDateString() ? time : `${tr(hass, "tomorrow")} ${time}`;
}

const CLICKS = ["press", "toggle", "step", "more", "lockmore", "lock", "done", "tab", "files", "print", "dlg", "preset", "power", "plug", "maintcfg", "scan", "spok", "sens"];

class MoonrakerPrinterCard extends HTMLElement {
  static getConfigElement() {
    return document.createElement("moonraker-printer-card-editor");
  }

  static getStubConfig(hass) {
    const ent = Object.keys(hass.states).find((id) => id.startsWith("sensor.") && id.endsWith("_current_print_state"));
    const devId = ent && hass.entities?.[ent]?.device_id;
    return devId ? { device_id: devId } : { prefix: ent ? ent.slice(7, -21) : "" };
  }

  setConfig(config) {
    if (!config) throw new Error("Invalid configuration");
    this._config = {
      camera_rotation: 0,
      camera_mirror: false,
      camera_live: true,
      camera_overlay: true,
      show_camera: true,
      show_temperatures: true,
      show_controls: true,
      show_stats: true,
      lock_while_printing: true,
      unlock_seconds: 60,
      layout: "tabs",
      presets: PRESETS,
      ...config,
    };
    this._sig = null;
    this._camFor = null;
    if (this._root) this._update(true);
  }

  getCardSize() {
    return 10;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  set hass(hass) {
    this._hass = hass;
    this._update(false);
  }

  connectedCallback() {
    if (!this._root) {
      this._root = this.attachShadow({ mode: "open" });
      this._root.innerHTML = `<style>${STYLE}</style><ha-card><div id="head"></div><div id="tabs"></div><div id="cam"></div><div id="body"></div><div id="extra"></div><dialog id="dlg"></dialog></ha-card><moonraker-spool-dialog></moonraker-spool-dialog>`;
      this._root.addEventListener("click", (e) => this._onClick(e));
      this._root.addEventListener("submit", (e) => this._onSubmit(e));
      this._root.addEventListener("input", (e) => {
        if (e.target.dataset?.console) this._draft = e.target.value;
      });
    }
    this._update(true);
    this._loadCam(true);
    this._startCamTimer();
  }

  _prefix() {
    const c = this._config;
    return prefixFromDevice(this._hass, c.device_id) || c.prefix || null;
  }

  _update(force) {
    if (!this._root || !this._hass || !this._config) return;
    const hass = this._hass;
    const prefix = this._prefix();
    const head = this._root.getElementById("head");
    const body = this._root.getElementById("body");
    if (!prefix) {
      head.innerHTML = `<div class="warn">${esc(tr(hass, "noDevice"))}</div>`;
      body.innerHTML = "";
      return;
    }
    const e = resolveEntities(hass, prefix, this._config);
    this._e = e;
    if (!e.state) {
      // Entities of a printer that is off only appear at the very end of the start
      const starting = hass.config?.state && hass.config.state !== "RUNNING";
      head.innerHTML = `<div class="warn">${starting ? esc(tr(hass, "haStarting")) : `${esc(tr(hass, "notFound"))} „${esc(prefix)}“`}</div>`;
      body.innerHTML = "";
      return;
    }

    // Re-render only when a relevant state changed
    const ids = Object.values(e).flat().flatMap((x) => (x && typeof x === "object" ? Object.values(x) : [x])).filter(Boolean);
    const sig = ids.map((id) => `${hass.states[id]?.state}|${hass.states[id]?.attributes?.entity_picture || ""}`).join(";")
      + JSON.stringify(hass.states[e.maint]?.attributes?.items || "") + JSON.stringify(hass.states[e.plug]?.attributes || "") + ["phase", "level"].map((k) => hass.states[e.spaghetti]?.attributes?.[k]).join();
    if (!force && sig === this._sig) return;
    this._sig = sig;

    head.innerHTML = this._renderHead(e);
    const tab = this._activeTab();
    this._root.getElementById("tabs").innerHTML = this._renderTabs(tab);
    this._renderCamera(e);
    const parts = {
      overview: () => this._renderRecover(e) + this._renderPower(e) + this._renderAlarm(e) + this._renderJob(e) + this._renderWatch(e) + this._renderSpool(e) + this._renderAutoOff(e),
      control: () => this._renderTemps(e) + this._renderControls(e),
      files: () => "",
      system: () => this._renderMaint(e) + this._renderWatchSettings(e) + this._renderStats(e) + this._renderSystem(e),
    };
    body.innerHTML = tab
      ? parts[tab]()
      : parts.overview() + parts.control() + this._renderMaint(e) + this._renderWatchSettings(e) + this._renderStats(e);
    this._renderExtra();
  }

  /* null = option layout: list, everything below each other */
  _activeTab() {
    if (this._config.layout === "list") return null;
    const tab = this._tab || "overview";
    return tab === "files" && !this._canList() ? "overview" : tab;
  }

  _canList() {
    return !!(this._hass.services?.moonraker?.list_files || this._e?.maint) && !!this._deviceId();
  }

  _deviceId() {
    return this._config.device_id || this._hass.entities?.[this._e?.state]?.device_id || null;
  }

  _renderTabs(active) {
    if (!active) return "";
    const due = num(this._hass.states[this._e.maint]?.state) || 0;
    return `<div class="tabs" role="tablist">${TABS.filter(([id]) => id !== "files" || this._canList())
      .map(([id, icon, label]) => `<button role="tab" aria-selected="${id === active}" class="tab ${id === active ? "sel" : ""}" data-tab="${id}">
        <ha-icon icon="${icon}"></ha-icon><span>${esc(tr(this._hass, label))}</span>${id === "system" && due ? `<i class="badge">${due}</i>` : ""}</button>`)
      .join("")}</div>`;
  }

  /* After an emergency stop or a firmware error the way back sits on top */
  _renderRecover(e) {
    const st = hassState(this._hass, e.printerState);
    if (!e.fwBtn || !["error", "shutdown"].includes(st)) return "";
    return `<div class="section"><div class="actions first"><button class="act" data-press="${esc(e.fwBtn)}" data-confirm="fw">
      <ha-icon icon="mdi:restart"></ha-icon>${esc(tr(this._hass, "fwRestart"))}</button></div></div>`;
  }

  /* Smart plug: only shown while there is something to say or to do */
  _renderPower(e) {
    const hass = this._hass;
    const a = hass.states[e.plug]?.attributes;
    if (!a) return "";
    const box = (icon, text, extra = "") =>
      `<div class="section"><div class="pnote"><ha-icon icon="${icon}"></ha-icon><span>${text}</span></div>${extra}</div>`;
    const btn = (what, icon, label, cls = "") =>
      `<div class="actions"><button class="act ${cls}" data-plug="${what}"><ha-icon icon="${icon}"></ha-icon>${esc(tr(hass, label))}</button></div>`;
    if (a.phase === "starting") {
      const next = a.file ? `<br>${esc(tr(hass, "thenPrint"))} ${esc(a.file)}` : "";
      return box("mdi:timer-sand", esc(tr(hass, "starting")) + next, a.file ? btn("cancel_start", "mdi:close", "noStart", "plain") : "");
    }
    if (a.phase === "stopping") return box("mdi:timer-sand", esc(tr(hass, "stoppingPower")));
    const error = a.error ? `<div class="dwarn"><ha-icon icon="mdi:alert"></ha-icon>${esc(a.error)}</div>` : "";
    if (hassState(hass, e.plug) === "off") return box("mdi:power-plug-off-outline", esc(tr(hass, "isOff")), error + btn("power_on", "mdi:power", "onWait"));
    if (a.off_waiting) {
      return box("mdi:power-sleep", esc(tr(hass, "offWaiting").replace("{t}", a.off_temperature)), btn("keep_on", "mdi:power", "keepOn", "plain"));
    }
    return error ? `<div class="section">${error}</div>` : "";
  }

  /* Spaghetti detection: the warning sits on top */
  _renderAlarm(e) {
    const hass = this._hass;
    if (hassState(hass, e.spaghetti) !== "on") return "";
    const pause = e.pauseBtn && hassState(hass, e.state) === "printing"
      ? `<button class="act danger" data-press="${esc(e.pauseBtn)}"><ha-icon icon="mdi:pause"></ha-icon>${esc(tr(hass, "pause"))}</button>` : "";
    return `<div class="section"><div class="pnote alarm" role="alert"><ha-icon icon="mdi:alert"></ha-icon><span>${esc(tr(hass, "spaghetti"))}</span></div>
      <div class="actions">${pause}<button class="act plain" data-spok="1"><ha-icon icon="mdi:check"></ha-icon>${esc(tr(hass, "spOk"))}</button></div></div>`;
  }

  /* One quiet line during a print, so that it is clear whether anybody is watching */
  _renderWatch(e) {
    const hass = this._hass;
    if (!this._busy() || hassState(hass, e.spaghetti) !== "off") return "";
    const [icon, label] = {
      watching: ["mdi:eye-check-outline", "spWatch"], waiting: ["mdi:timer-sand", "spWait"], ignored: ["mdi:eye-off-outline", "spOff"],
      failing: ["mdi:eye-remove-outline", "spFail"], no_app: ["mdi:eye-remove-outline", "spApp"], no_camera: ["mdi:eye-remove-outline", "spCam"],
    }[hass.states[e.spaghetti].attributes.phase] || [];
    return label ? `<div class="watch"><ha-icon icon="${icon}"></ha-icon><span>${esc(tr(hass, label))}</span></div>` : "";
  }

  /* Switch and sensitivity of the spaghetti detection */
  _renderWatchSettings(e) {
    const hass = this._hass;
    if (!e.watch) return "";
    const on = hassState(hass, e.watch) === "on";
    const a = hass.states[e.spaghetti]?.attributes || {};
    const level = hassState(hass, e.sensitivity);
    const note = !on ? "" : a.phase === "watching" ? `${tr(hass, "spLevel")}: ${a.level} %`
      : tr(hass, { idle: "spIdle", paused: "spPaused", waiting: "spWait", ignored: "spOff", failing: "spFail", no_app: "spApp", no_camera: "spCam" }[a.phase] || "spIdle");
    const row = (id, icon, label) => {
      const set = hassState(hass, id) === "on";
      return id ? `<button class="swrow" role="switch" aria-checked="${set}" data-toggle="${esc(id)}">
        <ha-icon icon="${icon}"></ha-icon><span>${esc(tr(hass, label))}</span><i class="sw ${set ? "on" : ""}"></i></button>` : "";
    };
    return `<div class="section"><div class="stitle">${esc(tr(hass, "spTitle"))}</div>
      ${row(e.watch, "mdi:eye-outline", "spSwitch")}
      ${note ? `<div class="spnote">${esc(note)}</div>` : ""}
      ${on && e.sensitivity ? `<div class="spsens"><span>${esc(tr(hass, "spSens"))}</span>${["low", "normal", "high"].map((x) =>
        `<button class="chip ${x === level ? "sel" : ""}" aria-pressed="${x === level}" data-sens="${x}">${esc(tr(hass, `sp${x[0].toUpperCase()}${x.slice(1)}`))}</button>`).join("")}</div>
      <div class="spnote">${esc(tr(hass, "spNote"))}</div>` : ""}
      ${on ? `<div class="spmore">${row(e.watchCritical, "mdi:bell-alert-outline", "spCritical")}${row(e.watchPause, "mdi:pause-octagon-outline", "spPause")}</div>` : ""}</div>`;
  }

  _renderAutoOff(e) {
    if (!e.autoOff || hassState(this._hass, e.plug) !== "on") return "";
    const on = hassState(this._hass, e.autoOff) === "on";
    return `<div class="section"><button class="swrow" role="switch" aria-checked="${on}" data-toggle="${esc(e.autoOff)}">
      <ha-icon icon="mdi:power-sleep"></ha-icon><span>${esc(tr(this._hass, "autoOff"))}</span><i class="sw ${on ? "on" : ""}"></i></button></div>`;
  }

  /* The printer answers */
  _online() {
    return !["unavailable", "unknown", undefined].includes(hassState(this._hass, this._e?.state));
  }

  _renderSystem(e) {
    const hass = this._hass;
    const own = e.heaters.map((h) => h.temp);
    const dev = hass.devices?.[this._deviceId()];
    const devName = dev?.name_by_user || dev?.name || "";
    const items = e.system
      .filter((id) => !own.includes(id) && num(hass.states[id].state) !== null)
      .map((id) => {
        const s = hass.states[id];
        let name = s.attributes.friendly_name || id;
        if (devName && name.startsWith(devName)) name = name.slice(devName.length).trim();
        return `<div data-more="${esc(id)}"><span>${esc(name)}</span><b>${fmt(hass, num(s.state), 1)} ${esc(s.attributes.unit_of_measurement || "")}</b></div>`;
      })
      .join("");
    const busy = this._busy();
    const btn = (id, icon, label, conf, cls = "") =>
      id ? `<button class="act ${cls}" data-press="${esc(id)}" data-confirm="${conf}" ${busy ? "disabled" : ""}><ha-icon icon="${icon}"></ha-icon>${esc(tr(hass, label))}</button>` : "";
    return `<div class="section"><div class="stitle">${esc(tr(hass, "system"))}</div>
      <div class="grid sys">${items}</div>
      <div class="actions">${btn(e.fwBtn, "mdi:restart", "fwRestart", "fw")}${btn(e.shutdownBtn, "mdi:power", "shutdown", "shutdown", "danger")}</div></div>`;
  }

  /* Files, chart and console live outside of #body, so that state updates neither
     rebuild the lists nor interrupt typing. */
  _renderExtra(force) {
    const box = this._root.getElementById("extra");
    const tab = this._activeTab();
    if (this._online() && this._files?.saved) this._files = null; // switched on in the meantime
    const sig = [tab, this._busy(), this._online(), this._filesRev || 0, this._conRev || 0].join("|");
    if (!force && sig === this._extraSig) return;
    this._extraSig = sig;
    clearInterval(this._chartTimer);
    if (tab === "files") {
      if (!this._files) this._loadFiles();
      box.innerHTML = this._renderFiles();
    } else if (tab === "control") {
      box.innerHTML = `<div class="section" id="chart"></div>${this._renderConsole()}`;
      this._drawChart();
      this._loadChart();
      this._chartTimer = setInterval(() => this._loadChart(), 60e3);
    } else {
      box.innerHTML = "";
    }
  }

  async _loadFiles() {
    const f = (this._files = { status: "loading", list: [], shown: FILES_STEP });
    this._filesRev = (this._filesRev || 0) + 1;
    try {
      Object.assign(f, await this._fetchFiles());
      f.status = f.saved && !f.list.length ? "error" : "ok";
    } catch (err) {
      f.status = "error";
    }
    if (this._files !== f) return;
    this._filesRev += 1;
    this._renderExtra();
    this._loadDetails();
  }

  /* The integration also knows the last list while the printer is off; without it Moonraker is asked directly */
  async _fetchFiles() {
    const device_id = this._deviceId();
    if (this._e?.maint) {
      const res = await this._hass.callWS({ type: "moonraker_printer_card/files", device_id });
      if (Array.isArray(res?.files)) return { list: res.files, saved: !!res.saved && !this._online() };
    }
    const res = await this._hass.callService("moonraker", "list_files", { device_id, recursive: true }, undefined, false, true);
    return { list: res?.response?.files || [] };
  }

  /* Weight, time and material that an old Moonraker does not list: our integration reads them from the files */
  async _loadDetails() {
    const f = this._files;
    if (f.status !== "ok" || f.saved || !this._e?.spoolSelect || !this._hass.callWS) return;
    const open = f.list.slice(0, f.shown).filter((x) => !x.asked && (num(x.filament_weight_total) === null || num(x.estimated_time) === null));
    if (!open.length) return;
    for (const x of open) x.asked = true;
    const pick = ({ asked, ...x }) => x;
    for (const x of open) {
      try {
        const [found] = await this._hass.callWS({ type: "moonraker_printer_card/file_details", device_id: this._deviceId(), files: [pick(x)] });
        if (!found || !Object.keys(found).length) continue;
        Object.assign(x, found);
      } catch (err) {
        return;
      }
      if (this._files !== f) return;
      this._filesRev += 1;
      this._renderExtra();
      if (this._printFile === x && this._root.getElementById("dlg").open && this._root.querySelector("[data-dlg=print]")) this._askPrint(x);
    }
  }

  _renderFiles() {
    const hass = this._hass;
    const f = this._files;
    const head = `<div class="stitle">${esc(tr(hass, "files"))}<button class="chip" data-files="reload" ${f.status === "loading" ? "disabled" : ""}>
      <ha-icon icon="mdi:refresh"></ha-icon>${esc(tr(hass, "reload"))}</button></div>`;
    const note = { loading: "loading", error: "filesErr" }[f.status] || (f.list.length ? "" : "noFiles");
    if (note) return `<div class="section">${head}<div class="note">${esc(tr(hass, note))}</div></div>`;
    const rows = f.list.slice(0, f.shown)
      .map((x, i) => `<div class="frow"><div class="fmain"><div class="file" title="${esc(x.filename)}">${esc(x.filename.replace(/\.gcode$/i, ""))}</div>
          <div class="fsub">${esc(this._fileInfo(x))}</div></div>
        <button class="mdone" data-print="${i}" title="${esc(tr(hass, "print"))}" ${this._busy() ? "disabled" : ""}><ha-icon icon="mdi:play"></ha-icon></button></div>`)
      .join("");
    const more = f.list.length > f.shown ? `<div class="actions"><button class="act plain" data-files="more">${esc(tr(hass, "more"))}</button></div>` : "";
    const saved = f.saved ? `<div class="note">${esc(tr(hass, "savedFiles"))}</div>` : "";
    return `<div class="section">${head}${saved}${rows}${more}</div>`;
  }

  _fileInfo(x) {
    const hass = this._hass;
    const g = num(x.filament_weight_total);
    const h = num(x.estimated_time);
    const when = x.modified ? new Date(x.modified) : null;
    return [
      when && !isNaN(when) ? when.toLocaleDateString(hass.locale?.language || "de", { day: "2-digit", month: "2-digit" }) : "",
      h !== null ? fmtDuration(h / 3600) : "",
      g !== null ? `${fmt(hass, g)} g` : "",
      String(x.filament_type || "").split(";")[0],
    ].filter(Boolean).join(" · ");
  }

  /* Checks before a print: printer ready, spool, material, remaining weight */
  _printChecks(x) {
    const hass = this._hass;
    const e = this._e;
    const block = [];
    const warn = [];
    if (this._busy() || (!this._ready() && !this._canWait())) block.push(tr(hass, "warnBusy"));
    if (/["\\;\r\n]/.test(x.filename)) block.push(tr(hass, "warnName"));
    if (e.spoolSelect) {
      const a = hass.states[e.spool]?.attributes;
      if (!a) warn.push(tr(hass, "warnNoSpool"));
      else {
        const want = baseMaterial(String(x.filament_type || "").split(";")[0]);
        const have = baseMaterial(a.filament_material);
        if (want && have && want !== have) warn.push(`${tr(hass, "warnMaterial")}: ${want} / ${have}`);
        const need = num(x.filament_weight_total);
        const left = num(a.remaining_weight);
        if (need !== null && left !== null && need > left) warn.push(`${tr(hass, "warnWeight")} ${fmt(hass, left)} g`);
      }
    }
    return { block, warn };
  }

  _ready() {
    const e = this._e;
    return this._online() && (!e.printerState || hassState(this._hass, e.printerState) === "ready");
  }

  /* With a smart plug a print can be asked for before the printer is ready */
  _canWait() {
    const s = this._hass.states[this._e.plug];
    return !!s && ["on", "off"].includes(s.state) && s.attributes.phase !== "stopping"
      && !["error", "shutdown"].includes(hassState(this._hass, this._e.printerState));
  }

  _askPrint(x) {
    const hass = this._hass;
    const { block, warn } = this._printChecks(x);
    // File details can arrive while the dialog is open: keep the tick then, but never for another print
    const bedFree = this._printFile === x && !!this._root.querySelector("#dlg[open] [data-bed]")?.checked;
    this._printFile = x;
    const note = (t) => `<div class="dwarn"><ha-icon icon="mdi:alert"></ha-icon>${esc(t)}</div>`;
    const spool = hassState(hass, this._e.spoolSelect) || "";
    const wait = hassState(hass, this._e.plug) === "off" ? "goOn" : "goWait";
    const go = !this._ready() && this._canWait() ? wait : "print";
    this._openDialog(`<div class="dtitle">${esc(tr(hass, "startPrint"))}</div>
      <div class="dfile">${esc(x.filename)}</div><div class="fsub">${esc(this._fileInfo(x))}</div>
      ${spool.startsWith("#") ? `<div class="fsub">${esc(tr(hass, "spool"))}: ${esc(spool)}</div>` : ""}
      ${[...block, ...warn].map(note).join("")}
      ${this._bedPicture()}
      <label class="bedok"><input type="checkbox" data-bed="1" ${bedFree ? "checked" : ""}>${esc(tr(hass, "bedFree"))}</label>
      <div class="actions"><button class="act plain" data-dlg="close">${esc(tr(hass, "close"))}</button>
      <button class="act" data-dlg="print" ${block.length || !bedFree ? "disabled" : ""}>${esc(tr(hass, go))}</button></div>`);
    const dlg = this._root.getElementById("dlg");
    dlg.querySelector("[data-bed]").addEventListener("change", (ev) => {
      dlg.querySelector("[data-dlg=print]").disabled = !ev.target.checked || block.length > 0;
    });
    const img = dlg.querySelector(".camwrap img");
    img?.addEventListener("error", () => img.closest(".camwrap").remove());
  }

  /* Current picture of the bed, turned like the camera in the card */
  _bedPicture() {
    const s = this._hass.states[this._e.camera];
    const pic = s?.attributes?.entity_picture;
    if (!pic || s.state === "unavailable") return "";
    const rot = Number(this._config.camera_rotation) || 0;
    return `<div class="camwrap ask ${rot % 180 ? "quarter" : ""}"><div class="cam" style="transform:rotate(${rot}deg)${this._config.camera_mirror ? " scaleX(-1)" : ""}">
      <img alt="" src="${esc(`${pic}${pic.includes("?") ? "&" : "?"}t=${Date.now()}`)}"></div></div>`;
  }

  _startPrint() {
    const x = this._printFile;
    const bedFree = this._root.querySelector("#dlg [data-bed]")?.checked;
    this._closeDialog();
    if (!x || !bedFree || this._printChecks(x).block.length) return;
    if (this._e.plug) this._plugCall("start_print", { filename: x.filename });
    else this._gcode(`SDCARD_PRINT_FILE FILENAME="${x.filename}"`);
    this._tab = "overview";
    this._update(true);
  }

  _openDialog(html) {
    const dlg = this._root.getElementById("dlg");
    dlg.innerHTML = html;
    if (!dlg.open) dlg.showModal();
  }

  _closeDialog() {
    const dlg = this._root.getElementById("dlg");
    if (dlg.open) dlg.close();
  }

  async _gcode(cmd) {
    const entry = { cmd, state: "…" };
    this._con = [entry, ...(this._con || [])].slice(0, 5);
    try {
      await this._hass.callService("moonraker", "send_gcode", { device_id: this._deviceId(), gcode: cmd, wait: false });
      entry.state = tr(this._hass, "sent");
    } catch (err) {
      entry.state = `${tr(this._hass, "failed")}: ${err?.message || err}`;
    }
    this._conRev = (this._conRev || 0) + 1;
    this._renderExtra();
  }

  /* One G-code line; the integration returns no printer output, only errors */
  _renderConsole() {
    const hass = this._hass;
    if (this._config.show_controls === false || !hass.services?.moonraker?.send_gcode || !this._deviceId()) return "";
    const off = this._busy() ? "disabled" : "";
    const log = (this._con || []).map((c) => `<div class="fsub">${esc(c.cmd)}: ${esc(c.state)}</div>`).join("");
    return `<div class="section"><div class="stitle">${esc(tr(hass, "console"))}</div>
      <form class="con" data-form="console"><input data-console="1" type="text" autocomplete="off" autocapitalize="characters" spellcheck="false"
        placeholder="${esc(off ? tr(hass, "consoleLocked") : "M117 Hallo")}" value="${esc(this._draft || "")}" ${off}>
      <button class="act" ${off}>${esc(tr(hass, "send"))}</button></form>${log}</div>`;
  }

  _onSubmit(ev) {
    ev.preventDefault();
    const kind = ev.target.dataset.form;
    if (kind === "console") {
      const cmd = (this._draft || "").trim();
      if (!cmd || this._busy()) return;
      this._draft = "";
      this._gcode(cmd);
    } else if (kind === "maint") {
      const value = (key) => Math.max(0, Math.round(num(ev.target.querySelector(`[data-field=${key}]`).value) || 0));
      this._maintCall("set_maintenance_interval", ev.target.dataset.item, { hours: value("hours"), months: value("months") });
      this._closeDialog();
    }
  }

  /* Temperatures of the last hour from Home Assistant's history */
  async _loadChart() {
    const ids = (this._e?.heaters || []).slice(0, 3).map((h) => h.temp);
    if (!ids.length || !this._hass.callWS) return;
    try {
      const end = Date.now();
      const res = await this._hass.callWS({
        type: "history/history_during_period", start_time: new Date(end - CHART_MS).toISOString(), end_time: new Date(end).toISOString(),
        entity_ids: ids, minimal_response: true, no_attributes: true, significant_changes_only: false,
      });
      this._chart = { end, series: ids.map((id) => ({
        id, points: (res[id] || []).map((x) => [Math.max((x.lu ?? x.lc) * 1000, end - CHART_MS), num(x.s)]).filter((x) => x[1] !== null),
      })) };
    } catch (err) {
      this._chart = null;
    }
    this._drawChart();
  }

  _drawChart() {
    const box = this._root.getElementById("chart");
    if (!box) return;
    const hass = this._hass;
    const title = `<div class="stitle">${esc(tr(hass, "history"))}</div>`;
    const c = this._chart;
    const series = (c?.series || []).filter((x) => x.points.length);
    if (!series.length) {
      box.innerHTML = `${title}<div class="note">${esc(tr(hass, "noHistory"))}</div>`;
      return;
    }
    const W = 360, H = 130, L = 30, R = 6, T0 = 8, B = 18;
    const top = Math.max(50, Math.ceil(Math.max(...series.flatMap((x) => x.points.map((q) => q[1]))) / 50) * 50);
    const X = (t) => L + ((t - (c.end - CHART_MS)) / CHART_MS) * (W - L - R);
    const Y = (v) => H - B - (Math.max(0, v) / top) * (H - B - T0);
    const time = (t) => new Date(t).toLocaleTimeString(hass.locale?.language || "de", { hour: "2-digit", minute: "2-digit" });
    const grid = [0, top / 2, top].map((v) => `<line class="gl" x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}"/><text x="${L - 4}" y="${Y(v) + 3}" text-anchor="end">${v}</text>`).join("");
    const xs = [c.end - CHART_MS, c.end - CHART_MS / 2, c.end].map((t, i) => `<text x="${X(t)}" y="${H - 4}" text-anchor="${["start", "middle", "end"][i]}">${esc(time(t))}</text>`).join("");
    const color = (x) => c.series.indexOf(x) + 1;
    const lines = series.map((x) => {
      const pts = [...x.points, [c.end, x.points[x.points.length - 1][1]]];
      return `<polyline class="ln s${color(x)}" points="${pts.map(([t, v]) => `${X(t).toFixed(1)},${Y(v).toFixed(1)}`).join(" ")}"/>`;
    }).join("");
    const nameOf = (x) => heaterName(hass, this._e.heaters.find((h) => h.temp === x.id)?.base || "");
    const at = (x, t) => {
      let v = null;
      for (const q of x.points) { if (q[0] > t) break; v = q[1]; }
      return v;
    };
    const legend = (t) => series.map((x) => {
      const v = at(x, t);
      return `<span><i class="key s${color(x)}"></i>${esc(nameOf(x))} <b>${v === null ? "–" : `${v.toFixed(0)} °C`}</b></span>`;
    }).join("");
    box.innerHTML = `${title}<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(tr(hass, "history"))}">${grid}${xs}${lines}
      <line class="cross" y1="${T0}" y2="${H - B}" x1="-9" x2="-9"/></svg><div class="legend"></div>`;
    const svg = box.querySelector("svg");
    const cross = box.querySelector(".cross");
    const leg = box.querySelector(".legend");
    const show = (t) => {
      leg.innerHTML = `${legend(t ?? c.end)}<span class="lt">${esc(time(t ?? c.end))}</span>`;
      const x = t === null ? -9 : X(t);
      cross.setAttribute("x1", x);
      cross.setAttribute("x2", x);
    };
    show(null);
    svg.addEventListener("pointermove", (ev) => {
      const b = svg.getBoundingClientRect();
      const t = c.end - CHART_MS + (((ev.clientX - b.left) / b.width) * W - L) / (W - L - R) * CHART_MS;
      show(Math.min(c.end, Math.max(c.end - CHART_MS, t)));
    });
    svg.addEventListener("pointerleave", () => show(null));
  }

  /* Thumbnail per print file: preload once, show it only after it loaded,
     remember failures so a missing thumbnail is not requested again on every update. */
  _thumbFor(e) {
    const hass = this._hass;
    const file = hass.states[e.filename]?.state;
    // The picture from the file comes a few seconds after the start, the one of Moonraker may never come
    const own = e.preview && hassState(hass, e.preview) !== "unavailable" ? hass.states[e.preview] : null;
    const url = (own || hass.states[e.thumbnail])?.attributes?.entity_picture;
    if (!file || !url) return null;
    const key = `${file}|${own?.state || ""}`;
    const t = (this._thumb ||= {});
    if (t.key !== key) {
      Object.assign(t, { key, status: "loading", url: null });
      const pre = new Image();
      pre.onload = () => {
        if (t.key !== key) return;
        Object.assign(t, { status: "ok", url: pictureData(pre) || url });
        this._update(true);
      };
      pre.onerror = () => {
        if (t.key === key) t.status = "fail";
      };
      pre.src = url;
    }
    return t.status === "ok" ? t.url : null;
  }

  _renderHead(e) {
    const hass = this._hass;
    const st = hass.states[e.state].state;
    const ps = e.printerState ? hass.states[e.printerState].state : "ready";
    const key = ps !== "ready" && ps !== "printing" ? (ps === "error" || ps === "shutdown" ? "error" : "offline") : st;
    const label = tr(hass, key);
    const name = this._config.name || hass.states[e.state].attributes.friendly_name?.replace(/\s*Current Print State$/i, "") || "Printer";
    const lights = e.lights
      .map((id, i) => {
        const on = hass.states[id].state === "on";
        return `<button class="chip ${on ? "on" : ""}" data-toggle="${esc(id)}" title="${esc(hass.states[id].attributes.friendly_name)}">
          <ha-icon icon="mdi:lightbulb${on ? "" : "-outline"}"></ha-icon>${e.lights.length > 1 ? i + 1 : ""}</button>`;
      })
      .join("");
    const runout = e.runout
      .map((id) => {
        const ok = hass.states[id].state === "on";
        return `<span class="chip ${ok ? "" : "bad"}" data-more="${esc(id)}" title="${esc(tr(hass, "filament"))}">
          <ha-icon icon="${ok ? "mdi:printer-3d-nozzle" : "mdi:printer-3d-nozzle-alert"}"></ha-icon></span>`;
      })
      .join("");
    const on = hassState(hass, e.power) === "on";
    const power = e.power ? `<button class="chip ${on ? "good" : ""}" data-power="1" ${hass.states[e.plug]?.attributes.phase ? "disabled" : ""} title="${esc(hass.states[e.power].attributes.friendly_name || "")}"><ha-icon icon="mdi:power"></ha-icon></button>` : "";
    return `<div class="head">
      <ha-icon class="logo" icon="mdi:printer-3d"></ha-icon>
      <div class="title"><div class="name">${esc(name)}</div><div class="state s-${esc(key)}">${esc(label)}</div></div>
      <div class="chips">${runout}${lights}${power}</div>
    </div>`;
  }

  _showsCamera(e) {
    return !!(this._config.show_camera && e.camera && ["overview", null].includes(this._activeTab()));
  }

  /* During a job the main print data lies on the camera picture, the job section then leaves it out */
  _overlaid(e) {
    return this._config.camera_overlay && this._showsCamera(e) && this._busy();
  }

  _renderOverlay(e) {
    if (!this._overlaid(e)) return "";
    const hass = this._hass;
    const { st, pct, file, thumb, cur, tot, z } = this._job(e);
    const item = (icon, label, text) => `<span title="${esc(label)}"><ha-icon icon="${icon}"></ha-icon>${esc(text)}</span>`;
    const spool = hass.states[e.spoolSelect]?.state.startsWith("#") ? hass.states[e.spool]?.attributes : null;
    const hex = /^#?([0-9a-f]{6})/i.exec(spool?.filament_color_hex || "")?.[1];
    const name = spool ? [spool.id ? `#${spool.id}` : "", spool.filament_material].filter(Boolean).join(" · ") : "";
    return `<div class="covtop">
        <div class="covhead"><div class="covstate s-${esc(st)}"><i></i>${esc(tr(hass, st))}</div><div class="covfile">${esc(file)}</div></div>
        ${thumb ? `<img class="covthumb" src="${esc(thumb)}" alt="">` : ""}
      </div>
      <div class="covdata"><b>${fmt(hass, pct)}<small> %</small></b>
        ${tot && tot > 0 && cur !== null ? item("mdi:layers-triple-outline", tr(hass, "layer"), `${cur} / ${tot}`)
          : z !== null && z >= 0 ? item("mdi:arrow-expand-vertical", tr(hass, "height"), `${fmt(hass, z, 2)} mm`) : ""}
        ${item("mdi:timer-sand", tr(hass, "left"), fmtDuration(hoursOf(hass, e.timeLeft)))}
        ${item("mdi:flag-checkered", tr(hass, "eta"), fmtEta(hass, e.eta))}
        ${name ? `<span class="covspool" title="${esc(tr(hass, "spool"))}">${hex ? `<i style="background:#${hex}"></i>` : ""}${esc(name)}</span>` : ""}
      </div>
      <div class="covbar"><div style="width:${pct}%"></div></div>`;
  }

  _renderCamera(e) {
    this._drawCamera(e);
    const over = this._root.querySelector("#cam .cov");
    if (!over) return;
    over.innerHTML = this._renderOverlay(e);
    over.hidden = !over.innerHTML;
  }

  _drawCamera(e) {
    const holder = this._root.getElementById("cam");
    const c = this._config;
    if (!this._showsCamera(e)) {
      holder.innerHTML = "";
      this._camImg = null;
      this._camFor = null;
      return;
    }
    const rot = Number(c.camera_rotation) || 0;
    const key = `${e.camera}|${c.camera_live}|${rot}|${c.camera_mirror}`;
    if (this._camFor !== key) {
      this._camFor = key;
      const tf = `rotate(${rot}deg)${c.camera_mirror ? " scaleX(-1)" : ""}`;
      holder.innerHTML = `<div class="camwrap off ${rot % 180 ? "quarter" : ""}">
        <div class="cam" style="transform:${tf}"><img alt=""></div>
        <div class="camoff"><ha-icon icon="mdi:video-off-outline"></ha-icon>${esc(tr(this._hass, "camOff"))}</div>
        <div class="cov" hidden></div></div>`;
      const wrap = holder.querySelector(".camwrap");
      const img = holder.querySelector("img");
      img.addEventListener("load", () => {
        wrap.classList.remove("off");
      });
      img.addEventListener("error", () => {
        if (!img.getAttribute("src")) return;
        wrap.classList.add("off");
        clearTimeout(this._camRetry);
        if (this._live()) {
          // MJPEG stream not available for this camera: fall back to refreshed snapshots
          this._camFallback = true;
          this._camSrc = null;
          img.removeAttribute("src");
          this._startCamTimer();
          this._loadCam(true);
        }
      });
      this._camImg = img;
      this._camSrc = null;
      this._camFallback = false;
      this._startCamTimer();
      this._loadCam(true);
    } else {
      this._loadCam(false);
    }
  }

  _live() {
    return !!this._config?.camera_live && !this._camFallback;
  }

  _startCamTimer() {
    clearInterval(this._camTimer);
    this._camTimer = null;
    if (!this.isConnected || !this._config || this._live()) return;
    const sec = Math.max(1, Number(this._config.camera_refresh) || 2);
    this._camTimer = setInterval(() => this._loadCam(true), sec * 1000);
  }

  _camUrl() {
    const s = this._hass?.states[this._e?.camera];
    const pic = s?.attributes?.entity_picture;
    if (!pic || s.state === "unavailable") return null;
    if (this._live()) return pic.replace("/api/camera_proxy/", "/api/camera_proxy_stream/");
    return `${pic}${pic.includes("?") ? "&" : "?"}t=${Date.now()}`;
  }

  /* Live: keep one running MJPEG stream (token rotation does not break it).
     Snapshots: preload the next picture and swap it in, so the image never flickers. */
  _loadCam(reload) {
    const img = this._camImg;
    if (!img || !this.isConnected) return;
    const wrap = img.closest(".camwrap");
    const url = this._camUrl();
    if (!url) {
      img.removeAttribute("src");
      this._camSrc = null;
      wrap?.classList.add("off");
      return;
    }
    if (this._live()) {
      if (reload || !this._camSrc) {
        this._camSrc = url;
        img.src = url;
      }
      return;
    }
    if ((!reload && this._camSrc) || this._camLoading) return;
    this._camLoading = true;
    const pre = new Image();
    pre.onload = () => {
      this._camLoading = false;
      this._camSrc = url;
      img.src = url;
    };
    pre.onerror = () => {
      this._camLoading = false;
      wrap?.classList.add("off");
    };
    pre.src = url;
  }

  disconnectedCallback() {
    clearTimeout(this._lockTimer);
    clearInterval(this._chartTimer);
    this._extraSig = null;
    this._unlockUntil = 0;
    clearInterval(this._camTimer);
    clearTimeout(this._camRetry);
    this._camTimer = null;
    if (this._camImg) {
      this._camImg.removeAttribute("src"); // stop the stream while the card is hidden
      this._camSrc = null;
    }
  }

  _job(e) {
    const val = (id) => num(this._hass.states[id]?.state);
    // Moonraker counts layers only if it knows the slicer; otherwise the integration works them out
    const own = val(e.totalLayer) > 0 ? null : this._hass.states[e.ownLayer];
    return {
      st: this._hass.states[e.state].state,
      pct: Math.min(100, Math.max(0, val(e.progress) ?? 0)),
      file: (this._hass.states[e.filename]?.state || "").replace(/\.gcode$/i, ""),
      thumb: this._thumbFor(e),
      cur: own ? num(own.state) : val(e.layer),
      tot: own ? num(own.attributes.total) : val(e.totalLayer),
      z: val(e.filamentUsed) === 0 ? null : num(own?.attributes.height) ?? val(e.z), // before the first line this is only where the head is parked
    };
  }

  _renderJob(e) {
    const hass = this._hass;
    if (!this._busy()) return "";
    const { st, pct, file, thumb, cur, tot, z } = this._job(e);
    const over = this._overlaid(e);
    const layer = tot && tot > 0 && cur !== null
      ? [tr(hass, "layer"), `${cur} / ${tot}`]
      : [tr(hass, "height"), z !== null && z >= 0 ? `Z ${fmt(hass, z, 2)} mm` : "–"];
    const used = num(hass.states[e.filamentUsed]?.state);
    const speed = num(hass.states[e.printSpeed]?.state);
    const items = [
      ...(over ? [] : [
        layer,
        [tr(hass, "left"), fmtDuration(hoursOf(hass, e.timeLeft))],
        [tr(hass, "eta"), fmtEta(hass, e.eta)],
      ]),
      [tr(hass, "elapsed"), fmtDuration(hoursOf(hass, e.duration))],
      [tr(hass, "used"), used !== null ? `${fmt(hass, used, 2)} m` : "–"],
      [tr(hass, "speed"), speed !== null ? `${Math.round(speed)} mm/s` : "–"],
    ];
    const btn = (id, icon, label, cls = "") =>
      id ? `<button class="act ${cls}" data-press="${esc(id)}" ${cls === "danger" ? 'data-confirm="cancel"' : ""}><ha-icon icon="${icon}"></ha-icon>${esc(label)}</button>` : "";
    return `<div class="section job ${over ? "over" : ""}">
      ${over ? "" : `<div class="jobtop">
        ${thumb ? `<img class="thumb" src="${esc(thumb)}" alt="">` : `<div class="thumb ph"><ha-icon icon="mdi:printer-3d"></ha-icon></div>`}
        <div class="jobinfo">
          <div class="file" title="${esc(file)}">${esc(file)}</div>
          <div class="bar"><div style="width:${pct}%"></div></div>
          <div class="pct">${fmt(hass, pct)} %</div>
        </div>
      </div>`}
      <div class="grid">${items.map(([k, v]) => `<div><span>${esc(k)}</span><b>${esc(v)}</b></div>`).join("")}</div>
      <div class="actions">
        ${st === "printing" ? btn(e.pauseBtn, "mdi:pause", tr(hass, "pause")) : btn(e.resumeBtn, "mdi:play", tr(hass, "resume"))}
        ${btn(e.cancelBtn, "mdi:stop", tr(hass, "cancel"), "danger")}
      </div>
      ${this._activeTab() && e.estopBtn ? `<div class="actions"><button class="act danger ghost" data-press="${esc(e.estopBtn)}" data-confirm="estop"><ha-icon icon="mdi:alert-octagon"></ha-icon>${esc(tr(hass, "estop"))}</button></div>` : ""}
    </div>`;
  }

  /* A job is running or paused */
  _busy() {
    return ["printing", "paused"].includes(this._hass?.states[this._e?.state]?.state);
  }

  /* Temperature, fan and speed controls are locked during a job until unlocked for a while */
  _locked() {
    return this._config.lock_while_printing !== false && this._busy() && !(this._unlockUntil > Date.now());
  }

  _unlock() {
    const ms = Math.max(5, Number(this._config.unlock_seconds) || 60) * 1000;
    this._unlockUntil = Date.now() + ms;
    clearTimeout(this._lockTimer);
    this._lockTimer = setTimeout(() => this._update(true), ms + 50);
  }

  _lockBtn() {
    if (this._config.lock_while_printing === false || !this._busy()) return "";
    const hass = this._hass;
    const locked = this._locked();
    return `<button class="chip lock ${locked ? "" : "open"}" data-lock="1" title="${esc(tr(hass, locked ? "unlockHint" : "unlocked"))}">
      <ha-icon icon="${locked ? "mdi:lock" : "mdi:lock-open-variant"}"></ha-icon>${esc(tr(hass, locked ? "locked" : "unlocked"))}</button>`;
  }

  /* Maintenance sensor of the integration: attribute items =
     [{key, name, interval, since, months, since_days, due}]; tapping a row opens the intervals */
  _renderMaint(e) {
    const hass = this._hass;
    const a = hass.states[e.maint]?.attributes;
    if (!Array.isArray(a?.items) || !a.items.length) return "";
    const rows = a.items
      .map((m) => {
        const every = num(m.interval) || 0;
        const since = num(m.since) || 0;
        const months = num(m.months) || 0;
        const daysAll = months * 30.44;
        const days = num(m.since_days) || 0;
        const byHours = every ? since / every : 0;
        const byDays = daysAll ? days / daysAll : 0;
        const pct = Math.min(100, Math.max(byHours, byDays) * 100);
        const rest = byDays > byHours
          ? `${fmt(hass, Math.max(0, Math.ceil(daysAll - days)))} ${tr(hass, "inDays")}`
          : `${fmt(hass, Math.max(0, Math.ceil(every - since)))} h`;
        const text = m.due ? tr(hass, "due") : `${tr(hass, "inHours")} ${rest}`;
        return `<div class="maint ${m.due ? "due" : pct >= 80 ? "soon" : ""}">
          <div class="mrow"><div class="mtap" data-maintcfg="${esc(m.key)}"><div class="hname">${esc(m.name)}</div><div class="mval">${esc(text)}</div></div>
            <button class="mdone" data-done="${esc(m.key)}" data-label="${esc(m.name)}" title="${esc(tr(hass, "done"))}"><ha-icon icon="mdi:check"></ha-icon></button></div>
          <div class="bar thin"><div style="width:${pct}%"></div></div>
        </div>`;
      })
      .join("");
    return `<div class="section"><div class="stitle">${esc(tr(hass, "maint"))}</div>${rows}</div>`;
  }

  _maintCall(action, item, extra = {}) {
    const entry = this._hass.states[this._e.maint]?.attributes?.config_entry_id;
    if (entry) this._hass.callService("moonraker_printer_card", action, { config_entry_id: entry, item, ...extra });
  }

  _askMaint(key) {
    const hass = this._hass;
    const m = hass.states[this._e.maint]?.attributes?.items?.find((x) => x.key === key);
    if (!m) return;
    const field = (key, label, v) => `<label class="dfield"><span>${esc(tr(hass, label))}</span><input type="number" min="0" step="1" inputmode="numeric" data-field="${key}" value="${esc(v ?? 0)}"></label>`;
    this._openDialog(`<form data-form="maint" data-item="${esc(m.key)}"><div class="dtitle">${esc(m.name)}</div>
      ${field("hours", "hoursInt", m.interval)}${field("months", "monthsInt", m.months)}
      <div class="fsub">${esc(tr(hass, "zeroOff"))}</div>
      <div class="actions"><button type="button" class="act plain" data-dlg="close">${esc(tr(hass, "close"))}</button>
      <button class="act">${esc(tr(hass, "save"))}</button></div></form>`);
  }

  /* Loaded spool: tapping the row opens the selection */
  _renderSpool(e) {
    const hass = this._hass;
    if (!e.spoolSelect) return "";
    const sel = hass.states[e.spoolSelect].state;
    const chosen = sel.startsWith("#");
    const a = e.spool ? hass.states[e.spool].attributes : {};
    const left = num(a.remaining_weight);
    const hex = /^#?([0-9a-f]{6})/i.exec(a.filament_color_hex || "")?.[1];
    return `<div class="section"><div class="stitle">${esc(tr(hass, "spool"))}
      <button class="chip lock" data-scan="1"><ha-icon icon="mdi:qrcode-scan"></ha-icon>&nbsp;${esc(tr(hass, "scan"))}</button></div>
      <div class="heater spool" data-more="${esc(e.spoolSelect)}">
        ${chosen && hex ? `<span class="dot" style="background:#${hex}"></span>` : `<ha-icon icon="mdi:printer-3d-nozzle${chosen ? "" : "-alert"}"></ha-icon>`}
        <div class="hname ${chosen ? "" : "bad"}">${esc(chosen ? sel : tr(hass, "noSpool"))}</div>
        ${left !== null ? `<div class="hval">${esc(tr(hass, "remaining"))} ${fmt(hass, left)} g</div>` : ""}
        <ha-icon icon="mdi:chevron-right"></ha-icon>
      </div></div>`;
  }

  _renderTemps(e) {
    const hass = this._hass;
    if (!this._config.show_temperatures || !e.heaters.length) return "";
    const off = this._locked() ? "disabled" : "";
    const rows = e.heaters
      .map((h) => {
        const t = num(hass.states[h.temp]?.state);
        const tg = num(hass.states[h.target]?.state);
        const pw = num(hass.states[h.power]?.state);
        const hot = tg && tg > 0;
        return `<div class="heater ${hot ? "hot" : ""}">
          <ha-icon icon="${h.base.startsWith("extruder") ? "mdi:printer-3d-nozzle-heat" : "mdi:radiator"}"></ha-icon>
          <div class="hname">${esc(heaterName(hass, h.base))}${pw !== null && hot ? `<small>${Math.round(pw)} %</small>` : ""}</div>
          <div class="hval">${t !== null ? t.toFixed(0) : "–"} °C</div>
          <div class="step">
            <button data-step="${esc(h.target)}" data-d="-5" ${off}>−</button>
            <span class="${off}" data-lockmore="${esc(h.target)}">${tg !== null ? tg.toFixed(0) : "–"} °C</span>
            <button data-step="${esc(h.target)}" data-d="5" ${off}>+</button>
          </div>
        </div>`;
      })
      .join("");
    const list = Array.isArray(this._config.presets) ? this._config.presets : [];
    const presets = `<div class="presets">${list.map((x, i) => `<button class="chip" data-preset="${i}" ${off}>${esc(x.name)} ${esc(x.nozzle)}/${esc(x.bed)}</button>`).join("")}
      <button class="chip" data-preset="off" ${off}><ha-icon icon="mdi:snowflake"></ha-icon>${esc(tr(hass, "cooldown"))}</button></div>`;
    return `<div class="section"><div class="stitle">${esc(tr(hass, "temps"))}${this._lockBtn()}</div>${rows}${presets}</div>`;
  }

  _renderControls(e) {
    const hass = this._hass;
    if (!this._config.show_controls) return "";
    const off = this._locked() ? "disabled" : "";
    const stepper = (id, icon, label, d, unit) => {
      if (!id) return "";
      const v = num(hass.states[id]?.state);
      return `<div class="heater">
        <ha-icon icon="${icon}"></ha-icon><div class="hname">${esc(label)}</div><div class="hval"></div>
        <div class="step"><button data-step="${esc(id)}" data-d="-${d}" ${off}>−</button>
        <span class="${off}" data-lockmore="${esc(id)}">${v !== null ? v.toFixed(0) : "–"} ${unit}</span>
        <button data-step="${esc(id)}" data-d="${d}" ${off}>+</button></div></div>`;
    };
    // Homing would move the head into the print: never during a job, not even unlocked
    const noHome = this._config.lock_while_printing !== false && this._busy();
    const btn = (id, icon, label, cls = "", confirm = "", why = "") =>
      id ? `<button class="act ${cls}" data-press="${esc(id)}" ${why ? `disabled title="${esc(why)}"` : ""} ${confirm ? `data-confirm="${confirm}"` : ""}><ha-icon icon="${icon}"></ha-icon>${esc(label)}</button>` : "";
    return `<div class="section"><div class="stitle">${esc(tr(hass, "controls"))}${this._lockBtn()}</div>
      ${stepper(e.partFan, "mdi:fan", tr(hass, "partFan"), 10, "%")}
      ${stepper(e.speedFactor, "mdi:speedometer", tr(hass, "speedFactor"), 10, "%")}
      <div class="actions">${btn(e.homeBtn, "mdi:home", tr(hass, "home"), "", "", noHome ? tr(hass, "homeLocked") : "")}${btn(e.estopBtn, "mdi:alert-octagon", tr(hass, "estop"), "danger", "estop")}</div>
    </div>`;
  }

  _renderStats(e) {
    const hass = this._hass;
    if (!this._config.show_stats || !e.jobs) return "";
    const v = (id) => {
      const s = hass.states[id];
      if (!s) return "–";
      const n = num(s.state);
      const u = s.attributes.unit_of_measurement || "";
      if (n !== null && u === "m") return `${fmt(hass, n / 1000, 2)} km`;
      if (n !== null && u === "Jobs") return `${Math.round(n)}`;
      return s.state;
    };
    const items = [
      [tr(hass, "jobs"), v(e.jobs)],
      [tr(hass, "printTime"), v(e.totalTime)],
      [tr(hass, "used"), v(e.totalFilament)],
      [tr(hass, "longest"), v(e.longest)],
    ];
    return `<div class="section"><div class="stitle">${esc(tr(hass, "stats"))}</div>
      <div class="grid four">${items.map(([k, val]) => `<div><span>${esc(k)}</span><b>${esc(val)}</b></div>`).join("")}</div></div>`;
  }

  /* Presets heat the nozzle and the main bed; "off" clears every heater */
  _heat(key) {
    const set = (id, v) => {
      const max = num(this._hass.states[id]?.attributes?.max) ?? 300;
      this._hass.callService("number", "set_value", { entity_id: id, value: Math.min(max, Math.max(0, v)) });
    };
    if (key === "off") return this._e.heaters.forEach((h) => set(h.target, 0));
    const p = this._config.presets[Number(key)];
    for (const h of this._e.heaters) {
      const v = h.base === "extruder" ? num(p?.nozzle) : h.base === "bed" ? num(p?.bed) : null;
      if (v !== null) set(h.target, v);
    }
  }

  _togglePower() {
    const hass = this._hass;
    const id = this._e.power;
    const on = hassState(hass, id) === "on";
    if (on) {
      if (this._busy()) return alert(tr(hass, "powerBusy"));
      const hot = this._e.heaters.some((h) => h.base.startsWith("extruder") && (num(hassState(hass, h.temp)) ?? 0) > 50);
      if (!confirm(tr(hass, hot ? "powerHot" : "powerOff"))) return;
    }
    hass.callService("homeassistant", on ? "turn_off" : "turn_on", { entity_id: id });
  }

  _plugCall(service, data = {}) {
    this._hass.callService("moonraker_printer_card", service,
      { config_entry_id: this._hass.states[this._e.plug].attributes.config_entry_id, ...data });
  }

  _onClick(ev) {
    const el = ev.composedPath().find((n) => n.dataset && CLICKS.some((k) => n.dataset[k]));
    if (!el) return;
    const hass = this._hass;
    const d = el.dataset;
    if (d.lock) {
      if (this._locked()) this._unlock();
      else this._unlockUntil = 0;
      this._update(true);
      return;
    }
    if (d.tab) {
      this._tab = d.tab;
      this._update(true);
      return;
    }
    if (d.files) {
      if (d.files === "more") {
        this._files.shown += FILES_STEP;
        this._loadDetails();
      } else this._loadFiles();
      this._renderExtra(true);
      return;
    }
    if (d.print) return this._askPrint(this._files.list[Number(d.print)]);
    if (d.dlg) return d.dlg === "print" ? this._startPrint() : this._closeDialog();
    if (d.scan) return this._root.querySelector("moonraker-spool-dialog").scan(() => this._hass, this._e.spoolSelect);
    if (d.maintcfg) return this._askMaint(d.maintcfg);
    if (d.power) return this._togglePower();
    if (d.plug) return this._plugCall(d.plug);
    if (d.sens) return hass.callService("select", "select_option", { entity_id: this._e.sensitivity, option: d.sens });
    if (d.spok) {
      hass.callService("moonraker_printer_card", "ignore_warning",
        { config_entry_id: hass.states[this._e.spaghetti].attributes.config_entry_id });
      return;
    }
    if (d.step || d.lockmore || d.preset) {
      if (this._locked()) return;
      if (this._busy()) this._unlock(); // using a control extends the unlocked time
    }
    if (d.preset) return this._heat(d.preset);
    if (d.done) {
      if (!confirm(`${d.label}: ${tr(hass, "confirmDone")}`)) return;
      this._maintCall("maintenance_done", d.done);
    } else if (d.press) {
      if (d.press === this._e.homeBtn && this._config.lock_while_printing !== false && this._busy()) return;
      if (d.confirm === "cancel" && !confirm(tr(hass, "confirmCancel"))) return;
      if ((d.confirm === "fw" || d.confirm === "shutdown") && (this._busy() || !confirm(tr(hass, d.confirm === "fw" ? "confirmFw" : "confirmShutdown")))) return;
      if (d.confirm === "estop" && !confirm(tr(hass, "confirmEstop"))) return;
      hass.callService("button", "press", { entity_id: d.press });
    } else if (d.toggle) {
      hass.callService("switch", "toggle", { entity_id: d.toggle });
    } else if (d.step) {
      const s = hass.states[d.step];
      const cur = num(s?.state) ?? 0;
      const min = num(s?.attributes?.min) ?? 0;
      const max = num(s?.attributes?.max) ?? 1000;
      const val = Math.min(max, Math.max(min, Math.round((cur + Number(d.d)) / 5) * 5));
      hass.callService("number", "set_value", { entity_id: d.step, value: val });
    } else if (d.more || d.lockmore) {
      this.dispatchEvent(new CustomEvent("hass-more-info", { detail: { entityId: d.more || d.lockmore }, bubbles: true, composed: true }));
    }
  }
}

const STYLE = `
ha-card { overflow: hidden; }
.warn { padding: 16px; color: var(--warning-color); }
.head { display: flex; align-items: center; gap: 12px; padding: 12px 16px; }
.logo { --mdc-icon-size: 32px; color: var(--primary-color); }
.title { flex: 1; min-width: 0; }
.name { font-size: 1.15em; font-weight: 500; }
.state { font-size: .9em; color: var(--secondary-text-color); }
.s-printing { color: var(--success-color, #4caf50); }
.s-paused { color: var(--warning-color, #ff9800); }
.s-error, .s-cancelled { color: var(--error-color, #f44336); }
.chips { display: flex; gap: 6px; }
.chip { display: inline-flex; align-items: center; gap: 2px; border: 1px solid var(--divider-color); border-radius: 18px;
  padding: 4px 8px; background: none; color: var(--secondary-text-color); cursor: pointer; font: inherit; }
.chip.on { color: var(--state-light-active-color, #ffc107); border-color: currentColor; }
.chip.bad { color: var(--error-color); border-color: currentColor; }
.camwrap { position: relative; overflow: hidden; background: #000; }
.cam img { display: block; width: 100%; min-height: 120px; object-fit: contain; }
.camwrap.off .cam { visibility: hidden; height: 0; }
.camoff { display: none; }
.camwrap.off .camoff { display: flex; align-items: center; justify-content: center; gap: 8px; min-height: 160px; color: #bbb; }
.thumb.ph { display: flex; align-items: center; justify-content: center; color: var(--secondary-text-color); --mdc-icon-size: 36px; }
.camwrap.quarter .cam { aspect-ratio: 1; }
.cam { transform-origin: center; }
.cov { position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: space-between; pointer-events: none; color: #fff; text-shadow: 0 1px 3px #000; }
.cov[hidden] { display: none; }
.covtop { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; padding: 10px 12px 20px; background: linear-gradient(rgba(0,0,0,.65), transparent); }
.covhead { min-width: 0; }
.covstate { font-weight: 600; color: #fff; }
.covstate i, .covspool i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; background: var(--success-color, #4caf50); }
.covstate.s-paused i { background: var(--warning-color, #ff9800); }
.covspool i { box-shadow: 0 0 0 1px rgba(255,255,255,.7); }
.covfile { font-size: .85em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.covthumb { flex: none; width: 56px; height: 56px; object-fit: contain; border-radius: 8px; background: rgba(0,0,0,.55); }
.covdata { display: flex; flex-wrap: wrap; align-items: center; gap: 2px 14px; margin-top: auto; padding: 24px 12px 8px; font-size: .95em; background: linear-gradient(transparent, rgba(0,0,0,.8)); }
.covdata b { font-size: 1.6em; line-height: 1.2; }
.covdata small { font-size: .6em; font-weight: 400; }
.covdata span { display: inline-flex; align-items: center; white-space: nowrap; }
.covdata ha-icon { --mdc-icon-size: 18px; margin-right: 4px; }
.covdata .covspool { margin-left: auto; }
.covbar { height: 5px; background: rgba(255,255,255,.25); }
.covbar div { height: 100%; background: var(--primary-color); transition: width .5s; }
.job.over .grid { margin-top: 0; grid-template-columns: repeat(3, 1fr); }
.camwrap.off .camoff:has(+ .cov:not([hidden])) { min-height: 200px; }
.section { padding: 12px 16px; border-top: 1px solid var(--divider-color); }
.stitle { font-size: .8em; text-transform: uppercase; letter-spacing: .05em; color: var(--secondary-text-color); margin-bottom: 8px; }
.jobtop { display: flex; gap: 12px; align-items: center; }
.thumb { width: 72px; height: 72px; object-fit: contain; border-radius: 8px; background: var(--secondary-background-color); }
.jobinfo { flex: 1; min-width: 0; }
.file { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 500; }
.bar { height: 10px; border-radius: 5px; background: var(--secondary-background-color); margin: 8px 0 4px; overflow: hidden; }
.bar div { height: 100%; background: var(--primary-color); border-radius: 5px; transition: width .5s; }
.pct { font-size: 1.4em; font-weight: 500; }
.grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 12px; }
.grid.four { grid-template-columns: repeat(4, 1fr); margin-top: 0; }
.grid div { display: flex; flex-direction: column; min-width: 0; }
.grid span { font-size: .78em; color: var(--secondary-text-color); }
.grid b { font-weight: 500; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
@media (max-width: 420px) { .grid { grid-template-columns: repeat(2, 1fr); } .grid.four { grid-template-columns: repeat(2, 1fr); } }
.actions { display: flex; gap: 8px; margin-top: 12px; }
.act { flex: 1; display: inline-flex; justify-content: center; align-items: center; gap: 6px; padding: 10px; border-radius: 10px;
  border: 0; cursor: pointer; font: inherit; color: var(--text-primary-color, #fff); background: var(--primary-color); }
.act.danger { background: var(--error-color, #f44336); }
.heater { display: flex; align-items: center; gap: 10px; padding: 4px 0; }
.heater ha-icon { color: var(--secondary-text-color); }
.heater.hot ha-icon { color: var(--state-climate-heat-color, #ff8100); }
.hname { flex: 1; min-width: 0; }
.hname.bad { color: var(--warning-color, #ff9800); }
.spool { cursor: pointer; }
.tabs { display: flex; border-top: 1px solid var(--divider-color); border-bottom: 1px solid var(--divider-color); }
.tab { flex: 1; min-width: 0; position: relative; display: flex; flex-direction: column; align-items: center; gap: 2px; padding: 8px 2px; border: 0;
  border-bottom: 2px solid transparent; background: none; color: var(--secondary-text-color); font: inherit; font-size: .78em; cursor: pointer; --mdc-icon-size: 22px; }
.tab.sel { color: var(--primary-color); border-bottom-color: var(--primary-color); }
.badge { position: absolute; top: 4px; left: calc(50% + 8px); min-width: 16px; line-height: 16px; border-radius: 8px; font-style: normal; font-size: 11px;
  background: var(--error-color, #f44336); color: #fff; }
.tabs ~ #body .section:first-child, #cam:empty ~ #body .section:first-child { border-top: 0; }
.presets { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 10px; }
.chip.good { color: var(--success-color, #4caf50); border-color: currentColor; }
.actions.first { margin-top: 0; }
.act.plain { background: var(--secondary-background-color); color: var(--primary-text-color); }
.act.ghost { background: none; border: 1px solid var(--error-color, #f44336); color: var(--error-color, #f44336); }
.pnote { display: flex; align-items: center; gap: 10px; }
.pnote span { flex: 1; min-width: 0; overflow-wrap: anywhere; }
.pnote.alarm { color: var(--error-color, #f44336); font-weight: 600; }
.watch { display: flex; align-items: center; gap: 8px; margin-top: -4px; padding: 0 16px 14px; font-size: 0.85em; color: var(--secondary-text-color); }
.spmore { margin-top: 10px; }
.spmore .swrow { padding: 7px 0; }
.spnote { font-size: .85em; color: var(--secondary-text-color); margin: 6px 0 0 30px; }
.spsens { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 12px 0 0 30px; }
.spsens span { flex: 1; min-width: 100px; }
.spsens span { flex: 1 0 100%; }
.spsens .chip { flex: 1; justify-content: center; padding: 7px 4px; }
.watch ha-icon { --mdc-icon-size: 18px; flex: none; }
.swrow { display: flex; align-items: center; gap: 10px; width: 100%; padding: 4px 0; border: 0; background: none; color: inherit; font: inherit; cursor: pointer; text-align: left; }
.swrow span { flex: 1; }
.sw { width: 36px; height: 20px; border-radius: 10px; background: var(--divider-color); position: relative; transition: background .15s; }
.sw::after { content: ""; position: absolute; top: 3px; left: 3px; width: 14px; height: 14px; border-radius: 50%; background: #fff; transition: left .15s; }
.sw.on { background: var(--primary-color); }
.sw.on::after { left: 19px; }
.note, .fsub { color: var(--secondary-text-color); font-size: .88em; }
.frow { display: flex; align-items: center; gap: 10px; padding: 7px 0; border-top: 1px solid var(--divider-color); }
.stitle + .frow { border-top: 0; }
.fmain { flex: 1; min-width: 0; }
.grid.sys { grid-template-columns: repeat(2, 1fr); margin-top: 0; }
.grid.sys div { cursor: pointer; }
.con { display: flex; gap: 8px; margin-bottom: 6px; }
.con .act { flex: none; }
.con input, .dfield input { flex: 1; min-width: 0; padding: 9px 10px; border-radius: 8px; border: 1px solid var(--divider-color); font: inherit; font-size: 16px;
  background: var(--secondary-background-color); color: var(--primary-text-color); }
dialog { width: min(420px, calc(100vw - 32px)); box-sizing: border-box; border: 0; border-radius: 16px; padding: 20px; background: var(--card-background-color, #fff); color: var(--primary-text-color); }
dialog::backdrop { background: rgba(0, 0, 0, .5); }
.dtitle { font-size: 1.15em; font-weight: 500; margin-bottom: 8px; }
.camwrap.ask { margin-top: 12px; border-radius: 10px; }
.bedok { display: flex; align-items: center; gap: 10px; margin-top: 14px; padding: 6px 0; cursor: pointer; }
.bedok input { width: 22px; height: 22px; margin: 0; accent-color: var(--primary-color); flex: none; }
.dfile { overflow-wrap: anywhere; margin-bottom: 4px; }
.dwarn { display: flex; align-items: center; gap: 8px; margin-top: 10px; color: var(--warning-color, #ff9800); }
.dfield { display: flex; align-items: center; gap: 12px; margin: 10px 0; }
.dfield span { flex: 1; }
.dfield input { flex: none; width: 90px; }
#chart svg { display: block; width: 100%; touch-action: pan-y; }
#chart text { font-size: 9px; fill: var(--secondary-text-color); }
.gl { stroke: var(--divider-color); stroke-width: 1; }
.cross { stroke: var(--secondary-text-color); stroke-width: 1; }
.ln { fill: none; stroke-width: 2; stroke-linejoin: round; stroke: var(--c); }
.key { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 5px; background: var(--c); }
.s1 { --c: #eb6834; } .s2 { --c: #2a78d6; } .s3 { --c: #1baf7a; }
.legend { display: flex; flex-wrap: wrap; gap: 4px 14px; margin-top: 6px; font-size: .88em; }
.legend .lt { margin-left: auto; color: var(--secondary-text-color); }
.mtap { flex: 1; min-width: 0; display: flex; align-items: center; gap: 10px; cursor: pointer; }
.stitle { display: flex; align-items: center; justify-content: space-between; min-height: 30px; }
.lock { font-size: 1em; text-transform: none; letter-spacing: 0; --mdc-icon-size: 18px; }
.lock.open { color: var(--warning-color, #ff9800); border-color: currentColor; }
button:disabled, span.disabled { opacity: .4; cursor: not-allowed; }
.maint { padding: 4px 0; }
.mrow { display: flex; align-items: center; gap: 10px; }
.mval { color: var(--secondary-text-color); white-space: nowrap; }
.mdone { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--divider-color); background: none;
  color: var(--primary-text-color); cursor: pointer; --mdc-icon-size: 18px; padding: 0; }
.bar.thin { height: 5px; margin: 4px 0; }
.maint.soon .bar div { background: var(--warning-color, #ff9800); }
.maint.due .bar div { background: var(--error-color, #f44336); }
.maint.due .mval { color: var(--error-color, #f44336); font-weight: 500; }
.dot { width: 22px; height: 22px; flex: none; border-radius: 50%; border: 1px solid var(--divider-color); box-sizing: border-box; }
.srow { display: flex; align-items: center; gap: 10px; width: 100%; padding: 8px 0; border: 0; border-top: 1px solid var(--divider-color); background: none;
  color: var(--primary-text-color); font: inherit; text-align: left; cursor: pointer; }
.srow:disabled { opacity: 1; cursor: default; }
.srow .hname, .srowh .hname { overflow-wrap: anywhere; }
.stitle + .srow, .prow .srow, .stitle + .prow { border-top: 0; }
.prow { display: flex; align-items: center; gap: 10px; border-top: 1px solid var(--divider-color); }
.prow .srow { flex: 1; min-width: 0; }
.prow .mdone { flex: none; }
.srowh { display: flex; align-items: center; gap: 10px; }
.section.first { border-top: 0; }
.gap { margin-top: 16px; margin-bottom: 0; }
.pick { margin-top: 10px; }
.hint { margin-top: 6px; }
.chip.sel { color: var(--primary-color); border-color: currentColor; }
.tools { margin: 0 0 8px; }
.lay { display: flex; align-items: center; gap: 8px; margin: 0 0 8px; color: var(--secondary-text-color); }
.lay select { flex: 1; min-width: 0; padding: 8px 10px; border-radius: 8px; border: 1px solid var(--divider-color); font: inherit; font-size: 16px;
  background: var(--secondary-background-color); color: var(--primary-text-color); }
.tick { color: var(--primary-color); }
.srow .mval ha-icon { --mdc-icon-size: 16px; }
dialog:focus { outline: none; }
dialog { max-height: calc(100dvh - 32px); overflow-y: auto; }
#list { max-height: 45vh; overflow-y: auto; }
.hname small { margin-left: 6px; color: var(--secondary-text-color); }
.hval { font-weight: 500; min-width: 56px; text-align: right; }
.step { display: flex; align-items: center; gap: 4px; }
.step span { min-width: 58px; text-align: center; cursor: pointer; color: var(--secondary-text-color); }
.step button { width: 32px; height: 32px; border-radius: 50%; border: 1px solid var(--divider-color); background: none;
  color: var(--primary-text-color); cursor: pointer; font-size: 18px; line-height: 1; }
`;

/* ---------------- Editor ---------------- */
class MoonrakerPrinterCardEditor extends HTMLElement {
  setConfig(config) {
    this._config = { ...config };
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    if (this._form) this._form.hass = hass;
    else this._render();
  }

  _schema() {
    return [
      { name: "device_id", selector: { device: { integration: "moonraker" } } },
      { name: "prefix", selector: { text: {} } },
      { name: "name", selector: { text: {} } },
      { name: "camera", selector: { entity: { domain: "camera" } } },
      { name: "power_entity", selector: { entity: { domain: "switch" } } },
      { name: "layout", selector: { select: { mode: "dropdown", options: ["tabs", "list"] } } },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "camera_rotation", selector: { select: { mode: "dropdown", options: ["0", "90", "180", "270"] } } },
          { name: "camera_mirror", selector: { boolean: {} } },
          { name: "show_camera", selector: { boolean: {} } },
          { name: "camera_live", selector: { boolean: {} } },
          { name: "camera_overlay", selector: { boolean: {} } },
          { name: "camera_refresh", selector: { number: { min: 1, max: 60, step: 1, mode: "box", unit_of_measurement: "s" } } },
          { name: "show_temperatures", selector: { boolean: {} } },
          { name: "show_controls", selector: { boolean: {} } },
          { name: "show_stats", selector: { boolean: {} } },
          { name: "lock_while_printing", selector: { boolean: {} } },
          { name: "unlock_seconds", selector: { number: { min: 5, max: 600, step: 5, mode: "box", unit_of_measurement: "s" } } },
        ],
      },
    ];
  }

  _render() {
    if (!this._hass || !this._config) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.computeLabel = (s) =>
        ({
          device_id: tr(this._hass, "edDevice"),
          prefix: tr(this._hass, "edPrefix"),
          name: tr(this._hass, "edName"),
          camera: tr(this._hass, "edCamera"),
          power_entity: tr(this._hass, "edPower"),
          layout: tr(this._hass, "edLayout"),
          lock_while_printing: tr(this._hass, "edLock"),
          unlock_seconds: tr(this._hass, "edUnlock"),
          camera_rotation: tr(this._hass, "edRotate"),
          camera_mirror: tr(this._hass, "edFlip"),
          show_camera: tr(this._hass, "edShowCam"),
          camera_live: tr(this._hass, "edLive"),
          camera_overlay: tr(this._hass, "edOverlay"),
          camera_refresh: tr(this._hass, "edRefresh"),
          show_temperatures: tr(this._hass, "edShowTemps"),
          show_controls: tr(this._hass, "edShowControls"),
          show_stats: tr(this._hass, "edShowStats"),
        })[s.name] ?? s.name;
      this._form.addEventListener("value-changed", (ev) => {
        const cfg = { ...ev.detail.value };
        if (cfg.camera_rotation !== undefined) cfg.camera_rotation = Number(cfg.camera_rotation);
        for (const k of Object.keys(cfg)) if (cfg[k] === "" || cfg[k] === undefined) delete cfg[k];
        this._config = cfg;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: cfg }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    this._form.hass = this._hass;
    this._form.schema = this._schema();
    this._form.data = {
      camera_rotation: "0", camera_mirror: false, show_camera: true, camera_live: true, camera_overlay: true,
      show_temperatures: true, show_controls: true, show_stats: true, lock_while_printing: true, unlock_seconds: 60, layout: "tabs",
      ...this._config,
      ...(this._config.camera_rotation !== undefined ? { camera_rotation: String(this._config.camera_rotation) } : {}),
    };
  }
}

/* ---------------- Spools by QR label ---------------- */

/* Spool number from a label: Spoolman address (".../spool/show/5") or Spoolman's own code ("web+spoolman:s-5") */
function spoolFromCode(text) {
  const found = /\/spool\/show\/(\d+)\/?(?:[?#].*)?$/.exec(text) || /^web\+spoolman:s-(\d+)$/i.exec(text);
  return found ? Number(found[1]) : null;
}

/* The companion app scans with its own camera view. Cards have no official access to it, so this
   listens on the connection between the app and the frontend, only for the duration of a scan. */
let stopScan = null;
function scanCode(hass, onCode, onAbort) {
  const app = hass.auth?.external;
  if (!app?.config?.hasBarCodeScanner || typeof app.receiveMessage !== "function") return false;
  stopScan?.();
  const stop = () => {
    delete app.receiveMessage;
    stopScan = null;
  };
  const receive = app.receiveMessage;
  app.receiveMessage = function (msg) {
    receive.call(app, msg); // the frontend acknowledges the message
    if (msg?.command === "bar_code/aborted") {
      stop();
      app.fireMessage({ type: "bar_code/close" });
      onAbort(msg.payload?.reason);
    } else if (msg?.command === "bar_code/scan_result") {
      const id = spoolFromCode(String(msg.payload?.rawValue ?? ""));
      if (id === null) {
        app.fireMessage({ type: "bar_code/notify", payload: { message: tr(hass, "notSpool") } });
        return;
      }
      stop();
      app.fireMessage({ type: "bar_code/close" });
      onCode(id);
    }
  };
  stopScan = stop;
  app.fireMessage({
    type: "bar_code/scan",
    payload: { title: tr(hass, "scan"), description: tr(hass, "scanHint"), alternative_option_label: tr(hass, "fromList") },
  });
  return true;
}

/* Spools from the Spoolman integration and from the Snapmaker U1 card */
function allSpools(hass) {
  const spools = new Map();
  for (const [id, s] of Object.entries(hass.states)) {
    if (!id.startsWith("sensor.")) continue;
    const a = s.attributes;
    for (const x of a.spoolman?.spools || []) {
      if (x.id && !x.archived) {
        spools.set(x.id, { left: num(x.remaining_weight), location: x.location, material: x.material, name: x.name, vendor: x.vendor, color: x.color, ...spools.get(x.id) });
      }
    }
    if (Number.isInteger(a.id) && a.filament_id != null && a.remaining_weight !== undefined && !a.archived) {
      spools.set(a.id, { ...spools.get(a.id), left: num(a.remaining_weight), location: a.location, material: a.filament_material,
        name: a.filament_name, vendor: a.filament_vendor_name, color: a.filament_color_hex, registered: a.registered, own: true });
    }
  }
  return new Map([...spools].sort((a, b) => a[0] - b[0]));
}

/* Button of the integration that prints the label of a spool */
function labelButton(hass, id) {
  return Object.keys(hass.states).find((e) => e.startsWith("button.") && hass.states[e].attributes.label_spool_id === id);
}

function spoolText(id, s) {
  const name = s?.name && s?.material && s.name.toUpperCase().startsWith(s.material.toUpperCase()) ? s.name : [s?.material, s?.name].filter(Boolean).join(" ");
  return `#${id}${name ? ` ${name}` : ""}${s?.vendor ? ` (${s.vendor})` : ""}`;
}

function spoolDot(s) {
  const hex = /^#?([0-9a-f]{6})/i.exec(s?.color || "")?.[1];
  return `<span class="dot" style="background:${hex ? `#${hex}` : "none"}"></span>`;
}

/* Where a spool can sit: printers of this integration and the heads of a Snapmaker U1 */
function spoolPlaces(hass) {
  const places = [];
  const deviceName = (id, fallback) => {
    const dev = hass.devices?.[hass.entities?.[id]?.device_id];
    return dev?.name_by_user || dev?.name || fallback;
  };
  for (const [id, s] of Object.entries(hass.states)) {
    const a = s.attributes;
    if (id.startsWith("select.") && a.printer_prefix) {
      if (["unavailable", "unknown"].includes(s.state)) continue;
      const print = hassState(hass, `sensor.${a.printer_prefix}_current_print_state`);
      places.push({
        key: id, printer: id, kind: "select", name: deviceName(id, a.printer_prefix.replace(/_/g, " ")),
        spool: Number(/^#(\d+) /.exec(s.state)?.[1]) || null, print,
      });
    } else if (id.startsWith("sensor.") && a.entry_id && a.spoolman?.slots && Array.isArray(a.slots)) {
      for (const slot of a.slots) {
        places.push({
          key: `${id}/${slot.index}`, printer: id, kind: "u1", entry: a.entry_id, slot: slot.index + 1,
          name: `${deviceName(id, "Snapmaker U1")}, ${tr(hass, "head")} ${slot.index + 1}`,
          spool: a.spoolman.slots[slot.index]?.id || null, print: a.print_state,
        });
      }
    }
  }
  return places.map((p) => ({ ...p, busy: ["printing", "paused"].includes(p.print) }));
}

/* id = null takes the spool off */
function assignSpool(hass, place, id) {
  if (place.kind === "u1") {
    return hass.callService("snapmaker_u1_card", "set_spool", { slot: place.slot, spool_id: id || 0, config_entry_id: place.entry });
  }
  const options = hass.states[place.key]?.attributes.options || [];
  const option = id ? options.find((o) => o.startsWith(`#${id} `)) : options[0];
  if (!option) return Promise.reject(new Error(`#${id} ${tr(hass, "unknownSpool")}`));
  return hass.callService("select", "select_option", { entity_id: place.key, option });
}

/* Dialog after a scan: load, unload, location, empty */
class MoonrakerSpoolDialog extends HTMLElement {
  connectedCallback() {
    if (this._root) return;
    this._root = this.attachShadow({ mode: "open" });
    this._root.innerHTML = `<style>${STYLE}</style><dialog tabindex="-1" autofocus></dialog>`; // focus on the dialog, not on its first button
    this._dlg = this._root.querySelector("dialog");
    this._root.addEventListener("click", (e) => this._onClick(e));
    this._root.addEventListener("submit", (e) => {
      e.preventDefault();
      this._saveLocation();
    });
    this._root.addEventListener("input", (e) => {
      if (e.target.name === "search") this._list(e.target.value);
    });
  }

  disconnectedCallback() {
    if (this._scanning) stopScan?.();
    this._scanning = false;
  }

  /* getHass instead of hass: the states change while the dialog is open.
     target = key of the place when it is already clear where the spool goes */
  scan(getHass, target = null) {
    this._get = getHass;
    this._target = target;
    this._dlg.close();
    this._scanning = scanCode(getHass(), (id) => {
      this._scanning = false;
      this.show(getHass, id, target);
    }, (reason) => {
      this._scanning = false;
      if (reason === "alternative_options") this._pick(false);
    });
    if (!this._scanning) this._pick(true);
  }

  _t(key) {
    return tr(this._get(), key);
  }

  /* Text with {names} replaced */
  _fill(key, values) {
    return this._t(key).replace(/\{(\w+)\}/g, (_, name) => values[name]);
  }

  _open(html) {
    this._dlg.innerHTML = html;
    if (!this._dlg.open) this._dlg.showModal();
    this._dlg.focus();
  }

  _buttons(...list) {
    return `<div class="actions">${list.map(([go, label, plain]) =>
      `<button type="button" class="act ${plain ? "plain" : ""}" data-go="${go}">${esc(label)}</button>`).join("")}</div>`;
  }

  _pick(noScanner) {
    this._open(`<div class="dtitle">${esc(this._t("choose"))}</div>
      ${noScanner ? `<div class="note">${esc(this._t("noScanner"))}</div>` : ""}
      <div class="con pick"><input name="search" placeholder="${esc(this._t("search"))}" autocomplete="off"></div>
      <div id="list"></div>${this._buttons(["close", this._t("close"), true])}`);
    this._list("");
  }

  _list(filter) {
    const words = filter.toLowerCase().split(/\s+/).filter(Boolean);
    this._root.getElementById("list").innerHTML = [...allSpools(this._get())]
      .filter(([id, s]) => words.every((w) => spoolText(id, s).toLowerCase().includes(w)))
      .map(([id, s]) => this._row(`spool:${id}`, spoolDot(s), spoolText(id, s), this._left(s))).join("");
  }

  _row(go, icon, text, value = "") {
    return `<button type="button" class="srow" data-go="${esc(go)}">${icon}<span class="hname">${esc(text)}</span>
      <span class="mval">${esc(value)}</span></button>`;
  }

  _left(s) {
    return s?.left == null ? "" : `${fmt(this._get(), s.left)} g`;
  }

  show(getHass, id, target = null) {
    this._get = getHass;
    this._target = target;
    this._id = id;
    const hass = getHass();
    const spools = allSpools(hass);
    const spool = spools.get(id);
    const again = ["scan", this._t("scanNext"), true];
    const close = ["close", this._t("close"), true];
    if (!spool) {
      this._open(`<div class="dtitle">#${id}</div><div class="note">#${id} ${esc(this._t("unknownSpool"))}</div>${this._buttons(again, close)}`);
      return;
    }
    const places = spoolPlaces(hass);
    const here = places.filter((p) => p.spool === id);
    const fixed = places.find((p) => p.key === target);
    const free = fixed ? [] : places.filter((p) => p.spool !== id);
    const plan = fixed && fixed.spool !== id ? this._plan(target) : null;
    const patch = spool.own && hass.services?.spoolman?.patch_spool;
    const known = [...new Set([...spools.values()].map((s) => s.location).filter(Boolean))].sort();
    this._open(`<div class="dtitle srowh">${spoolDot(spool)}<span class="hname">${esc(spoolText(id, spool))}</span></div>
      <div class="fsub">${[spool.left == null ? "" : `${this._t("remaining")} ${this._left(spool)}`, here.length ? `${this._t("isOn")} ${here.map((p) => p.name).join(" + ")}` : ""].filter(Boolean).map(esc).join(" · ")}</div>
      ${plan ? (plan.refuse ? this._note(plan.refuse) : `${plan.notes.map((n) => this._note(n)).join("")}
        ${this._buttons([`now:${target}`, this._fill("putHere", { place: fixed.name })])}`) : ""}
      ${free.length ? `<div class="stitle gap">${esc(this._t("putOn"))}</div>` : ""}
      ${free.map((p) => this._row(`load:${p.key}`, '<ha-icon icon="mdi:printer-3d-nozzle"></ha-icon>', p.name, p.spool ? `#${p.spool}` : this._t("empty"))).join("")}
      ${here.length && !plan?.refuse ? `${this._buttons(["unload", this._takeOff(here), Boolean(plan)])}<div class="note hint">${esc(this._t("takeOffHint"))}</div>` : ""}
      ${patch ? `<form><div class="stitle gap">${esc(this._t("location"))}</div><div class="con"><input name="location" maxlength="64" list="known" autocomplete="off" value="${esc(spool.location || "")}">
        <datalist id="known">${known.map((l) => `<option value="${esc(l)}"></option>`).join("")}</datalist><button class="act plain">${esc(this._t("save"))}</button></div></form>
        ${this._buttons(["empty", this._t("spoolEmpty"), true])}` : ""}
      ${labelButton(hass, id) ? this._buttons(["label", this._t("label"), true]) : ""}
      ${this._buttons(again, close)}`);
  }

  _note(text) {
    return `<div class="dwarn"><ha-icon icon="mdi:alert"></ha-icon><span>${esc(text)}</span></div>`;
  }

  _ask(title, notes, run) {
    this._job = run;
    this._open(`<div class="dtitle">${esc(title)}</div>
      ${notes.map((n) => this._note(n)).join("")}
      ${this._buttons([`spool:${this._id}`, this._t("back"), true], ["run", this._t("ok")])}`);
  }

  _refuse(title, note) {
    this._open(`<div class="dtitle">${esc(title)}</div>${this._note(note)}
      ${this._buttons([`spool:${this._id}`, this._t("back"), true])}`);
  }

  async _run(job) {
    if (this._working) return; // no second tap while the first one is under way
    this._working = true;
    let text;
    let ok = true;
    try {
      text = await job(this._get());
    } catch (err) {
      ok = false;
      text = `${this._t("failed")}: ${err?.message || err}`;
    }
    this._working = false;
    this._open(`<div class="dtitle srowh"><ha-icon icon="mdi:${ok ? "check-circle" : "alert"}"></ha-icon><span class="hname">${esc(text)}</span></div>
      ${this._buttons(["scan", this._t("scanNext"), true], ["close", this._t("close")])}`);
  }

  _takeOff(places) {
    return this._fill("takeOff", { place: places.map((p) => p.name).join(" + ") });
  }

  _label() {
    return spoolText(this._id, allSpools(this._get()).get(this._id));
  }

  /* What loading on a place means: notes to confirm, or the reason why it is refused */
  _plan(key) {
    const hass = this._get();
    const id = this._id;
    const label = this._label();
    const places = spoolPlaces(hass);
    const place = places.find((p) => p.key === key);
    if (!place) return null;
    const title = `${label} → ${place.name}`;
    // Heads of the same U1: the U1 integration takes the spool off the other head itself
    const others = places.filter((p) => p.spool === id && p.key !== key);
    const elsewhere = others.filter((p) => p.printer !== place.printer);
    if (elsewhere.some((p) => p.busy)) return { title, notes: [], refuse: this._t("inPrint") };
    const notes = [];
    if (place.spool) notes.push(this._fill("askSwap", { old: spoolText(place.spool, allSpools(hass).get(place.spool)), place: place.name }));
    if (others.length) notes.push(this._fill("askMove", { place: others.map((p) => p.name).join(" + ") }));
    if (place.busy) notes.push(this._t(place.kind === "u1" && place.spool ? "splitMove" : place.print === "paused" ? "pauseMove" : "printMove"));
    const run = async (now) => {
      for (const p of elsewhere) await assignSpool(now, p, null);
      await assignSpool(now, place, id);
      return `${label} ${this._t("doneOn")} ${place.name}`;
    };
    return { title, notes, run };
  }

  _load(key, confirmed) {
    const plan = this._plan(key);
    if (!plan) return undefined;
    if (plan.refuse) return this._refuse(plan.title, plan.refuse);
    return plan.notes.length && !confirmed ? this._ask(plan.title, plan.notes, plan.run) : this._run(plan.run);
  }

  _unload(archive) {
    const label = this._label();
    const id = this._id;
    const here = spoolPlaces(this._get()).filter((p) => p.spool === id);
    const title = archive ? `${label}: ${this._t("spoolEmpty")}` : `${label}: ${this._takeOff(here)}`;
    if (archive && here.some((p) => p.busy)) return this._refuse(title, this._t("inPrint"));
    const run = async (now) => {
      for (const p of here) await assignSpool(now, p, null);
      if (archive) await now.callService("spoolman", "patch_spool", { id, archived: true });
      return `${label} ${this._t(archive ? "doneEmpty" : "doneOff")}`;
    };
    const notes = archive ? [this._t("askEmpty")] : here.some((p) => p.busy && p.kind === "select") ? [this._t("printOff")] : [];
    return notes.length ? this._ask(title, notes, run) : this._run(run);
  }

  _saveLocation() {
    const id = this._id;
    const location = this._root.querySelector("input[name=location]").value.trim();
    this._run(async (hass) => {
      await hass.callService("spoolman", "patch_spool", { id, location });
      return `${this._t("doneLoc")} ${location || "–"}`;
    });
  }

  /* Printing takes a while: show that it is under way, so that nobody taps twice */
  _printLabel() {
    const label = this._label();
    const entity_id = labelButton(this._get(), this._id);
    if (!entity_id || this._working) return;
    this._open(`<div class="dtitle srowh"><ha-icon icon="mdi:printer-pos"></ha-icon><span class="hname">${esc(this._t("labelRun"))}</span></div>
      <div class="note">${esc(label)}</div>`);
    this._run(async (hass) => {
      await hass.callService("button", "press", { entity_id });
      return `${this._t("labelDone")} ${label}`;
    });
  }

  _onClick(ev) {
    const go = ev.composedPath().find((n) => n.dataset?.go)?.dataset.go;
    if (!go) return;
    const [what, ...rest] = go.split(":");
    if (what === "close") this._dlg.close();
    else if (what === "scan") this.scan(this._get, this._target);
    else if (what === "spool") this.show(this._get, Number(rest[0]), this._target);
    else if (what === "load") this._load(rest.join(":"));
    else if (what === "now") this._load(rest.join(":"), true);
    else if (what === "unload") this._unload(false);
    else if (what === "empty") this._unload(true);
    else if (what === "label") this._printLabel();
    else if (what === "run") this._run(this._job);
  }
}

/* Small card for any dashboard, for example next to the Snapmaker U1 card */
class MoonrakerSpoolScanCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = config || {};
    this._sig = null;
    if (this._hass) this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  connectedCallback() {
    if (this._root) return;
    this._root = this.attachShadow({ mode: "open" });
    this._root.innerHTML = `<style>${STYLE}</style><ha-card><div class="section first"></div></ha-card><moonraker-spool-dialog></moonraker-spool-dialog>`;
    this._root.querySelector("ha-card").addEventListener("click", (e) => {
      const d = e.target.closest?.("[data-scan], [data-place], [data-open]")?.dataset;
      const dialog = this._root.querySelector("moonraker-spool-dialog");
      if (d?.scan) dialog.scan(() => this._hass);
      else if (d?.place) dialog.scan(() => this._hass, d.place);
      else if (d?.open) dialog.show(() => this._hass, Number(d.open));
    });
    if (this._hass) this._render();
  }

  getCardSize() {
    return 3;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _render() {
    if (!this._root || !this._config) return;
    const hass = this._hass;
    const spools = allSpools(hass);
    const places = spoolPlaces(hass);
    const html = `<div class="stitle">${esc(this._config.title || tr(hass, "places"))}</div>
      ${places.map((p) => {
        const s = spools.get(p.spool);
        const left = s?.left == null ? "" : `${fmt(hass, s.left)} g`;
        return `<div class="prow"><button class="srow" ${p.spool ? `data-open="${p.spool}"` : "disabled"}>${spoolDot(s)}<span class="hname">${esc(p.name)}<br>
          <span class="fsub">${esc(p.spool ? spoolText(p.spool, s) : tr(hass, "empty"))}</span></span><span class="mval">${esc(left)}</span></button>
          <button class="mdone" data-place="${esc(p.key)}" title="${esc(tr(hass, "scanFor"))} ${esc(p.name)}"><ha-icon icon="mdi:qrcode-scan"></ha-icon></button></div>`;
      }).join("") || `<div class="note">${esc(tr(hass, "noPlaces"))}</div>`}
      <div class="actions"><button class="act" data-scan="1"><ha-icon icon="mdi:qrcode-scan"></ha-icon>${esc(tr(hass, "scan"))}</button></div>`;
    if (html === this._sig) return;
    this._sig = html;
    this._root.querySelector(".section").innerHTML = html;
  }
}

/* Choose spools and print their labels one after the other */
class MoonrakerSpoolLabelCard extends HTMLElement {
  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = config || {};
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  connectedCallback() {
    if (this._root) return;
    this._picked = new Set();
    this._filter = "";
    this._byNumber = false;
    this._root = this.attachShadow({ mode: "open" });
    this._root.innerHTML = `<style>${STYLE}</style><ha-card><div class="section first"><div id="top"></div><div id="list"></div><div id="foot"></div></div></ha-card>`;
    this._root.addEventListener("input", (e) => {
      if (e.target.name === "search") {
        this._filter = e.target.value;
        this._render();
      }
    });
    this._root.addEventListener("change", (e) => {
      if (e.target.name === "layout") this._setLayout(e.target.value);
    });
    this._root.addEventListener("click", (e) => {
      const act = e.target.closest?.("[data-act]")?.dataset.act;
      if (act) this._act(act);
    });
    this._render();
  }

  getCardSize() {
    return 7;
  }

  getGridOptions() {
    return { columns: 12, min_columns: 6 };
  }

  _t(key, values = {}) {
    return tr(this._hass, key).replace(/\{(\w+)\}/g, (_, name) => values[name]);
  }

  /* Built-in label or a design from Spoolman; only there if the integration prints itself */
  _layout() {
    const id = Object.keys(this._hass.states).find((e) => e.startsWith("select.") && this._hass.states[e].attributes.label_layout !== undefined);
    const s = this._hass.states[id];
    return s && s.state !== "unavailable" ? { id, state: s.state, options: s.attributes.options || [] } : null;
  }

  async _setLayout(option) {
    try {
      await this._hass.callService("select", "select_option", { entity_id: this._layout().id, option });
    } catch (err) {
      this._result = { error: `${this._t("failed")}: ${err?.message || err}` };
      this._html.layout = null;
      this._render();
    }
  }

  _layoutField() {
    const l = this._layout();
    if (!l || l.options.length < 2) return "";
    const gone = l.options.includes(l.state) ? "" : `<option value="" selected disabled>${esc(this._t("layoutGone"))}</option>`;
    return `<label class="lay">${esc(this._t("layout"))}<select name="layout" ${this._run ? "disabled" : ""}>${gone}${l.options.map((o) =>
      `<option value="${esc(o)}" ${o === l.state ? "selected" : ""}>${esc(o === "built_in" ? this._t("builtIn") : o)}</option>`).join("")}</select></label>`;
  }

  /* Spools that have a label button, with the date of their label */
  _spools() {
    const buttons = new Map();
    for (const [id, s] of Object.entries(this._hass.states)) {
      if (id.startsWith("button.") && s.attributes.label_spool_id && s.state !== "unavailable") {
        buttons.set(s.attributes.label_spool_id, { button: id, printed: s.attributes.label_printed });
      }
    }
    return new Map([...allSpools(this._hass)].filter(([id]) => buttons.has(id)).map(([id, s]) => [id, { ...s, ...buttons.get(id) }]));
  }

  _shown(spools) {
    const words = this._filter.toLowerCase().split(/\s+/).filter(Boolean);
    const list = [...spools].filter(([id, s]) => words.every((w) => spoolText(id, s).toLowerCase().includes(w)));
    if (this._byNumber) return list;
    const added = (s) => Date.parse(s.registered) || 0;
    return list.sort((a, b) => added(b[1]) - added(a[1]) || b[0] - a[0]);
  }

  _act(act) {
    const spools = this._spools();
    const [what, id] = act.split(":");
    if (what === "stop") this._stop = true;
    else if (this._run) return;
    if (what !== "print" && what !== "stop") this._result = null;
    if (what !== "stop") this._ask = false;
    if (what === "pick") this._picked[this._picked.has(Number(id)) ? "delete" : "add"](Number(id));
    else if (what === "sort") this._byNumber = id === "number";
    else if (what === "none") this._picked.clear();
    else if (what === "all") this._shown(spools).forEach(([n]) => this._picked.add(n));
    else if (what === "open") {
      this._picked.clear();
      this._shown(spools).filter(([, s]) => !s.printed).forEach(([n]) => this._picked.add(n));
    } else if (what === "print" && this._picked.size > 5) this._ask = true;
    else if (what === "print" || what === "sure") this._print(spools);
    else if (what === "mark") this._mark(spools, id === "on");
    this._render();
  }

  /* Without printing: for good labels that the printer did not confirm, or labels from elsewhere */
  async _mark(spools, printed) {
    const ids = [...this._picked].filter((id) => spools.has(id));
    try {
      await this._hass.callService("moonraker_printer_card", "mark_label", { entity_id: ids.map((id) => spools.get(id).button), printed });
      ids.forEach((id) => this._picked.delete(id));
    } catch (err) {
      this._result = { error: `${this._t("failed")}: ${err?.message || err}` };
    }
    this._render();
  }

  async _print(spools) {
    const jobs = [...this._picked].filter((id) => spools.has(id)).sort((a, b) => a - b);
    if (!jobs.length) return;
    this._stop = false;
    this._result = null;
    let done = 0;
    let error = "";
    for (const id of jobs) {
      this._run = { i: done + 1, n: jobs.length, text: spoolText(id, spools.get(id)) };
      this._render();
      try {
        await this._hass.callService("button", "press", { entity_id: spools.get(id).button });
      } catch (err) {
        error = `${this._run.text}: ${this._t("failed")}: ${err?.message || err}`;
        break;
      }
      this._picked.delete(id);
      done += 1;
      if (this._stop) break;
    }
    this._run = null;
    this._result = { done, error, rest: done < jobs.length };
    this._render();
  }

  _put(id, html) {
    this._html ??= {};
    if (this._html[id] === html) return;
    if (id === "top") this._html = {};
    this._html[id] = html;
    const box = this._root.getElementById(id);
    const top = box.scrollTop;
    box.innerHTML = html;
    box.scrollTop = top;
  }

  _render() {
    if (!this._root || !this._config || !this._hass) return;
    const spools = this._spools();
    const title = `<div class="stitle">${esc(this._config.title || this._t("labels"))}</div>`;
    if (!spools.size) {
      this._put("top", `${title}<div class="note">${esc(this._t("noLabels"))}</div>`);
      this._put("list", "");
      this._put("foot", "");
      return;
    }
    for (const id of this._picked) if (!spools.has(id)) this._picked.delete(id);
    const lang = this._hass.locale?.language || "de";
    const shown = this._shown(spools);
    const chip = (act, text, on) => `<button class="chip ${on ? "sel" : ""}" data-act="${act}">${esc(text)}</button>`;
    // The search field must survive every update, so nothing in this part changes with the state
    this._put("top", `${title}<div class="con"><input name="search" placeholder="${esc(this._t("search"))}" aria-label="${esc(this._t("search"))}" autocomplete="off"><div id="sort" class="chips"></div></div><div id="tools"></div><div id="layout"></div>`);
    this._put("sort", chip("sort:newest", this._t("newest"), !this._byNumber) + chip("sort:number", "#", this._byNumber));
    this._put("tools", `<div class="presets tools">${chip("all", this._t("pickAll"))}
      ${chip("open", `${this._t("pickOpen")} (${shown.filter(([, s]) => !s.printed).length})`)}
      ${chip("none", this._t("pickNone"))}</div>`);
    this._put("layout", this._layoutField());
    this._put("list", shown.map(([id, s]) => {
      const date = s.printed ? new Date(s.printed).toLocaleDateString(lang, { day: "2-digit", month: "2-digit" }) : "";
      const on = this._picked.has(id);
      return `<button class="srow" role="checkbox" aria-checked="${on}" data-act="pick:${id}" ${this._run ? "disabled" : ""}>
        <ha-icon class="${on ? "tick" : ""}" icon="mdi:${on ? "checkbox-marked" : "checkbox-blank-outline"}"></ha-icon>${spoolDot(s)}
        <span class="hname">${esc(spoolText(id, s))}</span>
        ${date ? `<span class="mval" title="${esc(this._t("labelIs"))} ${esc(date)}"><ha-icon icon="mdi:label"></ha-icon> ${esc(date)}</span>` : ""}</button>`;
    }).join("") || `<div class="note">${esc(this._t("noMatch"))}</div>`);
    this._put("foot", this._foot());
  }

  _foot() {
    const n = this._picked.size;
    const act = (go, text, more = "") => `<button class="act ${more}" data-act="${go}">${esc(text)}</button>`;
    if (this._run) {
      const { i, n: all, text } = this._run;
      return `<div class="gap">${esc(this._t("labelOf", { i, n: all }))}: ${esc(text)}</div><div class="bar"><div style="width:${((i - 1) / all) * 100}%"></div></div>
        ${all > i ? `<div class="actions">${this._stop ? `<span class="note">${esc(this._t("stopping"))}</span>` : act("stop", this._t("stopAfter"), "plain")}</div>` : ""}`;
    }
    if (this._ask) {
      return `<div class="dwarn"><ha-icon icon="mdi:alert"></ha-icon><span>${esc(this._t("askMany", { n }))}</span></div>
        <div class="actions">${act("back", this._t("back"), "plain")}${act("sure", this._t("printMany", { n }))}</div>`;
    }
    const r = this._result;
    const spools = this._spools();
    const marked = [...this._picked].every((id) => spools.get(id)?.printed);
    const note = r ? `${r.error ? `<div class="dwarn"><ha-icon icon="mdi:alert"></ha-icon><span>${esc(r.error)}</span></div>` : ""}
      ${r.done === undefined ? "" : `<div class="note gap">${esc(this._t("doneMany", { n: r.done }))}${r.rest ? `. ${esc(this._t("restPicked"))}` : ""}</div>`}` : "";
    const text = n === 0 ? this._t("pickSome") : n === 1 ? this._t("printOne") : this._t("printMany", { n });
    return `${note}<div class="actions"><button class="act" data-act="print" ${n ? "" : "disabled"}><ha-icon icon="mdi:printer-pos"></ha-icon>${esc(text)}</button></div>${n ? `<div class="actions">${marked ? act("mark:off", this._t("unmark"), "plain") : act("mark:on", this._t("mark"), "plain")}</div>` : ""}`;
  }
}

/* A copy from before 0.5.0 may still be registered as a dashboard resource */
if (!customElements.get("moonraker-printer-card")) {
  customElements.define("moonraker-printer-card", MoonrakerPrinterCard);
  customElements.define("moonraker-printer-card-editor", MoonrakerPrinterCardEditor);
}
if (!customElements.get("moonraker-spool-dialog")) {
  customElements.define("moonraker-spool-dialog", MoonrakerSpoolDialog);
  customElements.define("moonraker-spool-scan-card", MoonrakerSpoolScanCard);
}
if (!customElements.get("moonraker-spool-label-card")) {
  customElements.define("moonraker-spool-label-card", MoonrakerSpoolLabelCard);
}

window.customCards = window.customCards || [];
window.customCards.push({
  type: "moonraker-printer-card",
  name: "Moonraker Printer Card",
  description: "Klipper printer via the Moonraker integration: camera, job, temperatures, controls.",
  preview: false,
  documentationURL: "https://github.com/bggsolar/ha-moonraker-printer-card",
}, {
  type: "moonraker-spool-scan-card",
  name: "Spool Scan Card",
  description: "Scan Spoolman labels to load and unload spools (Moonraker printers and Snapmaker U1).",
  preview: false,
  documentationURL: "https://github.com/bggsolar/ha-moonraker-printer-card",
}, {
  type: "moonraker-spool-label-card",
  name: "Spool Label Card",
  description: "Select Spoolman spools and print their labels.",
  preview: false,
  documentationURL: "https://github.com/bggsolar/ha-moonraker-printer-card",
});

console.info(`%c MOONRAKER-PRINTER-CARD %c ${CARD_VERSION} `, "color:#fff;background:#3f51b5;font-weight:700", "color:#3f51b5;background:#fff");
