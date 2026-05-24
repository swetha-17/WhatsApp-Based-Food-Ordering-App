# generate_sdk.ps1
Write-Host "Generating Python SDK from OpenAPI spec..." -ForegroundColor Cyan

# Ensure backend is running first to get the docs!
# Ensure Windows npm cache folder exists (fixes npx ENOENT error)
if (!(Test-Path "$env:APPDATA\npm")) {
    New-Item -ItemType Directory -Force -Path "$env:APPDATA\npm" | Out-Null
}

npx @openapitools/openapi-generator-cli generate -i http://localhost:8000/openapi.json -g python -o .\whatsapp_food_sdk

Write-Host "SDK generation complete!" -ForegroundColor Green
