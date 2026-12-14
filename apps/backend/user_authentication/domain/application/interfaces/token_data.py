from dataclasses import dataclass
from typing import Optional


@dataclass
class TokenDataInterface:
    access: Optional[str] = None
    refresh: Optional[str] = None
    expires_in: Optional[int] = None