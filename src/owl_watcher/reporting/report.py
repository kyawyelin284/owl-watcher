from __future__ import annotations

from pathlib import Path
from typing import Optional

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import requests

from owl_watcher.config import get_settings


def generate_activity_plots(data: pd.DataFrame, output_dir: Optional[str] = None) -> Path:
    settings = get_settings()
    out_dir = Path(output_dir or settings.reports_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if data.empty:
        report_path = out_dir / "empty_report.txt"
        report_path.write_text("No data available for plotting.")
        return report_path

    sns.set_theme(style="darkgrid")

    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    sns.histplot(data["size"], ax=axes[0], bins=30)
    axes[0].set_title("Packet size distribution")

    top_protocols = data["protocol"].value_counts().head(5)
    sns.barplot(x=top_protocols.index, y=top_protocols.values, ax=axes[1])
    axes[1].set_title("Top protocols")

    report_path = out_dir / "activity_report.png"
    fig.tight_layout()
    fig.savefig(report_path)
    plt.close(fig)
    return report_path


def generate_timeseries_plot(data: pd.DataFrame, output_dir: Optional[str] = None) -> Path:
    settings = get_settings()
    out_dir = Path(output_dir or settings.reports_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if data.empty or "timestamp" not in data:
        report_path = out_dir / "timeseries_report.txt"
        report_path.write_text("No data available for timeseries plotting.")
        return report_path

    df = data.copy()
    df["minute"] = pd.to_datetime(df["timestamp"]).dt.floor("min")
    rate = df.groupby("minute")["size"].count().reset_index(name="packet_count")

    sns.set_theme(style="darkgrid")
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.lineplot(x="minute", y="packet_count", data=rate, ax=ax)
    ax.set_title("Packet rate over time")
    ax.set_xlabel("Time")
    ax.set_ylabel("Packets per minute")

    report_path = out_dir / "timeseries_report.png"
    fig.tight_layout()
    fig.savefig(report_path)
    plt.close(fig)
    return report_path


def generate_summary_report(data: pd.DataFrame, output_dir: Optional[str] = None) -> Path:
    settings = get_settings()
    out_dir = Path(output_dir or settings.reports_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    if data.empty:
        report_path = out_dir / "summary.txt"
        report_path.write_text("No data captured.")
        return report_path

    summary = {
        "total_packets": int(data.shape[0]),
        "unique_sources": int(data["src_ip"].nunique()),
        "unique_destinations": int(data["dst_ip"].nunique()),
        "top_protocol": data["protocol"].value_counts().idxmax(),
        "avg_packet_size": float(data["size"].mean()),
    }

    report_path = out_dir / "summary.txt"
    report_path.write_text("\n".join(f"{k}: {v}" for k, v in summary.items()))
    return report_path


def upload_report(path: Path, upload_url: Optional[str] = None) -> bool:
    settings = get_settings()
    url = upload_url or settings.report_upload_url
    if not settings.report_upload_enabled or not url:
        return False
    with path.open("rb") as handle:
        files = {"file": (path.name, handle)}
        response = requests.post(url, files=files, timeout=20)
        return response.ok
