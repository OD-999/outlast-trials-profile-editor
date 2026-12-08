# The Outlast Trials â€” Local Profile Editor (Deutsch)

![Banner](assets/banner.png)

[![Download](https://img.shields.io/badge/Download-v2.0-c1121f?style=for-the-badge&logo=github)](https://github.com/OD-999/outlast-trials-profile-editor/releases/latest)

Ein lokaler **Profil-Editor fÃ¼r The Outlast Trials** (PC/Steam) mit dunklem
Outlast-Trials-Theme, automatischen Backups, Tutorial-Browser, Backup-Diff und
JSON-Editor.

> **Keine DLL-Injection, keine Memory-Cheats, kein Anti-Cheat-Bypass.**
> Das Tool bearbeitet ausschlieÃŸlich die lokale UE4-`GVAS`-Profildatei,
> wÃ¤hrend das Spiel geschlossen ist.

![Screenshot](assets/screenshot.png)

## Funktionen

- **Ãœbersicht** â€“ Profilzusammenfassung, System-Checks, Schnellaktionen
- **Subjekte** â€“ 200 gecachte Charakter-Slots (Level, Prestige, Skill, Geschlecht), Filter & Sortierung
- **Tutorials** â€“ alle Ingame-Tutorials mit Anzahl/letzter Anzeige; einzeln oder alle zurÃ¼cksetzen; MenÃ¼-Tutorials
- **Datenbank** â€“ gesehene Dokumente und alle â€žNeu!â€œ-Marker (MenÃ¼, Programme, Trials, Kataloge, News, Tasks)
- **Statistik** â€“ Trials-ZÃ¤hler bearbeiten, Daily/Weekly-Seed, LastLogin, Level-Up-Voiceline
- **Backups** â€“ erstellen, mit aktuellem Stand vergleichen (Diff), wiederherstellen, lÃ¶schen
- **Rohes JSON** â€“ prÃ¼fen, formatieren, suchen, importieren/exportieren
- **Sicherheit** â€“ SpielprÃ¼fung, Backup vor jedem Schreiben, `test-resave`-Validierung

## Was es **nicht** kann

- âŒ **Keine WÃ¤hrung, Items, Skins, Unlocks oder echtes Level/XP.**
  Das liegt serverseitig bei Red Barrels (`prod.rbg-services.com`) und ist
  **nicht** in der lokalen Datei enthalten.
- âŒ Kein Aimbot, ESP, Teleport, Noclip, keine DLL-Injection.
- âŒ Kein EAC-Bypass, keine Verbindung zu Red Barrels.

## Start

1. **Spiel komplett schlieÃŸen.**
2. `Start Editor.bat` ausfÃ¼hren oder:
   ```powershell
   pythonw OutlastTrialsSaveEditor.py
   ```
3. Profil wird automatisch geladen.
4. Ã„ndern â†’ **Sichern (Backup)**.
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
