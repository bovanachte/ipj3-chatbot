# Colors:
# Green   = Success
# Yellow  = Info / stage start
# Red     = Errors / failures
# Cyan    = Debug / variables

[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

Write-Host "Start lokale CI pipeline" -ForegroundColor Yellow

# =========================
# 1. .env laden
# =========================
if (Test-Path ".env") {
    Write-Host ".env geladen" -ForegroundColor Cyan
    Get-Content ".env" | ForEach-Object {
        # Sla lege regels en comments over
        if ($_ -match '^\s*$') { return }
        if ($_ -match '^\s*#') { return }

        $pair = $_.Split('=', 2)
        if ($pair.Count -ne 2) { return }

        $key = $pair[0].Trim()
        # Verwijder spaties én quotes om fouten zoals '"true"' te voorkomen
        $val = $pair[1].Trim().Trim('"').Trim("'")

        if ([string]::IsNullOrWhiteSpace([Environment]::GetEnvironmentVariable($key))) {
            [Environment]::SetEnvironmentVariable($key, $val)
        }
    }
}
else {
    Write-Host "Geen .env bestand gevonden." -ForegroundColor Yellow
}

# =========================
# 2. Variabelen instellen
# =========================
$TEST_IMAGE = "python:3.13-slim"
$PIP_CACHE_DIR = Join-Path (Get-Location) ".pip_cache"

# Maak cache dir aan als die niet bestaat
if (-not (Test-Path $PIP_CACHE_DIR)) {
    New-Item -ItemType Directory -Path $PIP_CACHE_DIR | Out-Null
}

# Docker image name logic
if (-not $env:CI_REGISTRY_IMAGE) {
    Write-Host "CI_REGISTRY_IMAGE niet ingesteld in .env of environment" -ForegroundColor Red
    # Fallback om script niet te laten crashen, maar push zal falen
    $DOCKER_IMAGE_NAME = "local"
}
else {
    $DOCKER_IMAGE_NAME = "${env:CI_REGISTRY_IMAGE}"
}

$COMMIT_SHORT_SHA = (git rev-parse --short HEAD).Trim()

# =========================
# 3. Test stage
# =========================
Write-Host "Test stage" -ForegroundColor Yellow

docker run --rm `
  -v "${PWD}:/app" `
  -v "${PIP_CACHE_DIR}:/pip_cache" `
  -w /app `
  -e PIP_CACHE_DIR=/pip_cache `
  -e PYTHONPATH=/app `
  $TEST_IMAGE `
  bash -c "set -e; pwd; ls -la tests/ || true; pip install -r config/requirements.txt; echo 'Nog geen tests aanwezig voor Chatbot'"

Write-Host "DOCKER_IMAGE_NAME: $DOCKER_IMAGE_NAME" -ForegroundColor Yellow
Write-Host "Test stage klaar" -ForegroundColor Green

# =========================
# 4. Build stage
# =========================
Write-Host "Build stage" -ForegroundColor Yellow

docker build `
  -t "${DOCKER_IMAGE_NAME}:latest" `
  -t "${DOCKER_IMAGE_NAME}:${COMMIT_SHORT_SHA}" `
  .

Write-Host "Docker image gebouwd" -ForegroundColor Green

# =========================
# 5. Push stage
# =========================
# Check of PUSH_IMAGES bestaat, niet leeg is, en gelijk is aan "true"
if ($env:PUSH_IMAGES -and $env:PUSH_IMAGES.ToLower() -eq "true") {
    Write-Host "Push stage" -ForegroundColor Yellow

    if (-not $env:CI_REGISTRY -or -not $env:CI_REGISTRY_USER -or -not $env:CI_REGISTRY_PASSWORD) {
        Write-Host "Registry variabelen ontbreken in .env" -ForegroundColor Red
        exit 1
    }

    # Login en Push
    docker login $env:CI_REGISTRY -u $env:CI_REGISTRY_USER -p $env:CI_REGISTRY_PASSWORD
    docker push "${DOCKER_IMAGE_NAME}:latest"
    docker push "${DOCKER_IMAGE_NAME}:${COMMIT_SHORT_SHA}"

    Write-Host "Images gepusht" -ForegroundColor Green
}
else {
    Write-Host "PUSH_IMAGES is '$env:PUSH_IMAGES' (niet 'true') -> Push overgeslagen" -ForegroundColor Red
}

Write-Host "Lokale CI pipeline klaar" -ForegroundColor Green