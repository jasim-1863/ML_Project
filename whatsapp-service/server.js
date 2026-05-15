const express = require("express");
const bodyParser = require("body-parser");
const fs = require("fs");
const path = require("path");
const { Client, LocalAuth } = require("whatsapp-web.js");
const QRCode = require("qrcode");
require("dotenv").config();

const app = express();
app.use(bodyParser.json());

const PORT = process.env.PORT || 3000;
let client = null;
let isReady = false;
let qrCode = null;

// Initialize WhatsApp Client
function initializeWhatsApp() {
  const authPath = path.join(__dirname, ".wwebjs_auth");

  client = new Client({
    authStrategy: new LocalAuth({
      clientId: "default",
      dataPath: authPath,
    }),
    puppeteer: {
      args: [
        "--no-sandbox",
        "--disable-setuid-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--single-process=false"
      ],
      headless: true,
      timeout: 60000,
    },
  });

  client.on("qr", (qr) => {
    console.log("QR Code received. Scan it with your phone.");
    qrCode = qr;
    // Generate QR code image for display
    QRCode.toDataURL(qr, (err, url) => {
      if (!err) {
        console.log(
          "QR Code URL generated. Navigate to http://localhost:" +
            PORT +
            "/qr to scan",
        );
      }
    });
  });

  client.on("ready", () => {
    console.log("WhatsApp client is ready!");
    isReady = true;
    qrCode = null;
  });

  client.on("authenticated", () => {
    console.log("WhatsApp authenticated!");
  });

  client.on("auth_failure", (msg) => {
    console.error("Authentication failure:", msg);
    isReady = false;
  });

  client.on("disconnected", (reason) => {
    console.log("Client was logged out:", reason);
    isReady = false;
  });

  client.on("error", (err) => {
    console.error("WhatsApp client error:", err);
    isReady = false;
  });

  try {
    client.initialize();
  } catch (error) {
    console.error("Failed to initialize client:", error);
    isReady = false;
  }
}

// REST API Endpoints

// Health check
app.get("/health", (req, res) => {
  res.json({
    status: isReady ? "ready" : "initializing",
    hasClient: client !== null,
  });
});

// Get QR Code
app.get("/qr", (req, res) => {
  if (!qrCode) {
    return res
      .status(400)
      .json({
        error: "No QR code available. Client may already be authenticated.",
      });
  }
  QRCode.toDataURL(qrCode, (err, url) => {
    if (err) {
      return res.status(500).json({ error: "Failed to generate QR code" });
    }
    res.send(`<html><body><img src="${url}" /></body></html>`);
  });
});

// Send message
app.post("/send-message", async (req, res) => {
  const { phoneNumber, message } = req.body;

  if (!phoneNumber || !message) {
    return res
      .status(400)
      .json({ error: "phoneNumber and message are required" });
  }

  if (!isReady) {
    return res
      .status(503)
      .json({ error: "WhatsApp client is not ready. Scan QR code first." });
  }

  try {
    // Format phone number: ensure it's in international format (e.g., 919876543210@c.us)
    let chatId = phoneNumber.replace(/\D/g, ""); // Remove non-digits
    if (!chatId.startsWith("91")) {
      chatId = "91" + chatId; // Add India country code if missing
    }
    chatId = chatId + "@c.us";

    const response = await client.sendMessage(chatId, message);
    res.json({
      success: true,
      messageId: response.id.id,
      timestamp: response.timestamp,
    });
  } catch (error) {
    res.status(500).json({
      success: false,
      error: error.message,
    });
  }
});

// Send message to multiple recipients (batch)
app.post("/send-batch", async (req, res) => {
  const { recipients, message } = req.body;

  if (!recipients || !Array.isArray(recipients) || recipients.length === 0) {
    return res
      .status(400)
      .json({ error: "recipients (array) and message are required" });
  }

  if (!message) {
    return res.status(400).json({ error: "message is required" });
  }

  if (!isReady) {
    return res
      .status(503)
      .json({ error: "WhatsApp client is not ready. Scan QR code first." });
  }

  const results = [];
  const errors = [];

  for (const phoneNumber of recipients) {
    try {
      let chatId = phoneNumber.replace(/\D/g, "");
      if (!chatId.startsWith("91")) {
        chatId = "91" + chatId;
      }
      chatId = chatId + "@c.us";

      const response = await client.sendMessage(chatId, message);
      results.push({
        phoneNumber,
        success: true,
        messageId: response.id.id,
      });
    } catch (error) {
      errors.push({
        phoneNumber,
        error: error.message,
      });
    }
  }

  res.json({
    totalSent: results.length,
    totalFailed: errors.length,
    results,
    errors,
  });
});

// Logout
app.post("/logout", async (req, res) => {
  if (!client) {
    return res.status(400).json({ error: "No client initialized" });
  }

  try {
    await client.logout();
    isReady = false;
    res.json({ success: true, message: "Logged out successfully" });
  } catch (error) {
    res.status(500).json({
      success: false,
      error: error.message,
    });
  }
});

// Start server
app.listen(PORT, () => {
  console.log(`WhatsApp service running on http://localhost:${PORT}`);
  
  // Initialize with error recovery
  const initWithRetry = () => {
    try {
      initializeWhatsApp();
    } catch (error) {
      console.error("Initialization error:", error.message);
      console.log("Retrying in 5 seconds...");
      setTimeout(initWithRetry, 5000);
    }
  };
  
  initWithRetry();
});

// Graceful shutdown
process.on("SIGINT", async () => {
  console.log("Shutting down...");
  if (client) {
    await client.destroy();
  }
  process.exit(0);
});

// Handle uncaught errors
process.on("uncaughtException", (error) => {
  console.error("Uncaught Exception:", error.message);
  console.log("Service will restart in 10 seconds...");
  setTimeout(() => {
    console.log("Restarting service...");
    isReady = false;
    client = null;
    initializeWhatsApp();
  }, 10000);
});

process.on("unhandledRejection", (reason, promise) => {
  console.error("Unhandled Rejection at:", promise, "reason:", reason);
});
