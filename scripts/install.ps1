# pdf2md Windows installer
# Run from repo root: .\scripts\install.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== pdf2md installer ===" -ForegroundColor Cyan

# --- 1. Python venv ---
if (-not (Test-Path ".venv")) {
    Write-Host "[1/4] Creating Python venv at .venv/..." -ForegroundColor Yellow
    python -m venv .venv
} else {
    Write-Host "[1/4] Python venv .venv/ already exists, skipping" -ForegroundColor Green
}

Write-Host "[2/4] Installing Python dependencies..." -ForegroundColor Yellow
& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\pip.exe install -e ".[dev]"

# --- 2. Tesseract OCR ---
$tesseract = Get-Command tesseract -ErrorAction SilentlyContinue
if ($tesseract) {
    Write-Host "[3/4] Tesseract already on PATH: $($tesseract.Path)" -ForegroundColor Green
} else {
    Write-Host "[3/4] Tesseract not found. Trying winget..." -ForegroundColor Yellow
    # winget is a native exe: a failed install sets $LASTEXITCODE but does NOT throw,
    # so a try/catch would falsely report success. Verify the binary explicitly instead.
    try { winget install --id UB-Mannheim.TesseractOCR --accept-package-agreements --accept-source-agreements } catch {}
    $tesseract = Get-Command tesseract -ErrorAction SilentlyContinue
    if (-not $tesseract -and (Test-Path "C:\Program Files\Tesseract-OCR\tesseract.exe")) {
        $tesseract = Get-Item "C:\Program Files\Tesseract-OCR\tesseract.exe"
    }
    if ($tesseract) {
        Write-Host "Tesseract installed OK. Restart your shell so PATH updates take effect." -ForegroundColor Green
    } else {
        Write-Host "Tesseract did NOT install (winget exit code: $LASTEXITCODE)." -ForegroundColor Red
        Write-Host "winget commonly fails in mainland China (source/network errors)." -ForegroundColor Red
        Write-Host "MANUAL FIX - download and run this installer, tick 'Chinese (Simplified)'" -ForegroundColor Yellow
        Write-Host "during 'Choose Components' to bundle chi_sim in one shot:" -ForegroundColor Yellow
        Write-Host "  https://digi.bib.uni-mannheim.de/tesseract/tesseract-ocr-w64-setup-5.5.0.20241111.exe" -ForegroundColor Yellow
    }
}

# --- 3. Ghostscript ---
$gs = Get-Command gswin64c -ErrorAction SilentlyContinue
if (-not $gs) { $gs = Get-Command gs -ErrorAction SilentlyContinue }
if ($gs) {
    Write-Host "[4/4] Ghostscript already on PATH: $($gs.Path)" -ForegroundColor Green
} else {
    Write-Host "[4/4] Ghostscript not found. Trying winget..." -ForegroundColor Yellow
    try { winget install --id ArtifexSoftware.GhostScript --accept-package-agreements --accept-source-agreements } catch {}
    $gs = Get-Command gswin64c -ErrorAction SilentlyContinue
    if (-not $gs) { $gs = Get-Command gs -ErrorAction SilentlyContinue }
    if (-not $gs -and (Test-Path "C:\Program Files\gs")) {
        $gsExe = Get-ChildItem "C:\Program Files\gs" -Recurse -Filter "gswin64c.exe" -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($gsExe) { $gs = $gsExe }
    }
    if ($gs) {
        Write-Host "Ghostscript installed OK. Restart your shell so PATH updates take effect." -ForegroundColor Green
    } else {
        Write-Host "Ghostscript did NOT install (winget exit code: $LASTEXITCODE)." -ForegroundColor Red
        Write-Host "MANUAL FIX - download the AGPL Windows 64-bit installer and run it:" -ForegroundColor Yellow
        Write-Host "  https://www.ghostscript.com/releases/gsdnld.html" -ForegroundColor Yellow
    }
}

# --- 4. Verify chi_sim is installed ---
$tessdataEnv = $env:TESSDATA_PREFIX
$tessdataCandidates = @(
    $tessdataEnv,
    "C:\Program Files\Tesseract-OCR\tessdata",
    "C:\Users\$env:USERNAME\AppData\Local\Programs\Tesseract-OCR\tessdata"
) | Where-Object { $_ -and (Test-Path $_) }

$chiSimFound = $false
foreach ($dir in $tessdataCandidates) {
    if (Test-Path (Join-Path $dir "chi_sim.traineddata")) {
        $chiSimFound = $true
        Write-Host "chi_sim language pack found at: $dir" -ForegroundColor Green
        break
    }
}

if (-not $chiSimFound) {
    Write-Host "WARNING: chi_sim.traineddata not found." -ForegroundColor Yellow
    Write-Host "Download from: https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata" -ForegroundColor Yellow
    Write-Host "Place it in one of: $($tessdataCandidates -join ', ')" -ForegroundColor Yellow
    if ($tessdataCandidates.Count -gt 0) {
        $target = $tessdataCandidates[0]
        $answer = Read-Host "Download chi_sim.traineddata to $target now? [y/N]"
        if ($answer -eq "y") {
            $url = "https://github.com/tesseract-ocr/tessdata/raw/main/chi_sim.traineddata"
            $dest = Join-Path $target "chi_sim.traineddata"
            Write-Host "Downloading..."
            Invoke-WebRequest -Uri $url -OutFile $dest
            Write-Host "Downloaded to $dest" -ForegroundColor Green
        }
    }
}

Write-Host ""
Write-Host "=== Install complete ===" -ForegroundColor Cyan
Write-Host "Try it:  .\.venv\Scripts\pdf2md.exe your_file.pdf" -ForegroundColor Cyan
Write-Host "Tests:   .\.venv\Scripts\pytest.exe" -ForegroundColor Cyan
