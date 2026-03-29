import asyncio
import sys
import os
from unittest.mock import MagicMock, patch

# Core path hack to import project modules
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if project_root not in sys.path:
    sys.path.append(project_root)

from src.cli import main

async def test_cli_initialization():
    """Verify that the CLI initializes correctly from environment and config."""
    # Mock environment variables
    env_vars = {
        "TELEGRAM_BOT_TOKEN": "12345:fake_token",
        "OPENAI_API_KEY": "sk-fake-key"
    }
    
    # Mock command line arguments
    test_args = ["src.cli", "--config", "config/agents.yaml"]
    
    # Mock dependencies to prevent infinite loops and real API calls
    with patch.dict(os.environ, env_vars), \
         patch("sys.argv", test_args), \
         patch("src.handlers.telegram_interface.TelegramInterface.start_polling", return_value=asyncio.sleep(0)), \
         patch("src.core.bus.MessageBus.start", return_value=asyncio.sleep(0)), \
         patch("src.handlers.telegram_interface.ApplicationBuilder.build", return_value=MagicMock()):
        
        print("--- Testing CLI full initialization flow ---")
        
        # We use a timeout to ensure it doesn't hang if mocks fail
        try:
            # We wrap the main() in a task and cancel it immediately after it finishes initialization
            # Since main() gathers tasks, we can't easily stop it unless those tasks finish.
            # However, our mocked tasks return immediately.
            await asyncio.wait_for(main(), timeout=3.0)
            print("SUCCESS: CLI initialization logic executed without errors.")
        except asyncio.TimeoutError:
            print("TIMEOUT: CLI didn't finish initialization in time.")
        except Exception as e:
            print(f"FAILED: CLI initialization crashed. Reason: {e}")

if __name__ == "__main__":
    asyncio.run(test_cli_initialization())
