from __future__ import annotations

from typing import Dict, Optional

import requests

from owl_watcher.config import get_settings

EventPayload = Dict[str, object]


class SiemExporter:
    def __init__(self, endpoint: Optional[str] = None, auth_header: Optional[str] = None) -> None:
        settings = get_settings()
        self.enabled = settings.siem_enabled
        self.endpoint = endpoint or settings.siem_endpoint
        self.auth_header = auth_header or settings.siem_auth_header

    def send_event(self, payload: EventPayload) -> bool:
        if not self.enabled or not self.endpoint:
            return False
        headers = {}
        if self.auth_header:
            headers["Authorization"] = self.auth_header
        response = requests.post(self.endpoint, json=payload, headers=headers, timeout=10)
        return response.ok
