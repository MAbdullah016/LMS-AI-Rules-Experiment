from dataclasses import dataclass
from typing import Optional

@dataclass
class UserRoleDataInterface:
    id: Optional[int] = None
    code: Optional[str] = None
    label: Optional[str] = None