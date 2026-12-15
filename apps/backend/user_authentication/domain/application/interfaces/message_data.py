from dataclasses import dataclass
from typing import Optional

@dataclass
class MessageDataInterface:
    message: Optional[str] = None