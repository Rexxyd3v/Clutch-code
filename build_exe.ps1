# Build fast-launching ClutchDrop folder + ClutchDrop-Windows.zip
$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"

$pyinstaller = Join-Path $PSScriptRoot ".venv\Scripts\pyinstaller.exe"
if (-not (Test-Path $pyinstaller)) {
    $pyinstaller = "pyinstaller"
}

Push-Location (Join-Path $PSScriptRoot "code_drop")
try {
    & $pyinstaller --clean --noconfirm ClutchDrop.spec
    $distDir = Join-Path $PSScriptRoot "code_drop\dist\ClutchDrop"
    $zipPath = Join-Path $PSScriptRoot "code_drop\dist\ClutchDrop-Windows.zip"
    if (Test-Path $zipPath) { Remove-Item $zipPath -Force }
    Compress-Archive -Path $distDir -DestinationPath $zipPath
    Write-Host ""
    Write-Host "Build complete!" -ForegroundColor Green
    Write-Host "  App EXE : code_drop\dist\ClutchDrop\ClutchDrop.exe" -ForegroundColor Cyan
    Write-Host "  GitHub ZIP: code_drop\dist\ClutchDrop-Windows.zip" -ForegroundColor Cyan
} finally {
    Pop-Location
}
