# Tharwa investor deck — one-shot build script.
# Requires Python 3.10+ on PATH.

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot

Write-Host "==> Verifying Python..." -ForegroundColor Cyan
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python not on PATH. Install from python.org or run: winget install Python.Python.3.12" -ForegroundColor Red
    exit 1
}

Write-Host "==> Installing dependencies..." -ForegroundColor Cyan
python -m pip install --quiet --upgrade pip
python -m pip install --quiet python-pptx pymupdf

Write-Host "==> Extracting figures from PDF..." -ForegroundColor Cyan
python "$Root\extract_images.py"

Write-Host "==> Building deck..." -ForegroundColor Cyan
python "$Root\build_deck.py"

Write-Host ""
Write-Host "==> Done." -ForegroundColor Green
Write-Host "Deck: $Root\Tharwa_Investor_Presentation.pptx"
