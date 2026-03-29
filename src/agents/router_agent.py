import logging
from src.agents.base_agent import Agent
from src.models.message import Message
from src.core.bus import MessageBus
from typing import Dict, Any

logger = logging.getLogger(__name__)

class RouterAgent(Agent):
    """
    Specialized Agent acting as a 'Receptionist'.
    Its sole purpose is to classify human intent and re-route messages to the 
    appropriate specialized Agent topic.
    """
    def __init__(self, name: str, role: str, department: str, bus: MessageBus, config: Dict[str, Any]):
        super().__init__(name=name, role=role, department=department, bus=bus, config=config)

    async def execute(self, message: Message) -> None:
        """
        Intersects messages, determines the target topic via LLM, and re-publishes.
        """
        logger.info(f"Router [{self.name}]: Intercepting message from '{message.sender_id}'...")
        
        # 1. Ask the LLM to classify the target topic
        # The system prompt in config/agents.yaml should define the possible topics.
        suggested_topic = await self.provider.generate(message.content)
        
        # Clean the output (strip and remove markdown formatting if any)
        target_topic = suggested_topic.strip().lower()
        if "```" in target_topic:
            # Simple extractor if LLM returns markdown block
            target_topic = target_topic.split("```")[1].strip()
            if target_topic.startswith("text"):
                target_topic = target_topic[4:].strip()

        logger.info(f"Router [{self.name}]: Intent classified as '{target_topic}'.")

        # 2. Check if the topic is valid (simple check or pass through)
        # We rely on the MessageBus to drop messages if the topic doesn't exist.
        
        # 3. Create the routed message
        routed_message = Message(
            sender_id=message.sender_id, # Keep original sender so the target agent replies to the human
            target_id=target_topic,
            content=message.content,
            metadata={
                **message.metadata,
                "routed_by": self.topic_id,
                "original_target": message.target_id
            }
        )
        
        # 4. Publish the re-routed message
        await self.bus.publish(routed_message)
        logger.info(f"Router [{self.name}]: Successfully re-routed message to '{target_topic}'")
