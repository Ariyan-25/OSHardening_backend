from pydantic import BaseModel
from typing import Dict

class RulebookUpdateSchema(BaseModel):
    section: str
    updates: Dict
