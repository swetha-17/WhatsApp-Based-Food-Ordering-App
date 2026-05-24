# setup.ps1
Write-Host "Setting up the WhatsApp Food Ordering Project..." -ForegroundColor Cyan

# Backend Setup
Write-Host "1. Setting up Backend..." -ForegroundColor Green
cd backend
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
cd ..

# Frontend Setup
Write-Host "2. Setting up Frontend..." -ForegroundColor Green
cd frontend
npm install
cd ..

Write-Host "Setup Complete! You can now run the app using run.ps1" -ForegroundColor Cyan
