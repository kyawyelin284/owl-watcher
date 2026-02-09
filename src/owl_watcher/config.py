import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    env: str = os.getenv("OWL_WATCHER_ENV", "development")

    capture_interface: str = os.getenv("CAPTURE_INTERFACE", "eth0")
    capture_bpf_filter: str = os.getenv("CAPTURE_BPF_FILTER", "")

    influx_url: str = os.getenv("INFLUXDB_URL", "http://localhost:8086")
    influx_token: str = os.getenv("INFLUXDB_TOKEN", "")
    influx_org: str = os.getenv("INFLUXDB_ORG", "owl-org")
    influx_bucket: str = os.getenv("INFLUXDB_BUCKET", "owl-watcher")
    influx_measurement: str = os.getenv("INFLUXDB_MEASUREMENT", "network_packets")

    alert_email_enabled: bool = os.getenv("ALERT_EMAIL_ENABLED", "false").lower() == "true"
    alert_email_from: str = os.getenv("ALERT_EMAIL_FROM", "")
    alert_email_to: str = os.getenv("ALERT_EMAIL_TO", "")
    alert_email_host: str = os.getenv("ALERT_EMAIL_HOST", "")
    alert_email_port: int = int(os.getenv("ALERT_EMAIL_PORT", "587"))
    alert_email_user: str = os.getenv("ALERT_EMAIL_USER", "")
    alert_email_pass: str = os.getenv("ALERT_EMAIL_PASS", "")

    alert_webhook_enabled: bool = os.getenv("ALERT_WEBHOOK_ENABLED", "false").lower() == "true"
    alert_webhook_url: str = os.getenv("ALERT_WEBHOOK_URL", "")

    siem_enabled: bool = os.getenv("SIEM_ENABLED", "false").lower() == "true"
    siem_endpoint: str = os.getenv("SIEM_ENDPOINT", "")
    siem_auth_header: str = os.getenv("SIEM_AUTH_HEADER", "")

    model_dir: str = os.getenv("MODEL_DIR", "models")
    reports_dir: str = os.getenv("REPORTS_DIR", "reports")
    dataset_path: str = os.getenv("DATASET_PATH", "data/labeled.csv")

    batch_size: int = int(os.getenv("BATCH_SIZE", "200"))
    batch_interval: int = int(os.getenv("BATCH_INTERVAL", "10"))
    anomaly_score_threshold: float = float(os.getenv("ANOMALY_SCORE_THRESHOLD", "0.8"))
    report_interval: int = int(os.getenv("REPORT_INTERVAL", "300"))
    report_enabled: bool = os.getenv("REPORT_ENABLED", "true").lower() == "true"
    report_max_events: int = int(os.getenv("REPORT_MAX_EVENTS", "5000"))
    report_upload_enabled: bool = os.getenv("REPORT_UPLOAD_ENABLED", "false").lower() == "true"
    report_upload_url: str = os.getenv("REPORT_UPLOAD_URL", "")
    dashboard_api_key: str = os.getenv("DASHBOARD_API_KEY", "")


def get_settings() -> Settings:
    return Settings()
