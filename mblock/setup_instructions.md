# ESP32 Proxy Setup Instructions

## Quick Setup on Any Laptop

### 1. Install Python
```powershell
winget install Python.Python.3.12
```

### 2. Setup Project
```powershell
# Clone/copy project folder
cd C:\path\to\mblock

# Create virtual environment
python -m venv venv

# Activate venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure ESP32 IP
Edit `esp32_proxy.py` line 7 with your ESP32's IP address:
```python
ESP32_URL = "http://YOUR_ESP32_IP/getKey"
```

### 4. Run Proxy Server
```powershell
python esp32_proxy.py
```
Server runs on: `http://localhost:5000`

### 5. Setup Cloudflare Tunnel (For Remote Access)

#### Install cloudflared
```powershell
winget install --id Cloudflare.cloudflared
```

#### Login to Cloudflare
```powershell
cloudflared tunnel login
```

#### Create Tunnel
```powershell
cloudflared tunnel create esp32-proxy
```

#### Configure Tunnel
Create `C:\Users\<USER>\.cloudflared\config.yml`:
```yaml
tunnel: <TUNNEL_ID_FROM_PREVIOUS_STEP>
credentials-file: C:\Users\<USER>\.cloudflared\<TUNNEL_ID>.json

ingress:
  - hostname: esp32-proxy.yourdomain.com
    service: http://localhost:5000
  - service: http_status:404
```

#### Setup DNS Route
```powershell
cloudflared tunnel route dns esp32-proxy esp32-proxy.yourdomain.com
```

#### Run Tunnel
```powershell
cloudflared tunnel run esp32-proxy
```

## Testing

### Local Test
```powershell
curl http://localhost:5000/getKey
curl http://localhost:5000/status
```

### Remote Test (after Cloudflare setup)
```powershell
curl https://esp32-proxy.yourdomain.com/getKey
```

## Troubleshooting

### Can't activate venv
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Port 5000 already in use
Edit `esp32_proxy.py` and change port:
```python
app.run(host="0.0.0.0", port=5001, debug=False)
```

### ESP32 connection timeout
- Check ESP32 is powered on
- Verify ESP32 IP is correct
- Ensure laptop and ESP32 are on same network

## Network Configuration

### Same WiFi Network (Simple)
- Laptop and ESP32 on same WiFi
- Access via: `http://localhost:5000/getKey`
- Tablet must be on same network OR use Cloudflare tunnel

### Cloudflare Tunnel (Remote Access)
- Laptop runs proxy + cloudflared
- Tablet accesses via: `https://esp32-proxy.yourdomain.com/getKey`
- Works from anywhere with internet

## What's Running Where

```
[ESP32 with Buttons]
    ↓ WiFi (HTTP)
[Laptop - esp32_proxy.py] → localhost:5000
    ↓ (optional)
[Cloudflare Tunnel]
    ↓ Internet (HTTPS)
[Tablet - mBlock App]
```
