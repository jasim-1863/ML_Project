#!/usr/bin/env python3
"""
Example script showing how to use WhatsApp service integration.
This demonstrates sending messages to users via the whatsapp-web.js service.
"""

from services.whatsapp_client import get_whatsapp_client
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def send_prediction_via_whatsapp(user_phone: str, prediction_kg: float):
    """
    Send a demand prediction to a user via WhatsApp.
    
    Args:
        user_phone: User's phone number (e.g., "919876543210")
        prediction_kg: Predicted demand in kg
    """
    client = get_whatsapp_client()
    
    # Check if service is ready
    if not client.health_check():
        logger.error("WhatsApp service not ready. Start it with: cd whatsapp-service && npm start")
        logger.info(f"QR Code available at: {client.get_qr_code_url()}")
        return False
    
    # Prepare message
    message = f"🔔 Your Batter Demand Prediction\n\n"
    message += f"📦 Predicted Demand: {prediction_kg:.2f} kg\n"
    message += f"📅 For Tomorrow\n"
    message += f"💡 Plan your inventory accordingly!"
    
    try:
        result = client.send_message(user_phone, message)
        logger.info(f"Message sent successfully to {user_phone}")
        logger.info(f"Message ID: {result.get('messageId')}")
        return True
    except Exception as e:
        logger.error(f"Failed to send message: {e}")
        return False


def send_predictions_batch(users_data: list):
    """
    Send predictions to multiple users.
    
    Args:
        users_data: List of dicts with 'phone' and 'prediction' keys
                   Example: [
                       {"phone": "919876543210", "prediction": 50.5},
                       {"phone": "919123456789", "prediction": 75.2}
                   ]
    """
    client = get_whatsapp_client()
    
    if not client.health_check():
        logger.error("WhatsApp service not ready. Start it with: cd whatsapp-service && npm start")
        return
    
    phone_numbers = [user["phone"] for user in users_data]
    
    # Prepare batch message (same for all users)
    message = "🔔 Your Daily Batter Demand Prediction 📦\n"
    message += "Please check your personalized message!\n"
    message += "💡 Plan your inventory accordingly!"
    
    try:
        result = client.send_batch(phone_numbers, message)
        logger.info(f"Batch send completed: {result['totalSent']} sent, {result['totalFailed']} failed")
        
        if result['totalFailed'] > 0:
            logger.warning("Failed sends:")
            for error in result['errors']:
                logger.warning(f"  {error['phoneNumber']}: {error['error']}")
    except Exception as e:
        logger.error(f"Batch send failed: {e}")


def check_whatsapp_service_status():
    """Check if WhatsApp service is running and authenticated."""
    client = get_whatsapp_client()
    
    if client.health_check():
        logger.info("✅ WhatsApp service is ready!")
        return True
    else:
        logger.error("❌ WhatsApp service is not ready")
        logger.info(f"To authenticate:")
        logger.info(f"1. Start service: cd whatsapp-service && npm start")
        logger.info(f"2. Scan QR code at: {client.get_qr_code_url()}")
        logger.info(f"3. Wait for 'WhatsApp client is ready!' message")
        return False


# Example usage
if __name__ == "__main__":
    # Check service status
    print("\n=== Checking WhatsApp Service Status ===")
    check_whatsapp_service_status()
    
    # Example: Send single message
    print("\n=== Sending Single Message ===")
    send_prediction_via_whatsapp(
        user_phone="919876543210",
        prediction_kg=50.5
    )
    
    # Example: Send batch messages
    print("\n=== Sending Batch Messages ===")
    users = [
        {"phone": "919876543210", "prediction": 50.5},
        {"phone": "919123456789", "prediction": 75.2},
        {"phone": "919111111111", "prediction": 60.0}
    ]
    send_predictions_batch(users)
