# Build standalone ClutchDrop.exe (includes Python, Pygame, OpenCV, MediaPipe, assets & default questions)
$ErrorActionPreference = "Stop"

$pyinstaller = Join-Path $PSScriptRoot ".venv\Scripts\pyinstaller.exe"
if (-not (Test-Path $pyinstaller)) {
    $pyinstaller = "pyinstaller"
}

Push-Location (Join-Path $PSScriptRoot "code_drop")
try {
    & $pyinstaller --clean --noconfirm ClutchDrop.spec
    Write-Host ""
    Write-Host "Build complete! Standalone executable is at:" -ForegroundColor Green
    Write-Host "  code_drop\dist\ClutchDrop.exe" -ForegroundColor Cyan
} finally {
    Pop-Location
}
