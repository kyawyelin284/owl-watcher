from __future__ import annotations

import argparse
import threading
import time
from typing import List, Optional

from owl_watcher.alerting.notify import Alert, AlertManager
from owl_watcher.analytics.anomaly import AnomalyDetector
from owl_watcher.capture import PacketEvent, capture_packets
from owl_watcher.config import get_settings
from owl_watcher.integrations.siem import SiemExporter
from owl_watcher.pipeline.preprocess import build_feature_batch, to_dataframe
from owl_watcher.reporting.report import (
    generate_activity_plots,
    generate_summary_report,
    generate_timeseries_plot,
    upload_report,
)
from owl_watcher.storage.influx import InfluxWriter


def run_pipeline(
    *,
    interface: Optional[str] = None,
    bpf_filter: Optional[str] = None,
    batch_size: Optional[int] = None,
    batch_interval: Optional[int] = None,
    anomaly_threshold: Optional[float] = None,
    report_interval: Optional[int] = None,
    report_enabled: Optional[bool] = None,
    report_max_events: Optional[int] = None,
) -> None:
    settings = get_settings()
    writer = InfluxWriter()
    alert_manager = AlertManager()
    siem = SiemExporter()
    detector = AnomalyDetector()
    model_fitted = False

    buffer: List[PacketEvent] = []
    report_buffer: List[PacketEvent] = []
    lock = threading.Lock()
    stop_event = threading.Event()

    batch_size = batch_size or settings.batch_size
    batch_interval = batch_interval or settings.batch_interval
    anomaly_threshold = (
        anomaly_threshold
        if anomaly_threshold is not None
        else settings.anomaly_score_threshold
    )
    report_interval = report_interval or settings.report_interval
    report_enabled = report_enabled if report_enabled is not None else settings.report_enabled
    report_max_events = report_max_events or settings.report_max_events

    def flush_buffer() -> None:
        nonlocal model_fitted
        with lock:
            if not buffer:
                return
            events = list(buffer)
            buffer.clear()

        batch = build_feature_batch(events)
        if batch.features.empty:
            return

        if not model_fitted:
            detector.fit(batch.features)
            model_fitted = True
            return

        result = detector.predict(batch.features)
        if result.scores.size == 0:
            return

        anomaly_count = int((result.scores >= anomaly_threshold).sum())
        if anomaly_count > 0:
            alert = Alert(
                title="Anomaly batch detected",
                message=f"Detected {anomaly_count} anomalies in latest batch.",
                severity="high",
            )
            alert_manager.send(alert)
            siem.send_event(
                {
                    "event": "anomaly_detected",
                    "count": anomaly_count,
                    "threshold": anomaly_threshold,
                    "timestamp": time.time(),
                }
            )

    def periodic_flush() -> None:
        while not stop_event.wait(batch_interval):
            flush_buffer()

    def periodic_reports() -> None:
        if not report_enabled:
            return
        while not stop_event.wait(report_interval):
            with lock:
                snapshot = list(report_buffer)
            if not snapshot:
                continue
            df = to_dataframe(snapshot)
            activity_path = generate_activity_plots(df)
            timeseries_path = generate_timeseries_plot(df)
            summary_path = generate_summary_report(df)
            upload_report(activity_path)
            upload_report(timeseries_path)
            upload_report(summary_path)

    def on_event(event: PacketEvent) -> None:
        writer.write_event(event)
        with lock:
            buffer.append(event)
            report_buffer.append(event)
            if len(report_buffer) > report_max_events:
                report_buffer[:] = report_buffer[-report_max_events:]
        if len(buffer) >= batch_size:
            flush_buffer()

    thread = threading.Thread(target=periodic_flush, daemon=True)
    thread.start()
    report_thread = threading.Thread(target=periodic_reports, daemon=True)
    report_thread.start()

    try:
        capture_packets(
            on_event,
            interface=interface or settings.capture_interface,
            bpf_filter=bpf_filter,
        )
    except KeyboardInterrupt:
        pass
    finally:
        stop_event.set()
        thread.join(timeout=5)
        report_thread.join(timeout=5)
        flush_buffer()
        writer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="owl-watcher capture pipeline")
    parser.add_argument("--interface", help="Network interface to capture on.")
    parser.add_argument("--bpf", help="BPF filter string.", default=None)
    parser.add_argument("--batch-size", type=int, help="Packet batch size.")
    parser.add_argument("--batch-interval", type=int, help="Batch flush interval (sec).")
    parser.add_argument(
        "--anomaly-threshold",
        type=float,
        help="Anomaly score threshold for alerting.",
    )
    parser.add_argument("--report-interval", type=int, help="Report interval (sec).")
    parser.add_argument(
        "--report-enabled",
        action="store_true",
        help="Enable report generation.",
    )
    parser.add_argument(
        "--report-disabled",
        action="store_true",
        help="Disable report generation.",
    )
    parser.add_argument(
        "--report-max-events",
        type=int,
        help="Max events kept for reporting snapshot.",
    )
    args = parser.parse_args()

    report_enabled = None
    if args.report_enabled:
        report_enabled = True
    if args.report_disabled:
        report_enabled = False

    run_pipeline(
        interface=args.interface,
        bpf_filter=args.bpf,
        batch_size=args.batch_size,
        batch_interval=args.batch_interval,
        anomaly_threshold=args.anomaly_threshold,
        report_interval=args.report_interval,
        report_enabled=report_enabled,
        report_max_events=args.report_max_events,
    )
