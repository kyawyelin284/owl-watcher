# owl-watcher

Network monitoring pipeline for capturing packets, storing them in InfluxDB,
detecting anomalies, and exposing results via API and reports.

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:
   - `pip install -e .`
3. Copy `.env.example` to `.env` and update values.
4. Start InfluxDB:
   - `docker compose -f docker/docker-compose.yml up -d`
5. Run the API:
   - `python -m owl_watcher.api.main`
6. Run the capture pipeline:
   - `python -m owl_watcher.run`

## Installer script

- `bash scripts/install.sh`

## Remote installer (curl)

- `curl -fsSL https://YOUR_HOST/scripts/remote_install.sh | bash -s -- --source https://YOUR_GIT_REPO.git`

## Self-contained installer (no git)

- `curl -fsSL https://YOUR_HOST/scripts/self_install.sh | bash -s -- --archive https://YOUR_HOST/owl-watcher.tar.gz`

## Runner options

- `--interface eth0`
- `--bpf "tcp port 443"`
- `--batch-size 200`
- `--batch-interval 10`
- `--anomaly-threshold 0.8`
- `--report-interval 300`
- `--report-enabled` or `--report-disabled`
- `--report-max-events 5000`

## Report uploads

- Set `REPORT_UPLOAD_ENABLED=true` and `REPORT_UPLOAD_URL` to a webhook that
  accepts multipart file uploads.

## Dashboard access

- Set `DASHBOARD_API_KEY` to require an API key.
- Use `X-API-Key` header or `?api_key=...` in the URL.

## Notes

- Packet capture requires elevated permissions. Use `sudo` or add Linux
  capabilities for `scapy` usage.
- The project includes stub SIEM integration; configure endpoints in `.env`.

## SIEM integration

- Splunk HEC: set `SIEM_ENDPOINT` to your HEC URL and `SIEM_AUTH_HEADER` to
  `Splunk <token>`.
- Elastic: point `SIEM_ENDPOINT` to your ingest endpoint and provide any
  required auth header.
# owl-watcher
