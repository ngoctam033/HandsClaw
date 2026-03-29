import hashlib
import json
from typing import Any

class BaseEntity:
    """
    Base class for all entities in the HandsClaw system.
    Provides deterministic ID generation.
    """
    def __init__(self, name: str, **kwargs):
        self.name = name
        self.id = self.generate_id(name=name, **kwargs)
        for key, value in kwargs.items():
            setattr(self, key, value)

    @staticmethod
    def generate_id(**kwargs) -> str:
        """
        Generates a deterministic SHA-256 hash based on provided attributes.
        """
        # Sort keys to ensure deterministic hashing
        compact_data = json.dumps(kwargs, sort_keys=True)
        return hashlib.sha256(compact_data.encode()).hexdigest()
