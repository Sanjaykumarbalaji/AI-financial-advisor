Write-Host "Starting AI Financial Advisor Setup..." -ForegroundColor Cyan

# 1. Install requirements
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# 2. Check for .env
if (-not (Test-Path .env)) {
    Write-Host ".env file not found. Creating a template..." -ForegroundColor Red
    "OPENAI_API_KEY=your_key_here" | Out-File -FilePath .env
    Write-Host "Action Required: Please update the .env file with your OpenAI API Key." -ForegroundColor Yellow
}

# 3. Run the app
Write-Host "Launching Application at http://localhost:8000" -ForegroundColor Green
python -m backend.main
