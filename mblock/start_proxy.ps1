# Start ESP32 Proxy with Cloudflare Tunnel
# Run this script to start both services

Write-Host "Starting ESP32 Proxy Server..." -ForegroundColor Green

# Start Flask in background
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot'; python esp32_proxy.py"

# Wait for Flask to start
Start-Sleep -Seconds 3

Write-Host "`nStarting Cloudflare Tunnel..." -ForegroundColor Green
Write-Host "Your public URL will appear below:" -ForegroundColor Yellow
Write-Host ""

# Start cloudflared tunnel (this will run in foreground and show the URL)
cloudflared tunnel --url http://localhost:5000
