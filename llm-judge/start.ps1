# LLM Judge — single-command startup
# Usage:      .\start.ps1
# Stop all:   .\start.ps1 -Stop

param([switch]$Stop)

$Root = $PSScriptRoot

if ($Stop) {
    Write-Host "Stopping LLM Judge services..."
    Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Get-Process -Name "node"   -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
    Write-Host "Done."
    exit
}

Write-Host ""
Write-Host "========================================="
Write-Host "  LLM Judge - Starting all services"
Write-Host "========================================="
Write-Host ""

# 1 - Mock LLM (port 8001)
Write-Host "[1/3] Starting Mock LLM on port 8001..."
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "Set-Location '$Root\mock-llm'; pip install -r requirements.txt -q; python -m uvicorn main:app --port 8001" `
    -WindowStyle Normal

# 2 - Backend (port 8000)
Write-Host "[2/3] Starting Backend on port 8000..."
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "Set-Location '$Root\backend'; pip install -r requirements.txt -q; python -m uvicorn main:app --port 8000 --reload" `
    -WindowStyle Normal

# 3 - Frontend (port 5173)
Write-Host "[3/3] Starting Frontend on port 5173..."
Start-Process powershell -ArgumentList "-NoExit", "-Command",
    "Set-Location '$Root\frontend'; npm install --silent; npm run dev" `
    -WindowStyle Normal

# Wait for backend health
Write-Host ""
Write-Host "Waiting for backend to be ready..."
$maxAttempts = 30
$attempt = 0
do {
    Start-Sleep -Seconds 2
    $attempt++
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:8000/api/health" -UseBasicParsing -ErrorAction Stop
        if ($r.StatusCode -eq 200) { break }
    } catch {}
    Write-Host "  ...waiting ($attempt/$maxAttempts)"
} while ($attempt -lt $maxAttempts)

if ($attempt -ge $maxAttempts) {
    Write-Host ""
    Write-Host "Backend did not start in time. Check the backend terminal window for errors."
} else {
    Write-Host ""
    Write-Host "========================================="
    Write-Host "  All services running!"
    Write-Host "  App:      http://localhost:5173"
    Write-Host "  Backend:  http://localhost:8000"
    Write-Host "  Mock LLM: http://localhost:8001"
    Write-Host "========================================="
    Start-Process "http://localhost:5173"
}
