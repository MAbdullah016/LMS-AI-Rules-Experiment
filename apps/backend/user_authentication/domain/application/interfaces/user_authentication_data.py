from dataclasses import dataclass
from typing import Optional


@dataclass
class UserAuthenticationDataInterface:
    identifier: Optional[str] = None
    password: Optional[str] = None
    confirm_password: Optional[str] = None
    token: Optional[str] = None
    user_id: Optional[int] = None
    is_valid : Optional[bool] = None