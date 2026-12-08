# -*- coding: utf-8 -*-
"""
Localization for the Outlast Trials Local Profile Editor.

Source language is German (the literals in the UI). English is the default
language and is produced by the EN dictionary. Switching to German returns
the original strings unchanged.
"""

LANG = "en"
LANGUAGES = {"en": "English", "de": "Deutsch"}


def set_language(lang: str):
    global LANG
    LANG = lang if lang in LANGUAGES else "en"


def tr(text: str) -> str:
    if LANG == "de":
        return text
    return EN.get(text, text)


def t(text: str, **kwargs) -> str:
    out = tr(text)
    return out.format(**kwargs) if kwargs else out


# ---------------------------------------------------------------------------
# German (source) -> English
# ---------------------------------------------------------------------------
EN = {
    # --- shell -------------------------------------------------------------
    "PROFIL": "PROFILE",
    "Aktualisieren": "Refresh",
    "Datei oeffnen...": "Open file...",
    "Backup-Ordner": "Backup folder",
    "Sichern (Backup)": "Save (backup)",
    "Verwerfen / Neu laden": "Discard / Reload",
    "Lokal. Kein Server-Cheat.\nKein DLL-Inject.":
        "Local. No server cheat.\nNo DLL injection.",
    "UEBERSICHT": "OVERVIEW",
    "SUBJEKTE": "SUBJECTS",
    "DATENBANK": "DATABASE",
    "STATISTIK": "STATISTICS",
    "ROHES JSON": "RAW JSON",
    "EINSTELLUNGEN": "SETTINGS",

    # --- dashboard ---------------------------------------------------------
    "  //  lokale Profildaten": "  //  local profile data",
    "CHARAKTER-SLOTS": "CHARACTER SLOTS",
    "DOKUMENTE": "DOCUMENTS",
    "PROFIL-DATEI": "PROFILE FILE",
    "SYSTEM-CHECKS": "SYSTEM CHECKS",
    "Profil geladen": "Profile loaded",
    "uesave.exe vorhanden": "uesave.exe present",
    "Spiel geschlossen": "Game closed",
    "Steam-Cloud-Datei erkannt": "Steam Cloud file found",
    "Backup vorhanden": "Backup available",
    "Backup jetzt erstellen": "Create backup now",
    "Backups ansehen": "View backups",
    "Speicherort oeffnen": "Open save folder",
    "WICHTIG": "IMPORTANT",
    ("Waehrung, Inventar, Skins und echtes Level/XP liegen serverseitig bei Red Barrels. "
     "Diese Datei enthaelt sie nicht. Der Editor aendert ausschliesslich lokale Profildaten "
     "(Tutorials, Marker, Cache, Statistiken, Seeds). EasyAntiCheat bleibt unberuehrt."):
        ("Currency, inventory, skins and real level/XP are stored server-side by Red Barrels. "
         "This file does not contain them. The editor only changes local profile data "
         "(tutorials, markers, cache, statistics, seeds). EasyAntiCheat is not touched."),
    "Datei": "File",
    "Pfad": "Path",
    "SteamID": "SteamID",
    "Groesse": "Size",
    "Geaendert": "Modified",
    "Charakter-Slots": "Character slots",
    "Ingame-Tutorials": "Ingame tutorials",
    "Menue-Tutorials": "Menu tutorials",
    "Gesehene Dokumente": "Seen documents",
    "Version": "Version",
    "Lade {name} ...": "Loading {name} ...",
    "Geladen: {name} ({size})": "Loaded: {name} ({size})",
    "Keine Profile-*.sav gefunden: {dir}": "No Profile-*.sav found: {dir}",
    "Profil nicht gefunden: {dir}": "Profile not found: {dir}",
    "Profil konnte nicht geladen werden:\n\n{err}": "Could not load profile:\n\n{err}",
    "Laden fehlgeschlagen.": "Loading failed.",
    "Aenderungen verwerfen und neu laden?": "Discard changes and reload?",
    "UNGESPEICHERTE AENDERUNGEN  //  {name}": "UNSAVED CHANGES  //  {name}",

    # --- subjects ----------------------------------------------------------
    "  //  CachedPlayerInfo": "  //  CachedPlayerInfo",
    "Cache-Werte fuer UI/Charakterauswahl. Das echte Level kommt vom Server.":
        "Cached values for the UI/character selection. The real level comes from the server.",
    "Filter:": "Filter:",
    "SLOT BEARBEITEN": "EDIT SLOT",
    "Level": "Level",
    "Prestige": "Prestige",
    "Skill": "Skill",
    "Geschlecht": "Gender",
    "weiblich": "female",
    "Auf Slot anwenden": "Apply to slot",
    "Level/Prestige auf ALLE": "Level/Prestige to ALL",
    "Profil-ID": "Profile ID",
    "GESCHL.": "GENDER",
    "Level/Prestige muessen Zahlen sein.": "Level/prestige must be numbers.",
    "Level >= 1 und Prestige >= 0.": "Level >= 1 and prestige >= 0.",
    "Bitte zuerst einen Slot waehlen.": "Please select a slot first.",
    "Charakter-Slot aktualisiert (Cache).": "Character slot updated (cache).",
    "Level {lvl} / Prestige {pre} auf ALLE {count} Slots setzen?":
        "Set level {lvl} / prestige {pre} on ALL {count} slots?",
    "Alle Slots aktualisiert (Cache).": "All slots updated (cache).",
    "{shown} / {total} Slots": "{shown} / {total} slots",

    # --- tutorials ---------------------------------------------------------
    "  //  lokal, serverunabhaengig": "  //  local, server-independent",
    "Ingame-Tutorials": "Ingame tutorials",
    "Alle erneut zeigen": "Show all again",
    "Alle als gesehen": "Mark all as seen",
    "TUTORIAL-ID": "TUTORIAL ID",
    "ANGEZEIGT": "DISPLAYED",
    "ZULETZT": "LAST SHOWN",
    "Auswahl: als gesehen (1)": "Selected: mark seen (1)",
    "Auswahl: erneut zeigen (0)": "Selected: show again (0)",
    "Auswahl: entfernen": "Selected: remove",
    "Doppelklick = Wert editieren": "Double-click = edit value",
    "Menue-Tutorials (gesehen)": "Menu tutorials (seen)",
    "Liste leeren (alle erneut zeigen)": "Clear list (show all again)",
    "Bitte ein Tutorial waehlen.": "Please select a tutorial.",
    "Anzahl fuer '{id}':": "Count for '{id}':",
    "Eintrag '{id}' entfernen?": "Remove entry '{id}'?",
    "Tutorial '{id}' -> {count}": "Tutorial '{id}' -> {count}",
    "Alle Tutorials zuruecksetzen?\n\nSie werden erneut angezeigt.":
        "Reset all tutorials?\n\nThey will be shown again.",
    "Tutorials zurueckgesetzt.": "Tutorials reset.",
    "{changed} Eintraege als gesehen markiert.": "{changed} entries marked as seen.",
    "Menue-Tutorial-Liste leeren?": "Clear the menu tutorial list?",
    "Menue-Tutorials geleert.": "Menu tutorials cleared.",
    "{ingame} Ingame-Tutorials  //  {menu} Menue-Tutorials  //  {docs} Dokumente":
        "{ingame} ingame tutorials  //  {menu} menu tutorials  //  {docs} documents",

    # --- database ----------------------------------------------------------
    "  //  Dokumente & Neu-Marker": "  //  documents & new markers",
    "GESEHENE DOKUMENTE": "SEEN DOCUMENTS",
    "Gesehene Dokumente leeren": "Clear seen documents",
    "NEU-MARKER": "NEW MARKERS",
    "Listen, die 'neu' im Menue markieren": "Lists that mark items as new in the menu",
    "LISTE": "LIST",
    "EINTRAEGE": "ENTRIES",
    "Ausgewaehlte Liste leeren": "Clear selected list",
    "Alle leeren": "Clear all",
    "(leer)": "(empty)",
    "Bitte eine Liste waehlen.": "Please select a list.",
    "Liste '{key}' leeren?": "Clear list '{key}'?",
    "{key} geleert.": "{key} cleared.",
    "Liste der gesehenen Dokumente leeren?": "Clear the seen documents list?",
    "Gesehene Dokumente geleert.": "Seen documents cleared.",
    "Alle 'gesehen'-Listen leeren?\n\nMenues/News werden wieder als neu markiert.":
        "Clear all 'seen' lists?\n\nMenus/news will be marked as new again.",
    "Alle Marker geleert.": "All markers cleared.",
    "{count} Eintraege": "{count} entries",

    # --- statistics --------------------------------------------------------
    "  //  Trials, Seeds, Zeitstempel": "  //  trials, seeds, timestamps",
    "ABGESCHLOSSENE TRIALS": "COMPLETED TRIALS",
    "WERT": "VALUE",
    "Wert aendern": "Change value",
    "Hinzufuegen": "Add",
    "Loeschen": "Delete",
    "Jetzt": "Now",
    "Voiceline abgespielt": "Voiceline played",
    "Seeds/Login/Voiceline uebernehmen": "Apply seeds/login/voiceline",
    "Bitte einen Eintrag waehlen.": "Please select an entry.",
    "Neuer Wert fuer {key}:": "New value for {key}:",
    "Feature-Key (z.B. denizens_story):": "Feature key (e.g. denizens_story):",
    "Wert:": "Value:",
    "Eintrag '{key}' loeschen?": "Delete entry '{key}'?",
    "Seeds, LastLogin und Level muessen Zahlen sein.":
        "Seeds, LastLogin and level must be numbers.",
    "Seeds/Login/Voiceline uebernommen.": "Seeds/login/voiceline applied.",

    # --- backups -----------------------------------------------------------
    "  //  sichern, vergleichen, zurueckrollen": "  //  save, compare, roll back",
    "Vorschau / Diff": "Preview / diff",
    "Wiederherstellen": "Restore",
    "Ordner oeffnen": "Open folder",
    "DATEI": "FILE",
    "ERSTELLT": "CREATED",
    "GROESSE": "SIZE",
    "Maximal {max} Backups; aelteste werden automatisch entfernt.":
        "Maximum {max} backups; oldest are removed automatically.",
    "Kein Profil geladen.": "No profile loaded.",
    "Backup erstellt:\n{path}": "Backup created:\n{path}",
    "Bitte ein Backup waehlen.": "Please select a backup.",
    "Backup konnte nicht gelesen werden:\n{err}": "Could not read backup:\n{err}",
    "Spiel zuerst schliessen.": "Close the game first.",
    "Backup wiederhergestellt.\nVorheriger Stand: {path}":
        "Backup restored.\nPrevious state: {path}",
    "Backup '{name}' loeschen?": "Delete backup '{name}'?",
    "BACKUP  ->  AKTUELL": "BACKUP  ->  CURRENT",
    "Keine Unterschiede zwischen Backup und aktuellem Stand.":
        "No differences between backup and current state.",

    # --- raw ---------------------------------------------------------------
    "  //  fortgeschritten": "  //  advanced",
    "Nur Werte aendern, nicht die Struktur - oder bewusst experimentieren.":
        "Change values only, not the structure - or experiment deliberately.",
    "Suchen": "Find",
    "Formatieren": "Format",
    "Pruefen": "Validate",
    "Uebernehmen": "Apply",
    "{count} Treffer fuer '{term}'.": "{count} matches for '{term}'.",
    "JSON formatiert.": "JSON formatted.",
    "JSON-Fehler:\n{err}": "JSON error:\n{err}",
    "JSON ist gueltig.": "JSON is valid.",
    "JSON nicht uebernommen:\n{err}": "JSON not applied:\n{err}",
    "Rohes JSON uebernommen.": "Raw JSON applied.",
    "JSON exportiert: {path}": "JSON exported: {path}",
    "JSON importiert (noch nicht uebernommen).": "JSON imported (not applied yet).",
    "Import fehlgeschlagen:\n{err}": "Import failed:\n{err}",

    # --- save --------------------------------------------------------------
    "The Outlast Trials laeuft noch.\n\nBitte das Spiel komplett schliessen und erneut sichern.":
        "The Outlast Trials is still running.\n\nPlease close the game completely and save again.",
    ("Profil jetzt sichern?\n\n"
     "- Automatisches Backup wird angelegt.\n"
     "- Spiel muss geschlossen sein.\n"
     "- Waehrung/Inventar bleiben unveraendert (serverseitig).\n\nFortfahren?"):
        ("Save profile now?\n\n"
         "- An automatic backup will be created.\n"
         "- The game must be closed.\n"
         "- Currency/inventory remain unchanged (server-side).\n\nContinue?"),
    "Gespeichert.\n\nBackup:\n{path}\n\nHinweis: Steam Cloud synchronisiert beim naechsten Start.":
        "Saved.\n\nBackup:\n{path}\n\nNote: Steam Cloud will sync on the next start.",
    "Sichern fehlgeschlagen:\n\n{err}": "Saving failed:\n\n{err}",
    "Ordner nicht gefunden:\n{dir}": "Folder not found:\n{dir}",

    # --- uesave / download ------------------------------------------------
    "uesave.exe fehlt (wird zum Lesen/Schreiben der .sav benoetigt).\n\n"
    "Jetzt automatisch von GitHub herunterladen?":
        "uesave.exe is missing (required to read/write the .sav).\n\n"
        "Download it automatically from GitHub now?",
    "uesave.exe wurde installiert.": "uesave.exe was installed.",
    "Download fehlgeschlagen:\n\n{err}": "Download failed:\n\n{err}",
    "uesave.exe fehlt - Download abgebrochen.": "uesave.exe missing - download cancelled.",

    # --- settings ----------------------------------------------------------
    "EINSTELLUNGEN": "SETTINGS",
    "  //  Sprache & Optionen": "  //  language & options",
    "SPRACHE": "LANGUAGE",
    "Sprache der Benutzeroberflaeche. Standard ist Englisch.":
        "User interface language. Default is English.",
    "Sprache": "Language",
    "Jetzt uebernehmen": "Apply now",
    "Sprache geaendert.": "Language changed.",
    "Die Sprache wird sofort angewendet.": "The language is applied immediately.",
    "UEBER": "ABOUT",
    "Lokaler Profil-Editor fuer The Outlast Trials.\n"
    "Keine Waehrung/Items (serverseitig), keine Injection.":
        "Local profile editor for The Outlast Trials.\n"
        "No currency/items (server-side), no injection.",
    "GitHub-Repository oeffnen": "Open GitHub repository",
    "Version": "Version",
    "Profile-*.sav waehlen": "Select Profile-*.sav",
    "Outlast-Profil": "Outlast profile",
    "Alle Dateien": "All files",
    "Backup-Vergleich - {name}": "Backup comparison - {name}",
    "{path}.{key}: (neu) -> {val}": "{path}.{key}: (new) -> {val}",
    "{path}.{key}: {val} -> (entfernt)": "{path}.{key}: {val} -> (removed)",
    "{path}: Liste {old} -> {new}": "{path}: list {old} -> {new}",
    "{path}: {count} Eintraege geaendert": "{path}: {count} entries changed",
    "root.properties fehlt.": "root.properties missing.",
    "LastLogin": "LastLogin",
    "Daily-Seed": "Daily-Seed",
    "Weekly-Seed": "Weekly-Seed",
    "NumberOfSave": "NumberOfSave",
    "'{name}' ueber das aktuelle Profil kopieren?\n\nDer aktuelle Stand wird vorher gesichert.":
        "'{name}' copy over the current profile?\n\nThe current state will be backed up first.",
}


def all_english_keys():
    return set(EN.keys())
