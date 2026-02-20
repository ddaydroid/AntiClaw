"""get_current_time — Level 1 tool.

Returns the current local datetime as an ISO 8601 string.
No external calls, no sensitive data.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from anticlaw.tools.base import Tool


class GetCurrentTimeTool(Tool):
    name = "get_current_time"
    description = (
        "Returns the current local date and time as an ISO 8601 string. "
        "Use this when the user asks what time or date it is."
    )
    parameters: dict[str, Any] = {
        "type": "object",
        "properties": {},
        "required": [],
    }

    async def execute(self, **kwargs: Any) -> str:  # noqa: ARG002
        now = datetime.now(tz=timezone.utc).astimezone()
        return now.isoformat(timespec="seconds")
