from datetime import datetime, timezone
from typing import Any, Optional

def current_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def firestore_timestamp_to_iso(value: Optional[Any]) -> Optional[str]:
    if value is None:
        return None
    return value.isoformat()