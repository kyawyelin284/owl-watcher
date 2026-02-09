from __future__ import annotations

import smtplib
import time
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Optional

import requests

from owl_watcher.config import get_settings


@dataclass
class Alert:
    title: str
    message: str
    severity: str = "medium"


class AlertManager:
    def __init__(self, rate_limit_seconds: int = 60) -> None:
        settings = get_settings()
        self.rate_limit_seconds = rate_limit_seconds
        self.last_sent_at: Optional[float] = None
        self.email_enabled = settings.alert_email_enabled
        self.webhook_enabled = settings.alert_webhook_enabled
        self.settings = settings

    def _rate_limited(self) -> bool:
        if self.last_sent_at is None:
            return False
        return (time.time() - self.last_sent_at) < self.rate_limit_seconds

    def send(self, alert: Alert) -> None:
        if self._rate_limited():
            return
        if self.email_enabled:
            self._send_email(alert)
        if self.webhook_enabled:
            self._send_webhook(alert)
        self.last_sent_at = time.time()

    def _send_email(self, alert: Alert) -> None:
        msg = EmailMessage()
        msg["Subject"] = f"[owl-watcher] {alert.severity.upper()}: {alert.title}"
        msg["From"] = self.settings.alert_email_from
        msg["To"] = self.settings.alert_email_to
        msg.set_content(alert.message)

        with smtplib.SMTP(self.settings.alert_email_host, self.settings.alert_email_port) as server:
            server.starttls()
            if self.settings.alert_email_user:
                server.login(self.settings.alert_email_user, self.settings.alert_email_pass)
            server.send_message(msg)

    def _send_webhook(self, alert: Alert) -> None:
        payload = {
            "title": alert.title,
            "message": alert.message,
            "severity": alert.severity,
        }
        requests.post(self.settings.alert_webhook_url, json=payload, timeout=10)
