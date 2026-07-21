from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class AuthenticatedUser:
    
    uid: str
    email: Optional[str] = None
    display_name: Optional[str] = None
    email_verified: bool = False

    @classmethod
    def from_decoded_token(cls, decoded_token: Dict[str, Any]) -> "AuthenticatedUser":
        
        return cls(
            uid=decoded_token["uid"],
            email=decoded_token.get("email"),
            display_name=decoded_token.get("name"),
            email_verified=bool(decoded_token.get("email_verified", False)),
        )