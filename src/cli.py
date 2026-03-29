import asyncio
import logging
import argparse
import os
from dotenv import load_dotenv

from src.core.bus import MessageBus
from src.utils.loader import AgentLoader
from src.handlers.telegram_interface import TelegramInterface

def setup_logging(level=logging.INFO):
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

async def main():
    # 1. Load Environment Variables
    load_dotenv()
    
    # 2. Parse CLI Arguments
    parser = argparse.ArgumentParser(description="HandsClaw: AI Agent Company Simulator")
    parser.add_argument("--config", default="config/agents.yaml", help="Path to agents YAML config")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    
    # 3. Setup Logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_logging(level=log_level)
    logger = logging.getLogger("HandsClaw.CLI")
    
    logger.info("Starting HandsClaw Simulator...")
    
    # 4. Initialize Core Components
    bus = MessageBus()
    
    # 5. Load Agents
    config_path = args.config
    if not os.path.exists(config_path):
        logger.error(f"Config file not found: {config_path}")
        return
        
    loader = AgentLoader(bus, config_path)
    agents = loader.load_agents()
    logger.info(f"Loaded {len(agents)} agents.")
    
    # 6. Initialize Interfaces
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
    tasks = []
    
    if telegram_token and telegram_token != "your_telegram_bot_token_here":
        telegram = TelegramInterface(bus, telegram_token)
        tasks.append(asyncio.create_task(telegram.start_polling()))
        logger.info("Telegram Interface initialized and starting polling.")
    else:
        logger.warning("TELEGRAM_BOT_TOKEN not found in environment. Skipping Telegram interface.")
    
    # 7. Start the MessageBus Loop
    tasks.append(asyncio.create_task(bus.start()))
    
    # 8. Wait for all tasks to complete (they won't unless interrupted)
    try:
        logger.info("HandsClaw is now live. Press Ctrl+C to shutdown.")
        await asyncio.gather(*tasks)
    except asyncio.CancelledError:
        logger.info("Shutdown requested.")
    except KeyboardInterrupt:
        logger.info("Stopping services...")
    finally:
        # Graceful cleanup if needed
        logger.info("HandsClaw offline.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
