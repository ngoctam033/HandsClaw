import asyncio
import logging
from typing import Callable, Dict, Awaitable
from src.models.message import Message

logger = logging.getLogger(__name__)

class MessageBus:
    """
    The Mediator of HandsClaw. Wraps a single asyncio.Queue,
    facilitating all Decoupled P2P communications strictly via Pub/Sub Topics.
    """
    _instance = None

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(MessageBus, cls).__new__(cls, *args, **kwargs)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized: return
        self._queue = asyncio.Queue()
        self._registry: Dict[str, Callable[[Message], Awaitable[None]]] = {}
        self._wildcards: Dict[str, Callable[[Message], Awaitable[None]]] = {}
        self._initialized = True

    def register(self, target_id: str, callback: Callable[[Message], Awaitable[None]]) -> None:
        """
        Record a subscriber callback attached to a specific String Topic (`target_id`).
        Supports suffix wildcards (e.g., 'telegram.chat.*').
        """
        if target_id.endswith(".*"):
            prefix = target_id[:-1] # Store prefix including the dot
            self._wildcards[prefix] = callback
            logger.info(f"Bus: Registered Wildcard Topic '{target_id}' -> Agent Callback.")
        else:
            self._registry[target_id] = callback
            logger.info(f"Bus: Registered Topic '{target_id}' -> Agent Callback.")

    async def publish(self, message: Message) -> None:
        """
        Push a native structured Message out for dispatch.
        """
        await self._queue.put(message)
        logger.debug(f"Bus: Published Message {message.id} -> '{message.target_id}'")

    async def start(self) -> None:
        """
        Consume the asyncio.Queue indefinitely, using Try/Except to guarantee 
        agent callback errors never crash the master process.
        """
        logger.info("Bus: Started core dispatch loop.")
        while True:
            # 1. Dequeue Async natively
            message = await self._queue.get()
            
            # 2. Safety Try/Except wrapper
            try:
                # 3. Registry topic lookup
                callback = self._registry.get(message.target_id)
                
                # 4. Wildcard fallback
                if not callback:
                    for prefix, func in self._wildcards.items():
                        if message.target_id.startswith(prefix):
                            callback = func
                            break

                if not callback:
                    logger.warning(f"Bus: Dropped message. No subscriber matches topic '{message.target_id}'")
                    continue
                
                # 5. Asynchronous Callback execution
                await callback(message)
                
            except Exception as e:
                logger.error(f"Bus: Subsystem Callback Failed for topic '{message.target_id}'. Reason: {e}")
            finally:
                self._queue.task_done()

