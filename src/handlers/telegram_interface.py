import asyncio
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

from src.handlers.system_handler import SystemHandler
from src.core.bus import MessageBus
from src.models.message import Message

logger = logging.getLogger(__name__)

class TelegramInterface(SystemHandler):
    """
    Concrete SystemHandler wrapping Telegram functionality.
    Translates Telegram Updates into HandsClaw Messages and vice versa.
    """
    def __init__(self, bus: MessageBus, token: str):
        # We subscribe to a wildcard topic to catch all responses destined for telegram chats
        super().__init__(name="Telegram_Bot", bus=bus, topic_id="telegram.chat.*")
        self.bot_token = token
        self.application = None
        
    async def route_traffic(self, message: Message) -> None:
        """
        Callback triggered by the MessageBus when a message for 'telegram.chat.*' arrives.
        Extracts the chat ID and sends the message content to the real user.
        """
        await self.send_reply(message)

    async def start_polling(self) -> None:
        """
        Initializes the Telegram Application and starts receiving updates.
        """
        self.application = ApplicationBuilder().token(self.bot_token).build()
        
        # Add handler for incoming text messages
        self.application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), self._on_receive_update))
        
        # Initialize and start the application
        await self.application.initialize()
        await self.application.start()
        await self.application.updater.start_polling()
        
        logger.info(f"TelegramInterface started polling with Token '{self.bot_token[:5]}...'")

    async def send_reply(self, message: Message) -> None:
        """
        Parses the chat ID from the target_id (e.g., 'telegram.chat.123') and sends text.
        """
        try:
            # target_id format: telegram.chat.<chat_id>
            chat_id = message.target_id.split(".")[-1]
            await self.application.bot.send_message(chat_id=chat_id, text=message.content)
            logger.info(f"Telegram Egress -> Sent to {chat_id}: {message.content[:20]}...")
        except Exception as e:
            logger.error(f"Telegram Egress Failed: {e}")

    async def _on_receive_update(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """
        Telegram Callback: Converts a Telegram Update into a HandsClaw Message.
        """
        if not update.effective_chat or not update.message or not update.message.text:
            return

        chat_id = update.effective_chat.id
        user_text = update.message.text

        # 1. Formulate payload into standard structured Message routing
        ingressed = Message(
            sender_id=f"telegram.chat.{chat_id}",
            target_id="system.receptionist", # Always route human input to the Receptionist/Router
            content=user_text,
            metadata={
                "chat_id": chat_id,
                "user_name": update.effective_user.full_name if update.effective_user else "Unknown"
            }
        )
        
        # 2. Publish to internal Bus
        logger.info(f"Telegram Ingress -> Received from {chat_id}: {user_text[:20]}...")
        await self.bus.publish(ingressed)

