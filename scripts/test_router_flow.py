import asyncio
import sys
import os

# Core path hack to import project modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.bus import MessageBus
from src.agents.router_agent import RouterAgent
from src.models.message import Message

class MockLLM:
    """Simple mock for the LLMProvider generate method."""
    def __init__(self, target_topic):
        self.target_topic = target_topic
    async def generate(self, prompt):
        return self.target_topic

async def test_router_flow():
    # 1. Initialize Bus
    bus = MessageBus()
    
    # 2. Config for Router
    config = {
        "provider_type": "none",
        "provider_config": {}
    }
    
    # 3. Initialize Router
    router = RouterAgent(
        name="Receptionist",
        role="Router",
        department="System",
        bus=bus,
        config=config
    )
    # Manually override the provider with our controlled mock
    router.provider = MockLLM("engineering.senior_dev")
    
    # 4. Subscribe a dummy listener to the target topic
    received_event = asyncio.Event()
    received_message_content = ""

    async def dev_callback(msg: Message):
        nonlocal received_message_content
        received_message_content = msg.content
        print(f"--- SUCCESS: Engineering.Senior_Dev received re-routed message: '{received_message_content}' ---")
        received_event.set()

    bus.register("engineering.senior_dev", dev_callback)

    # 5. Create a human message directed at the router
    human_msg = Message(
        sender_id="user.123",
        target_id="system.receptionist",
        content="I need help with a Python memory leak."
    )

    print(f"--- Publishing human message to '{human_msg.target_id}' ---")
    await bus.publish(human_msg)

    # 6. Start the bus loop
    bus_task = asyncio.create_task(bus.start())

    # 7. Wait for the re-routed message to arrive at the dev topic
    try:
        await asyncio.wait_for(received_event.wait(), timeout=5.0)
        print("Test Passed: Message was correctly re-routed.")
    except asyncio.TimeoutError:
        print("Test Failed: Message was NOT re-routed within timeout.")
    finally:
        bus_task.cancel()

if __name__ == "__main__":
    asyncio.run(test_router_flow())
