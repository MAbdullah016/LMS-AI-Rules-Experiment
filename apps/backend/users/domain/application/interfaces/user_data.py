"""UserDataInterface — application-boundary representation of a user."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class UserDataInterface:
    id: Optional[int] = None
    name: Optional[str] = None
    email: Optional[str] = None
    phone_number: Optional[str] = None
    role_id: Optional[int] = None
    is_active: Optional[bool] = None
    last_login: Optional[datetime] = None