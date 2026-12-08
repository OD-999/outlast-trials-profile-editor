# Build a Windows release
#
#   .\build.ps1
#
# Requirements:
#   - Python 3.11+ (on PATH)
#   - Internet access (downloads uesave + PyInstaller)
#
# Output:
#   dist\OutlastTrialsSaveEditor.exe
#   dist\OutlastTrialsSaveEditor-win64.zip

param(
    [switch]$SkipInstall
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

Write-Host "== The Outlast Trials Profile Editor - build ==" -ForegroundColor Yellow

# --- Python check ---
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) {
    throw "Python 3.11+ not found on PATH."
}

# --- uesave ---
if (-not (Test-Path "tools\uesave.exe")) {
    Write-Host "Downloading uesave 0.7.1 ..." -ForegroundColor Cyan
    $url = "https://github.com/trumank/uesave/releases/download/v0.7.1/uesave_cli-x86_64-pc-windows-msvc.zip"
    $zip = Join-Path $env:TEMP "uesave_build.zip"
    $tmp = Join-Path $env:TEMP "uesave_build"
    Invoke-WebRequest -Uri $url -OutFile $zip
    if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
    Expand-Archive -Path $zip -DestinationPath $tmp -Force
    $exe = Get-ChildItem $tmp -Recurse -Filter "uesave.exe" | Select-Object -First 1
    if (-not $exe) { throw "uesave.exe not found in archive." }
    New-Item -ItemType Directory -Force tools | Out-Null
    Copy-Item $exe.FullName "tools\uesave.exe"
}

# --- PyInstaller ---
if (-not $SkipInstall) {
    Write-Host "Installing/updating PyInstaller ..." -ForegroundColor Cyan
    python -m pip install --upgrade pyinstaller | Out-Host
}

# --- Build ---
Write-Host "Running PyInstaller ..." -ForegroundColor Cyan
python -m PyInstaller `
    --noconfirm --clean --windowed --onefile `
    --name OutlastTrialsSaveEditor `
    --icon "assets\icon.ico" `
    --add-data "assets;assets" `
    --add-binary "tools\uesave.exe;tools" `
    "OutlastTrialsSaveEditor.py"
if ($LASTEXITCODE -ne 0) { throw "PyInstaller failed." }

# --- Package ---
$rel = "dist\OutlastTrialsSaveEditor-win64"
New-Item -ItemType Directory -Force $rel | Out-Null
Copy-Item "dist\OutlastTrialsSaveEditor.exe" $rel -Force
foreach ($f in @("README.md", "README.de.md", "CHANGELOG.md", "LICENSE", "THIRD_PARTY_NOTICES.md")) {
    Copy-Item $f $rel -Force
}
Compress-Archive -Path "$rel\*" -DestinationPath "dist\OutlastTrialsSaveEditor-win64.zip" -Force

Write-Host ""
Write-Host "Done:" -ForegroundColor Green
Write-Host "  dist\OutlastTrialsSaveEditor.exe"
Write-Host "  dist\OutlastTrialsSaveEditor-win64.zip"
