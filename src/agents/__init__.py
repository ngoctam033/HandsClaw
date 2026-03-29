from src.agents.base_agent import Agent

# Registry mapping string identifiers in YAML to concrete Python classes.
# This facilitates Reflection-based instantiation during boot time.
AGENT_REGISTRY = {
    "default": Agent,
    "base": Agent
}
