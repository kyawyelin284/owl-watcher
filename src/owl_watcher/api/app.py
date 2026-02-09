from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, JSONResponse

from owl_watcher.analytics.anomaly import AnomalyDetector
from owl_watcher.config import get_settings
from owl_watcher.storage.influx import InfluxWriter

app = FastAPI(title="owl-watcher")
settings = get_settings()


def require_api_key(
    api_key: Optional[str] = None,
    x_api_key: Optional[str] = Header(default=None, alias="X-API-Key"),
) -> None:
    if not settings.dashboard_api_key:
        return
    if api_key == settings.dashboard_api_key or x_api_key == settings.dashboard_api_key:
        return
    raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health():
    return {"status": "ok", "env": settings.env}


@app.get("/events/recent")
def events_recent(minutes: int = 5):
    writer = InfluxWriter()
    try:
        return {"events": writer.query_recent(minutes=minutes)}
    finally:
        writer.close()


@app.get("/anomalies/summary")
def anomalies_summary():
    detector = AnomalyDetector()
    return {
        "method": detector.method,
        "note": "Anomaly detection requires a processed feature batch.",
    }


@app.get("/models/status")
def models_status():
    return {
        "anomaly_model": "untrained",
        "threat_model": "untrained",
        "model_dir": settings.model_dir,
    }


@app.get("/reports/summary", dependencies=[Depends(require_api_key)])
def report_summary():
    summary_path = Path(settings.reports_dir) / "summary.txt"
    if not summary_path.exists():
        return PlainTextResponse("No report generated yet.", status_code=404)
    return PlainTextResponse(summary_path.read_text())


@app.get("/reports/summary.json", dependencies=[Depends(require_api_key)])
def report_summary_json():
    summary_path = Path(settings.reports_dir) / "summary.txt"
    if not summary_path.exists():
        return JSONResponse({"error": "No report generated yet."}, status_code=404)
    content = summary_path.read_text().splitlines()
    data = {}
    for line in content:
        if ":" in line:
            key, value = line.split(":", 1)
            data[key.strip()] = value.strip()
    return JSONResponse(data)


@app.get("/reports/activity.png", dependencies=[Depends(require_api_key)])
def report_activity():
    plot_path = Path(settings.reports_dir) / "activity_report.png"
    if not plot_path.exists():
        return PlainTextResponse("No report generated yet.", status_code=404)
    return FileResponse(plot_path)


@app.get("/reports/timeseries.png", dependencies=[Depends(require_api_key)])
def report_timeseries():
    plot_path = Path(settings.reports_dir) / "timeseries_report.png"
    if not plot_path.exists():
        return PlainTextResponse("No report generated yet.", status_code=404)
    return FileResponse(plot_path)


@app.get("/dashboard", dependencies=[Depends(require_api_key)])
def dashboard():
    api_key_query = f"?api_key={settings.dashboard_api_key}" if settings.dashboard_api_key else ""
    html = """
    <html>
      <head>
        <title>owl-watcher dashboard</title>
      </head>
      <body>
        <h1>owl-watcher dashboard</h1>
        <h2>Summary</h2>
        <pre id="summary">Loading...</pre>
        <h2>Activity</h2>
        <img src="/reports/activity.png{api_key_query}" alt="activity report" />
        <h2>Packet rate</h2>
        <img src="/reports/timeseries.png{api_key_query}" alt="timeseries report" />
        <script>
          fetch('/reports/summary{api_key_query}').then(r => r.text()).then(t => {
            document.getElementById('summary').textContent = t;
          });
        </script>
      </body>
    </html>
    """
    return HTMLResponse(html.format(api_key_query=api_key_query))
