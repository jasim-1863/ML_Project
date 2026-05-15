import requests
import logging
from typing import List, Dict, Optional
from config.settings import WHATSAPP_SERVICE_URL

logger = logging.getLogger(__name__)


class WhatsAppServiceClient:
    """Client for communicating with whatsapp-web.js service."""

    def __init__(self, service_url: str = WHATSAPP_SERVICE_URL):
        """
        Initialize WhatsApp service client.
        
        Args:
            service_url: URL of the whatsapp-web.js service (default: http://localhost:3000)
        """
        self.service_url = service_url
        self.timeout = 10

    def health_check(self) -> bool:
        """
        Check if WhatsApp service is running and ready.
        
        Returns:
            True if service is ready, False otherwise
        """
        try:
            response = requests.get(f"{self.service_url}/health", timeout=self.timeout)
            data = response.json()
            return data.get("status") == "ready"
        except Exception as e:
            logger.error(f"Health check failed: {e}")
            return False

    def send_message(self, phone_number: str, message: str) -> Dict:
        """
        Send a single WhatsApp message.
        
        Args:
            phone_number: Phone number in format 919876543210 or 98765 43210
            message: Message text to send
            
        Returns:
            Dict with success status, messageId, and timestamp
            
        Raises:
            requests.RequestException: If request fails
        """
        if not self.health_check():
            raise Exception("WhatsApp service is not ready. Please scan QR code first.")
        
        payload = {
            "phoneNumber": phone_number,
            "message": message
        }
        
        try:
            response = requests.post(
                f"{self.service_url}/send-message",
                json=payload,
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to send message to {phone_number}: {e}")
            raise

    def send_batch(self, recipients: List[str], message: str) -> Dict:
        """
        Send WhatsApp message to multiple recipients.
        
        Args:
            recipients: List of phone numbers in format 919876543210
            message: Message text to send to all recipients
            
        Returns:
            Dict with totalSent, totalFailed, results, and errors
            
        Raises:
            requests.RequestException: If request fails
        """
        if not self.health_check():
            raise Exception("WhatsApp service is not ready. Please scan QR code first.")
        
        payload = {
            "recipients": recipients,
            "message": message
        }
        
        try:
            response = requests.post(
                f"{self.service_url}/send-batch",
                json=payload,
                timeout=30  # Longer timeout for batch operations
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Batch send failed: {e}")
            raise

    def get_qr_code_url(self) -> str:
        """Get URL to access QR code for authentication."""
        return f"{self.service_url}/qr"

    def logout(self) -> Dict:
        """
        Logout from WhatsApp.
        
        Returns:
            Dict with success status
        """
        try:
            response = requests.post(f"{self.service_url}/logout", timeout=self.timeout)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Logout failed: {e}")
            raise


# Global client instance
_whatsapp_client = None


def get_whatsapp_client() -> WhatsAppServiceClient:
    """Get or create WhatsApp service client."""
    global _whatsapp_client
    if _whatsapp_client is None:
        _whatsapp_client = WhatsAppServiceClient()
    return _whatsapp_client
