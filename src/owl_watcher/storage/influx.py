from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Dict, Iterable, List, Optional

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

from owl_watcher.config import get_settings

PacketEvent = Dict[str, object]


def build_point(event: PacketEvent, measurement: str) -> Point:
    point = (
        Point(measurement)
        .tag("src_ip", str(event.get("src_ip", "")))
        .tag("dst_ip", str(event.get("dst_ip", "")))
        .tag("protocol", str(event.get("protocol", "")))
    )

    for field in ("src_port", "dst_port", "size", "ttl"):
        value = event.get(field)
        if value is not None:
            point.field(field, value)

    flags = event.get("flags")
    if flags is not None:
        point.field("flags", str(flags))

    ts = event.get("timestamp")
    if ts is not None:
        point.time(datetime.fromtimestamp(float(ts), tz=timezone.utc))

    return point


class InfluxWriter:
    def __init__(
        self,
        url: Optional[str] = None,
        token: Optional[str] = None,
        org: Optional[str] = None,
        bucket: Optional[str] = None,
        measurement: Optional[str] = None,
    ) -> None:
        settings = get_settings()
        self.url = url or settings.influx_url
        self.token = token or settings.influx_token
        self.org = org or settings.influx_org
        self.bucket = bucket or settings.influx_bucket
        self.measurement = measurement or settings.influx_measurement
        self.client = InfluxDBClient(url=self.url, token=self.token, org=self.org)
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)
        self.query_api = self.client.query_api()

    def write_event(self, event: PacketEvent) -> None:
        point = build_point(event, self.measurement)
        self.write_api.write(bucket=self.bucket, org=self.org, record=point)

    def write_events(self, events: Iterable[PacketEvent]) -> None:
        points = [build_point(event, self.measurement) for event in events]
        if points:
            self.write_api.write(bucket=self.bucket, org=self.org, record=points)

    def query_recent(self, minutes: int = 5) -> List[Dict[str, object]]:
        start = f"-{minutes}m"
        query = (
            f'from(bucket: "{self.bucket}") '
            f'|> range(start: {start}) '
            f'|> filter(fn: (r) => r._measurement == "{self.measurement}")'
        )
        tables = self.query_api.query(query, org=self.org)
        rows: List[Dict[str, object]] = []
        for table in tables:
            for record in table.records:
                rows.append(
                    {
                        "time": record.get_time(),
                        "field": record.get_field(),
                        "value": record.get_value(),
                        "tags": record.values,
                    }
                )
        return rows

    def close(self) -> None:
        self.client.close()
