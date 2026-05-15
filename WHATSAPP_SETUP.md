# WhatsApp Integration Setup Guide

This project uses **whatsapp-web.js**, a Node.js library that automates WhatsApp messaging through the WhatsApp Web client.

## Why whatsapp-web.js?

- ✅ No need for Twilio credits or API keys
- ✅ Uses your personal WhatsApp account
- ✅ Supports media, messages, and all WhatsApp features
- ✅ Real WhatsApp backend (more reliable)
- ✅ Better for high-volume batch messaging

## Architecture

The integration uses a **microservices approach**:

```
┌─────────────────────┐
│   Python Project    │
│  (ML_Project/)      │
└──────────┬──────────┘
           │ HTTP API (port 3000)
           ▼
┌─────────────────────────┐
│  Node.js Service        │
│  (whatsapp-service/)    │
│  - Express API          │
│  - whatsapp-web.js      │
│  - Chromium browser     │
└─────────────────────────┘
```

**Benefits:**

- Python and Node.js are decoupled
- WhatsApp service can be restarted independently
- Easy to scale or use in other projects
- Minimal Python dependencies

## Prerequisites

- **Python 3.8+** - for ML project
- **Node.js v18+** - for WhatsApp service
  - Check: `node -v`
  - If older: Install from https://nodejs.org/

## Installation

### 1. Setup WhatsApp Service

```bash
# Navigate to service directory
cd whatsapp-service

# Install Node.js dependencies
npm install

# Copy environment file
copy .env.example .env
```

### 2. Configure Environment (Optional)

Edit `whatsapp-service/.env` if you want to change the port:

```env
PORT=3000
```

### 3. Authenticate WhatsApp

```bash
# Start the service
npm start

# You should see output like:
# WhatsApp service running on http://localhost:3000
# QR Code received. Scan it with your phone.
```

Then:

1. Visit http://localhost:3000/qr in your browser
2. Scan the QR code with your **WhatsApp mobile app camera**
3. Wait 10-15 seconds for authentication
4. You should see: `WhatsApp client is ready!`

**Note:** The session persists in `.wwebjs_auth/` folder. You only need to scan QR once.

### 4. Setup Python Client

In your main Python project:

```bash
# Install Python dependencies (includes requests)
pip install -r requirements.txt
```

Update `.env` in project root:

```env
MONGO_URI=mongodb://localhost:27017
WHATSAPP_SERVICE_URL=http://localhost:3000
```

## Usage

### Check Service Status

```python
from services.whatsapp_client import get_whatsapp_client

client = get_whatsapp_client()
if client.health_check():
    print("✅ WhatsApp service is ready!")
```

### Send Single Message

```python
from services.whatsapp_client import get_whatsapp_client

client = get_whatsapp_client()
result = client.send_message(
    phone_number="919876543210",
    message="Hello! Your demand prediction is 50kg."
)
print(f"Sent! Message ID: {result['messageId']}")
```

### Send Batch Messages

```python
from services.whatsapp_client import get_whatsapp_client

client = get_whatsapp_client()
result = client.send_batch(
    recipients=["919876543210", "919123456789", "919111111111"],
    message="Hello! Your demand prediction is 50kg."
)
print(f"Sent: {result['totalSent']}, Failed: {result['totalFailed']}")
```

### Integration in main.py

Example of how to integrate into your CLI:

```python
# In main.py or your command handler

from services.whatsapp_client import get_whatsapp_client, WhatsAppServiceClient
from services.demand_service import get_prediction

def predict_whatsapp():
    """Send prediction via WhatsApp to a user."""
    client = get_whatsapp_client()

    # Check service is ready
    if not client.health_check():
        print("❌ WhatsApp service not running!")
        print(f"Start it: cd whatsapp-service && npm start")
        print(f"Then scan QR at: {client.get_qr_code_url()}")
        return

    user_id = input("Enter user ID: ")
    prediction = get_prediction(user_id)

    user = db.get_user(user_id)
    message = f"Your prediction: {prediction:.1f}kg"

    try:
        result = client.send_message(user['phone'], message)
        print(f"✅ Message sent! ID: {result['messageId']}")
    except Exception as e:
        print(f"❌ Failed: {e}")
```

### Full Example

See [examples/whatsapp_integration_example.py](examples/whatsapp_integration_example.py) for complete working examples.

## Troubleshooting

### Service won't start

```
Error: Cannot find module 'express'
→ Run: npm install
```

### "Client not ready" when sending

```
→ Wait 10-15 seconds after QR scan
→ Check: curl http://localhost:3000/health
→ If still not ready, check browser logs
```

### "Contact not found" error

```
→ Verify phone number format: 91 + 10 digits
→ Example: 919876543210 (not +91987654321 or other formats)
→ For other countries: use country code + number
```

### Messages not sending but no error

```
→ WhatsApp account may be logged in elsewhere
→ Open your mobile phone's WhatsApp and refresh
→ Service will automatically reconnect
```

### QR code not appearing

```
→ Check browser history: http://localhost:3000/qr
→ Restart service: npm start
→ Ensure port 3000 is not in use: lsof -i :3000 (Linux/Mac)
```

### Port 3000 already in use

```
→ Kill process: sudo kill -9 $(lsof -t -i:3000)
→ Or change PORT in .env and restart
```

## Running Both Services Simultaneously

In two separate terminals:

**Terminal 1: WhatsApp Service**

```bash
cd whatsapp-service
npm start
```

**Terminal 2: Python Application**

```bash
python main.py predict-whatsapp
```

## Production Deployment

For deployment on a server:

1. **Server Setup:**
   - Install Node.js v18+
   - Install Python 3.8+
   - MongoDB instance

2. **WhatsApp Service:**

   ```bash
   # Authenticate once (scan QR)
   npm start

   # Then run with process manager (pm2)
   npm install -g pm2
   pm2 start server.js --name "whatsapp-service"
   pm2 startup
   pm2 save
   ```

3. **Update Python .env:**
   ```env
   WHATSAPP_SERVICE_URL=http://your-server-ip:3000
   ```

## API Reference

### Health Check

```
GET /health

Response: {"status": "ready", "hasClient": true}
```

### Get QR Code

```
GET /qr

Response: HTML page with QR code image
```

### Send Message

```
POST /send-message
Content-Type: application/json

Body:
{
  "phoneNumber": "919876543210",
  "message": "Your prediction: 50kg"
}

Response:
{
  "success": true,
  "messageId": "wamid.xxx",
  "timestamp": 1234567890
}
```

### Send Batch

```
POST /send-batch
Content-Type: application/json

Body:
{
  "recipients": ["919876543210", "919123456789"],
  "message": "Your prediction: 50kg"
}

Response:
{
  "totalSent": 2,
  "totalFailed": 0,
  "results": [...],
  "errors": []
}
```

### Logout

```
POST /logout

Response: {"success": true, "message": "Logged out successfully"}
```

## Important Notes

⚠️ **Account Requirements:**

- Use a dedicated WhatsApp account for this service
- Account must be active on at least one device
- Account must be able to receive WhatsApp Web login
- Some accounts may be restricted by WhatsApp (too many messages, etc.)

⚠️ **Rate Limiting:**

- WhatsApp may throttle messages if sent too quickly
- Add delays between batch sends for large volumes
- Respect user's WhatsApp notification settings

⚠️ **Security:**

- Keep `.wwebjs_auth/` directory secure
- Don't commit session files to git (already in .gitignore)
- Change WhatsApp password if service is compromised

## Need Help?

- WhatsApp Web.js Docs: https://docs.wwebjs.dev/
- WhatsApp Web Limitations: https://docs.wwebjs.dev/guide/authentication.html#limitations-and-things-to-know
- Node.js Issues: https://nodejs.org/
