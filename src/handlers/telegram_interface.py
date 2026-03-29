import logging
from src.handlers.system_handler import SystemHandler
from src.core.bus import MessageBus
from src.models.message import Message

logger = logging.getLogger(__name__)

class TelegramInterface(SystemHandler):
    """
    Concrete SystemHandler wrapping Telegram functionality using zero dependencies on other logic.
    """
    def __init__(self, bus: MessageBus, token: str):
        # We enforce a generic interface ID for incoming and outgoing telegram traffic routing
        super().__init__(name="Telegram_Bot", bus=bus, topic_id="telegram.system.alert")
        self.bot_token = token
        
    async def route_traffic(self, message: Message) -> None:
        """From Bus -> Real Telegram User"""
        await self.send_reply(message)

    async def start_polling(self) -> None:
        """Mock method for Telegram API initialization"""
        logger.info(f"TelegramInterface started polling with Token '{self.bot_token[:5]}...'")

    async def send_reply(self, message: Message) -> None:
        """Push AI response visually to correct chat.id"""
        logger.info(f"Telegram Egress -> Sending via Telegram: {message.content}")

    async def _on_receive_update(self, update: dict) -> None:
        """Intercepts internal update dictionaries directly from the python-telegram-bot wrapper"""
        # Formulate payload back into standard structured Message routing natively
        ingressed = Message(
            sender_id="telegram.user",
            target_id="system.router",
            content=update.get('text', '')
        )
        await self.bus.publish(ingressed)
