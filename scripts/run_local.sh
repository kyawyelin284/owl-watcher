#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH="$(pwd)/src"
python -m owl_watcher.api.main
