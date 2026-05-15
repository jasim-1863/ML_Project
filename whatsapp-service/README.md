# WhatsApp Service

A Node.js REST API service for sending WhatsApp messages using whatsapp-web.js.

## Prerequisites

- Node.js v18 or higher
- npm or yarn

## Installation

```bash
cd whatsapp-service
npm install
```

## Setup

1. Create `.env` file:

```
PORT=3000
```

2. Start the service:

```bash
npm start
```

3. On first run, you'll see a QR code. Scan it with your phone's WhatsApp camera:
   - Navigate to `http://localhost:3000/qr`
   - Scan the QR code with your WhatsApp mobile app
   - Service will automatically authenticate

## API Endpoints

### Health Check

```
GET /health
```

Response:

```json
{
  "status": "ready",
  "hasClient": true
}
```

### Get QR Code

```
GET /qr
```

Returns: HTML page with QR code image

### Send Single Message

```
POST /send-message
Content-Type: application/json

{
  "phoneNumber": "919876543210",
  "message": "Hello! Your demand prediction is 50kg."
}
```

Response:

```json
{
  "success": true,
  "messageId": "wamid.xxx",
  "timestamp": 1234567890
}
```

### Send Batch Messages

```
POST /send-batch
Content-Type: application/json

{
  "recipients": ["919876543210", "919123456789", "919111111111"],
  "message": "Hello! Your demand prediction is 50kg."
}
```

Response:

```json
{
  "totalSent": 2,
  "totalFailed": 1,
  "results": [
    {
      "phoneNumber": "919876543210",
      "success": true,
      "messageId": "wamid.xxx"
    }
  ],
  "errors": [
    {
      "phoneNumber": "919111111111",
      "error": "Contact not found"
    }
  ]
}
```

### Logout

```
POST /logout
```

## Usage with Python

See [../README.md](../README.md) for Python integration examples.

## Troubleshooting

**QR Code not appearing:**

- Check if the service is running: `GET /health`
- Ensure Node.js is v18+: `node -v`

**"Client not ready" error:**

- Scan the QR code at `http://localhost:3000/qr`
- Wait 10-15 seconds for authentication to complete

**Messages not sending:**

- Ensure the WhatsApp account is active (not logged in elsewhere)
- Verify phone number format (should be 10 digits for India, 91xxxxxxxxxx@c.us)
- Check network connectivity

**Permission denied errors on Windows:**

- May need to install build tools: `npm install --global windows-build-tools`
- Or run as Administrator

## Notes

- Session persists in `.wwebjs_auth/` directory - you only need to scan QR once
- Phone number format: Use country code + number (e.g., 919876543210 for India)
- Messages support plain text and emoji
