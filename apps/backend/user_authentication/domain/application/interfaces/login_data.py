from dataclasses import dataclass
from typing import Optional

@dataclass
class LoginDataInterface:
    access: Optional[str] = None
    refresh: Optional[str] = None
    expires_in: Optional[int] = None
    user_id: Optional[int] = None
    name: Optional[str] = None
    role: Optional[str] = None
    is_superuser: Optional[bool] = None