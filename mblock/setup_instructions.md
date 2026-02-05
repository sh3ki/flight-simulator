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

#### Option A: Quick Tunnel (Free, No Login Required) ⭐ RECOMMENDED
Run this simple command to get a free temporary URL:
```powershell
cloudflared tunnel --url http://localhost:5000
```

This gives you a **free unlimited** URL like:
- `https://random-words.trycloudflare.com`
- Works as long as the tunnel is running
- No account, login, or domain required
- New URL each time you restart

**Use this URL in mBlock** instead of localhost!

---

#### Option B: Permanent Custom Domain Tunnel (Requires Domain)

##### Login to Cloudflare
```powershell
cloudflared tunnel login
```

##### Create Tunnel
```powershell
cloudflared tunnel create esp32-proxy
```

##### Configure Tunnel
Create `C:\Users\<USER>\.cloudflared\config.yml`:
```yaml
tunnel: <TUNNEL_ID_FROM_PREVIOUS_STEP>
credentials-file: C:\Users\<USER>\.cloudflared\<TUNNEL_ID>.json

ingress:
  - hostname: esp32-proxy.yourdomain.com
    service: http://localhost:5000
  - service: http_status:404
```

##### Setup DNS Route
```powershell
cloudflared tunnel route dns esp32-proxy esp32-proxy.yourdomain.com
```

##### Run Tunnel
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
# For quick tunnel - use the URL shown in cloudflared output
curl https://random-words.trycloudflare.com/getKey

# For custom domain tunnel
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
**This means proxy can't reach ESP32. Diagnose step by step:**

1. **Check ESP32 status:**
   - Is ESP32 powered on?
   - Is it connected to WiFi? (check serial monitor)
   
2. **Verify ESP32 IP address:**
   - Check serial monitor when ESP32 boots
   - Check router's connected devices
   - The IP might have changed from what's in `esp32_proxy.py`

3. **Test network connectivity:**
   ```powershell
   # Check laptop's WiFi network
   netsh wlan show interfaces
   
   # Try to ping ESP32
   ping 192.168.184.110
   ```
   
4. **CRITICAL: Same WiFi network check:**
   - Laptop and ESP32 MUST be on the exact same WiFi network
   - Not just same router, but same SSID (2.4GHz vs 5GHz matters!)
   - The Cloudflare tunnel only exposes the proxy - it doesn't help proxy reach ESP32
   
5. **Fix the IP in esp32_proxy.py:**
   - Line 7: `ESP32_URL = "http://CORRECT_IP/getKey"`
   - Restart proxy after changing

### Running on different laptop
If you move to a different laptop:
1. ESP32 and new laptop must be on **same WiFi network**
2. Get ESP32's IP address (check your router or ESP32 serial output)
3. Update `esp32_proxy.py` with correct ESP32 IP
4. Run proxy: `python esp32_proxy.py`
5. Test locally first: `curl http://localhost:5000/getKey`
6. If local works, then start cloudflared tunnel

## Network Configuration

### Same WiFi Network (Simple)
- Laptop and ESP32 on same WiFi
- Access via: `http://localhost:5000/getKey`
- Tablet must be on same network OR use Cloudflare tunnel

### Cloudflare Tunnel (Remote Access)
- Laptop runs proxy + cloudflared
- **Quick tunnel**: Tablet accesses via: `https://random-words.trycloudflare.com/getKey`
- **Custom tunnel**: Tablet accesses via: `https://esp32-proxy.yourdomain.com/getKey`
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
