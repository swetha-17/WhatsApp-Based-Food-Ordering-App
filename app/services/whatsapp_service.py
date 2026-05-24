import os
import datetime
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

class WhatsAppService:
    def __init__(self):
        self.account_sid = os.getenv("TWILIO_ACCOUNT_SID")
        self.auth_token = os.getenv("TWILIO_AUTH_TOKEN")
        self.twilio_number = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+14155238886")
        
        self.client = None
        if self.account_sid and self.auth_token and self.account_sid != "your_account_sid_here":
            try:
                self.client = Client(self.account_sid, self.auth_token)
            except Exception as e:
                print(f"Failed to initialize Twilio client: {e}")
                
        self.log_file = "whatsapp_mock_log.txt"

    def _send_message(self, to_number: str, message: str):
        # Format the number if missing whatsapp: prefix
        if not to_number.startswith("whatsapp:"):
            to_number = f"whatsapp:{to_number}"

        # If twilio client is active, send real message
        if self.client:
            try:
                msg = self.client.messages.create(
                    body=message,
                    from_=self.twilio_number,
                    to=to_number
                )
                print(f"Twilio Message Sent to {to_number}: SID {msg.sid}")
                return True
            except TwilioRestException as e:
                print(f"Twilio Error: {e}")

        # Fallback to local logging
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] MOCK TO: {to_number} | MESSAGE: {message}\n"
        print(f"WhatsApp Service -> {log_entry.strip()}")
        with open(self.log_file, "a") as f:
            f.write(log_entry)
        return True

    def send_order_confirmation(self, order_id: int, to_number: str, customer_name: str, total_price: float):
        message = f"Hello {customer_name}! Your order #{order_id} has been received. Total: ${total_price:.2f}. We will notify you when it's preparing."
        return self._send_message(to_number, message)

    def send_status_update(self, order_id: int, to_number: str, customer_name: str, status: str):
        message = f"Hi {customer_name}, update on order #{order_id}: The status is now '{status}'."
        return self._send_message(to_number, message)

    def send_cancellation_message(self, order_id: int, to_number: str, customer_name: str):
        message = f"Hi {customer_name}, we're sorry but your order #{order_id} has been canceled."
        return self._send_message(to_number, message)

whatsapp_service = WhatsAppService()
