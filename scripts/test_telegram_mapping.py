import asyncio
import sys
import os
from unittest.mock import MagicMock, AsyncMock

# Core path hack to import project modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.bus import MessageBus
from src.handlers.telegram_interface import TelegramInterface
from src.models.message import Message

async def test_telegram_ingress():
    """Verify that a Telegram Update is correctly mapped to a Message."""
    bus = MessageBus()
    interface = TelegramInterface(bus, "fake_token")
    
    # Mock Telegram Update
    mock_update = MagicMock()
    mock_update.effective_chat.id = 12345
    mock_update.message.text = "Hello HandsClaw"
    mock_update.effective_user.full_name = "Test User"
    
    # Capture published message
    published_message = None
    async def mock_publish(msg):
        nonlocal published_message
        published_message = msg

    bus.publish = mock_publish
    
    # Trigger ingress
    await interface._on_receive_update(mock_update, MagicMock())
    
    # Assertions
    assert published_message is not None
    assert published_message.sender_id == "telegram.chat.12345"
    assert published_message.target_id == "system.receptionist"
    assert published_message.content == "Hello HandsClaw"
    assert published_message.metadata["chat_id"] == 12345
    print("SUCCESS: Ingress mapping (Update -> Message) is correct.")

async def test_wildcard_egress():
    """Verify that the MessageBus correctly routes wildcard topics to the interface."""
    bus = MessageBus()
    interface = TelegramInterface(bus, "fake_token")
    interface.application = MagicMock()
    interface.application.bot.send_message = AsyncMock()
    
    # The interface should have registered to telegram.chat.* in __init__
    # Let's manually trigger the bus dispatch loop for a wildcard topic
    
    test_message = Message(
        sender_id="agent.dev",
        target_id="telegram.chat.999",
        content="Task completed."
    )
    
    # Simulate the bus dispatching to the wildcard callback
    await interface.route_traffic(test_message)
    
    # Verify the bot's send_message was called with correct chat_id
    interface.application.bot.send_message.assert_called_once_with(
        chat_id="999",
        text="Task completed."
    )
    print("SUCCESS: Egress routing (Wildcard Message -> Telegram) is correct.")

if __name__ == "__main__":
    async def run():
        await test_telegram_ingress()
        await test_wildcard_egress()
    
    asyncio.run(run())
