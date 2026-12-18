from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ActivityDataInterface:
    action: str
    module: str
    message: str
    id: Optional[int] = None
    actor_id: Optional[int] = None
    actor_name: Optional[str] = None
    entity_id: Optional[int] = None
    changes: Optional[list] = None
    created_at: Optional[datetime] = None
