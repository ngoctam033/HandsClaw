import asyncio
import sys
import os

# Core path hack to import project modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.bus import MessageBus
from src.agents.base_agent import Agent
from src.models.message import Message

class ConcreteAgent(Agent):
    """Simple concrete implementation to test the Agent base class."""
    async def execute(self, message: Message) -> None:
        # We can just call super().execute() since it's implemented now
        await super().execute(message)

async def test_agent_flow():
    # 1. Initialize Bus
    bus = MessageBus()
    
    # 2. Define target agent config (Gemini is easiest to use as it's mocked)
    config = {
        "provider_type": "gemini",
        "provider_config": {
            "model_name": "mock-model"
        }
    }
    
    # 3. Initialize Agent
    agent = ConcreteAgent(
        name="TestBot",
        role="Tester",
        department="Quality",
        bus=bus,
        config=config
    )
    
    # 4. Create a test message
    test_message = Message(
        sender_id="caller.topic",
        target_id=agent.topic_id,
        content="Tell me a joke."
    )
    
    print(f"--- Sending Message to Topic '{agent.topic_id}' ---")
    
    # 5. Start a small listener for the response in the background
    response_received = asyncio.Event()
    received_content = ""

    async def mock_caller_callback(msg: Message):
        nonlocal received_content
        received_content = msg.content
        print(f"--- Received Response from '{msg.sender_id}': '{received_content}' ---")
        response_received.set()

    bus.register("caller.topic", mock_caller_callback)

    # 6. Publish the message
    await bus.publish(test_message)

    # 7. Start the bus loop (async task)
    bus_task = asyncio.create_task(bus.start())

    # 8. Wait for the Event to be set (timeout after 5s)
    try:
        await asyncio.wait_for(response_received.wait(), timeout=5.0)
        print("Test Passed: Response received successfully.")
    except asyncio.TimeoutError:
        print("Test Failed: Response not received within timeout.")
    finally:
        bus_task.cancel()

if __name__ == "__main__":
    async def run():
        # Ensure project modules are importable
        # Update: use PYTHONPATH instead if needed, but the sys.path.append should work
        await test_agent_flow()
        
    asyncio.run(run())
