# Changelog

## 2.1 — 2026-12-08

- English is now the default UI language
- Language selector in **Settings** (English / Deutsch), applied live without restart
- Language saved in `%APPDATA%\OutlastTrialsSaveEditor\settings.json`
- `--lang de` / `--lang en` command-line override
- Full English translation for shell, pages, dialogs, status messages and backup diff
- Settings page with language, GitHub link and version info
- Fixed Unicode glyph rendering after source re-encoding
- Demo screenshot updated to the English UI

## 2.0 — 2026-12-08

- Complete dark "trial" UI: custom header, hazard stripe, sidebar navigation
- Dashboard with profile summary, stat cards and system checks
- Tutorial browser: filter, per-entry count editing, seen/unseen, remove, menu tutorials
- Database page: seen documents and every "new" marker list, per-list clearing
- Subject page: search, sorting, level/prestige/skill/gender editing, apply-to-all
- Statistics page: editable trial counters, seeds, last login, level-up voiceline
- Backup manager: create, diff against current profile, restore, delete, pruning
- Raw JSON page: validate, format, search/highlight, import/export, apply
- Automatic backup before every save and `test-resave` validation
- Game-running guard and Steam Cloud hint
- Auto-download of `uesave.exe` on first run
- Frozen-build support (PyInstaller, `%APPDATA%` settings, exe-relative backups)
- Dark Windows title bar (DWM)
- Demo profile (`--demo`), icon, banner and README screenshots
- GitHub-ready repo: MIT license, third-party notices, build script, release workflow

## 1.0

- Initial local profile editor: characters, tutorials, documents, markers, stats, raw JSON
