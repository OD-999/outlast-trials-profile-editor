# The Outlast Trials — Local Profile Editor (Deutsch)

![Banner](assets/banner.png)

[![Download](https://img.shields.io/badge/Download-v2.1-c1121f?style=for-the-badge&logo=github)](https://github.com/OD-999/outlast-trials-profile-editor/releases/latest)

Ein lokaler **Profil-Editor für The Outlast Trials** (PC/Steam) mit dunklem
Outlast-Trials-Theme, automatischen Backups, Tutorial-Browser, Backup-Diff und
JSON-Editor.

> **Keine DLL-Injection, keine Memory-Cheats, kein Anti-Cheat-Bypass.**
> Das Tool bearbeitet ausschließlich die lokale UE4-`GVAS`-Profildatei,
> während das Spiel geschlossen ist.

![Screenshot](assets/screenshot.png)

## Funktionen

- **Übersicht** – Profilzusammenfassung, System-Checks, Schnellaktionen
- **Subjekte** – 200 gecachte Charakter-Slots (Level, Prestige, Skill, Geschlecht), Filter & Sortierung
- **Tutorials** – alle Ingame-Tutorials mit Anzahl/letzter Anzeige; einzeln oder alle zurücksetzen; Menü-Tutorials
- **Datenbank** – gesehene Dokumente und alle „Neu!“-Marker (Menü, Programme, Trials, Kataloge, News, Tasks)
- **Statistik** – Trials-Zähler bearbeiten, Daily/Weekly-Seed, LastLogin, Level-Up-Voiceline
- **Backups** – erstellen, mit aktuellem Stand vergleichen (Diff), wiederherstellen, löschen
- **Rohes JSON** – prüfen, formatieren, suchen, importieren/exportieren
- **Sicherheit** – Spielprüfung, Backup vor jedem Schreiben, `test-resave`-Validierung

## Was es **nicht** kann

- ❌ **Keine Währung, Items, Skins, Unlocks oder echtes Level/XP.**
  Das liegt serverseitig bei Red Barrels (`prod.rbg-services.com`) und ist
  **nicht** in der lokalen Datei enthalten.
- ❌ Kein Aimbot, ESP, Teleport, Noclip, keine DLL-Injection.
- ❌ Kein EAC-Bypass, keine Verbindung zu Red Barrels.

## Sprache

Standard ist **Englisch**. Unter **Einstellungen** in der Seitenleiste kann auf
**Deutsch** umgestellt werden – die Oberfläche wird sofort neu aufgebaut.
Die Auswahl wird in `%APPDATA%\OutlastTrialsSaveEditor\settings.json` gespeichert.

## Start

1. **Spiel komplett schließen.**
2. `Start Editor.bat` ausführen oder:
   ```powershell
   pythonw OutlastTrialsSaveEditor.py
   ```
3. Profil wird automatisch geladen.
4. Ändern → **Sichern (Backup)**.
5. Spiel normal starten (Steam Cloud synchronisiert).

Demo ohne eigene Daten:

```powershell
python OutlastTrialsSaveEditor.py --demo
```

## Speicherort

```
%LOCALAPPDATA%\OPP\Saved\SaveGames\Profile-<SteamID>.sav
```

Backups: `Backups\` neben Skript/EXE.

## Bauen

```powershell
.\build.ps1
```

Erzeugt `dist\OutlastTrialsSaveEditor-win64.zip` (EXE + README + Lizenzen).

## Lizenz

MIT (eigener Code). `uesave` steht unter MIT.
Siehe [LICENSE](LICENSE) und [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

**Inoffizielles Fan-Tool. Keine Verbindung zu Red Barrels. Nutzung auf eigenes Risiko.**
