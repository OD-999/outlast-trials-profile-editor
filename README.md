# The Outlast Trials  Local Profile Editor

![banner](assets/banner.png)

[![Download](https://img.shields.io/badge/Download-v2.1-c1121f?style=for-the-badge&logo=github)](https://github.com/OD-999/outlast-trials-profile-editor/releases/latest)

[![Platform](https://img.shields.io/badge/platform-Windows%2010%2F11-1f6feb?style=flat-square)](#requirements)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square&logo=python&logoColor=white)](#requirements)
[![License](https://img.shields.io/badge/license-MIT-c1121f?style=flat-square)](LICENSE)

A local, source-available **profile editor for The Outlast Trials** (PC / Steam).
Dark trial-themed UI, automatic backups, backup diff/restore, tutorial browser,
cached subject data, statistics and a raw JSON editor.

> **No DLL injection. No memory cheats. No anti-cheat bypass.**
> This tool only edits the local UE4 `GVAS` profile file while the game is closed.

![Screenshot](assets/screenshot.png)

---

## What it does

| Area | Features |
|---|---|
| **Dashboard** | Profile summary, system checks, good/bad status, quick actions |
| **Subjects** | 200 cached character slots: level, prestige, skill, gender; filter & sort |
| **Tutorials** | Browser for all ingame tutorials (count, last shown); set seen/unseen, remove entries; reset all; menu tutorial list |
| **Database** | Seen documents list; every "new" marker list (menu, programs, trials, catalogs, news, tasks) with per-list clearing |
| **Statistics** | `TrialsCompletedCountByFeatureSwitch` add/edit/delete; daily/weekly seeds; last login; level-up voiceline flag |
| **Backups** | Create backup, diff against current profile, restore, delete; automatic pruning; automatic backup on every save |
| **Raw JSON** | Validate, format, search/highlight, import/export, apply |
| **Languages** | **English (default)** and **German**, switchable live in **Settings**; persists in `settings.json` |
| **Quality of life** | Auto-download of `uesave.exe`, game-running guard, backup before write, `test-resave` validation, window/profile settings remembered |

## What it does **not** do

- âŒ **No currency, inventory, skins, unlocks or real level/XP editing.**
  Those are stored **server-side** by Red Barrels (`prod.rbg-services.com`).
  The local `Profile-<SteamID>.sav` simply does not contain them.
- âŒ No aimbot, ESP, teleport, noclip or DLL injection.
- âŒ No EasyAntiCheat bypass or modification.
- âŒ No affiliation with Red Barrels or The Outlast Trials.

If a "mod suite" promises item unlocks via a local save, it is either wrong or malware.

---

## Requirements

- Windows 10 / 11 (x64)
- The Outlast Trials (Steam)
- Python **3.11+** (tested with 3.13)
- Internet on first run (downloads `uesave` automatically), or place `tools/uesave.exe` manually

The editor uses only the Python standard library (`tkinter`).
`uesave` is the only external component (MIT, bundled/downloaded separately).

## Quick start

1. **Close The Outlast Trials completely.**
2. Download or clone this repository.
3. Run `Start Editor.bat`, or:
   ```powershell
   pythonw OutlastTrialsSaveEditor.py
   ```
4. The newest `Profile-*.sav` is loaded automatically.
5. Edit something, then click **Sichern (Backup)**.
6. Start the game normally. Steam Cloud will sync the updated file.

Backups are written to `Backups\` next to the script/exe (or next to the exe in a frozen build).

### Demo mode

A synthetic demo profile is included (no personal data):

```powershell
python OutlastTrialsSaveEditor.py --demo
```

### Languages

English is the default UI language. Open **Settings** in the sidebar and choose
**Deutsch** to switch immediately (no restart). The choice is stored in
`%APPDATA%\OutlastTrialsSaveEditor\settings.json`.

Command line override:

```powershell
python OutlastTrialsSaveEditor.py --lang de
python OutlastTrialsSaveEditor.py --lang en
```

## Save file location

```
%LOCALAPPDATA%\OPP\Saved\SaveGames\Profile-<SteamID>.sav
```

`Preferences-<SteamID>.sav` is not edited.

## Safety

- The game must be **closed**; saving is blocked while `TOTClient*` is running.
- Every save creates a timestamped backup first.
- The new file is validated with `uesave test-resave` before it replaces the profile.
- Steam Cloud may restore an older version. If that happens, pause cloud sync for the game,
  apply the edit, then re-enable it.
- Editing local files is not the same as cheating in memory, but it is still a modification
  of game data. **Use at your own risk.**

## Build from source

The plain Python script works without building. For a single executable:

```powershell
.\build.ps1
```

The script downloads `uesave.exe`, builds with PyInstaller and creates
`dist\OutlastTrialsSaveEditor-win64.zip` containing the exe, README and licenses.

Manual build:

```powershell
pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --onefile `
  --name OutlastTrialsSaveEditor `
  --icon assets/icon.ico `
  --add-data "assets;assets" `
  --add-binary "tools\uesave.exe;tools" `
  OutlastTrialsSaveEditor.py
```

## Project layout

```
OutlastTrialsSaveEditor.py   Main application (Tkinter)
i18n.py                      English/German translations
assets/                      Banner, icon, screenshot
demo/                        Synthetic demo profile (--demo)
tools/                       uesave.exe (downloaded; not committed)
build.ps1                    Local build script
.github/workflows/           Release workflow (tag -> zip)
Backups/                     Local backups (gitignored)
```

## Technical notes

- Format: Unreal Engine 4 `GVAS` (package version 522, engine 4.27, branch `release-4-1`)
- Conversion: [uesave](https://github.com/trumank/uesave) v0.7.1
- Pipeline: `to-json` â†’ edit â†’ `from-json` â†’ `test-resave` â†’ backup â†’ replace
- 31 top-level properties; important ones:
  `TutorialsData`, `CachedPlayerInfo`, `SeenDocuments`,
  `TrialsCompletedCountByFeatureSwitch`, `LastSeenTaskDailySeed`,
  `LastSeenTaskWeeklySeed`, `LastLoginDate`

## Credits

- [uesave](https://github.com/trumank/uesave) by Truman Kilen â€” MIT
- Python / Tkinter â€” PSF
- Assets generated with Pillow (HPND) and the Windows system font Bahnschrift
- The Outlast Trials and all related trademarks belong to Red Barrels

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## License

MIT â€” see [LICENSE](LICENSE).

---

**Deutsch:** Eine deutsche Kurzfassung findest du in [README.de.md](README.de.md).
