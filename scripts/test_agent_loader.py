import asyncio
import sys
import os

# Core path hack to import project modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.core.bus import MessageBus
from src.utils.loader import AgentLoader

async def test_agent_loader():
    # 1. Initialize Bus
    bus = MessageBus()
    
    # 2. Initialize Loader with the real config path
    config_path = os.path.join(project_root, "config", "agents.yaml")
    loader = AgentLoader(bus, config_path)
    
    # 3. Load Agents
    print(f"--- Loading Agents from {config_path} ---")
    agents = loader.load_agents()
    
    # 4. Verify results
    print(f"Total agents instantiated: {len(agents)}")
    assert len(agents) >= 2, "Should have at least 2 agents from config"
    
    # 5. Check MessageBus Registry for registered topics
    # Topics are formatted as 'department.name'
    expected_topics = ["engineering.senior_dev", "system.telegram_bot"]
    
    print("Verifying MessageBus Registry...")
    for topic in expected_topics:
        callback = bus._registry.get(topic)
        if callback:
            print(f"SUCCESS: Topic '{topic}' is registered.")
        else:
            print(f"FAILURE: Topic '{topic}' is NOT registered.")
            # Some implementations might lowercase differently, let's check keys
            print(f"Available topics: {list(bus._registry.keys())}")
            assert False, f"Missing topic: {topic}"

    print("\n--- All checks passed successfully! ---")

if __name__ == "__main__":
    async def run():
        await test_agent_loader()
    
    asyncio.run(run())
