import yaml
import logging
from typing import List, Dict, Any, Type
from src.core.bus import MessageBus
from src.agents.base_agent import Agent
from src.agents import AGENT_REGISTRY

logger = logging.getLogger(__name__)

class AgentLoader:
    """
    Service responsible for parsing declarative YAML manifests and instantiating 
    active Agent subscribers onto the HandsClaw MessageBus.
    """
    def __init__(self, bus: MessageBus, config_path: str):
        self.bus = bus
        self.config_path = config_path

    def load_agents(self) -> List[Agent]:
        """
        Reads the YAML config and instantiates all defined agents using Reflection.
        """
        agents = []
        try:
            with open(self.config_path, "r") as f:
                config = yaml.safe_load(f)
            
            departments = config.get("departments", [])
            for dept in departments:
                dept_name = dept.get("name", "Unknown")
                for agent_data in dept.get("agents", []):
                    agent_instance = self._instantiate_agent(dept_name, agent_data)
                    if agent_instance:
                        agents.append(agent_instance)
                        
            logger.info(f"Loader: Successfully instantiated {len(agents)} agents from {self.config_path}.")
            
        except Exception as e:
            logger.error(f"Loader: Failed to parse configuration at {self.config_path}. Reason: {e}")
            
        return agents

    def _instantiate_agent(self, department_name: str, agent_data: Dict[str, Any]) -> Agent:
        """
        Maps YAML data to Agent constructor kwargs and executes Reflection instantiation.
        """
        try:
            name = agent_data.get("name")
            role = agent_data.get("role")
            
            # 1. Determine the exact Agent Class from Registry (Reflection)
            # Default to base "Agent" if not specified
            agent_type = agent_data.get("agent_type", "default")
            agent_class: Type[Agent] = AGENT_REGISTRY.get(agent_type, Agent)
            
            # 2. Transform YAML schema to Agent's expected config format
            # Maps model_provider -> provider_type
            # Groups generation params into provider_config
            formatted_config = {
                "provider_type": agent_data.get("model_provider", "none"),
                "provider_config": {
                    "model_name": agent_data.get("model_name"),
                    "temperature": agent_data.get("temperature", 0.7),
                    "system_prompt": agent_data.get("system_prompt", "")
                }
            }
            
            # 3. Instantiate and register automatically (handled in Agent.__init__)
            agent = agent_class(
                name=name,
                role=role,
                department=department_name,
                bus=self.bus,
                config=formatted_config
            )
            
            return agent
            
        except Exception as e:
            logger.error(f"Loader: Failed to instantiate agent '{agent_data.get('name')}'. Reason: {e}")
            return None
