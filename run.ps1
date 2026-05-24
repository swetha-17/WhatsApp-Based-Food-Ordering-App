# run.ps1
Write-Host "Starting the WhatsApp Food Ordering Project..." -ForegroundColor Cyan

# Start Backend Server in a new window
Write-Host "Starting FastAPI Backend..." -ForegroundColor Green
Start-Process powershell -WorkingDirectory "$PSScriptRoot\backend" -ArgumentList "-NoExit", "-Command", ".\venv\Scripts\uvicorn.exe app.main:app --reload --port 8000"

# Start Frontend Server in a new window
Write-Host "Starting React Frontend..." -ForegroundColor Green
Start-Process powershell -WorkingDirectory "$PSScriptRoot\frontend" -ArgumentList "-NoExit", "-Command", "npm run dev"

Write-Host "Both servers are starting! Check the new windows." -ForegroundColor Cyan
