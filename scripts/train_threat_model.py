import json
from pathlib import Path

import pandas as pd

from owl_watcher.analytics.threat import ThreatPredictor
from owl_watcher.config import get_settings


def main() -> None:
    settings = get_settings()
    dataset_path = Path(settings.dataset_path)
    data = pd.read_csv(dataset_path)
    predictor = ThreatPredictor()
    result = predictor.train(data)
    model_path = Path(settings.model_dir) / "threat_model.joblib"
    model_path.parent.mkdir(parents=True, exist_ok=True)
    predictor.save(str(model_path))
    report_path = model_path.with_suffix(".metrics.json")
    report_path.write_text(json.dumps(result.report, indent=2))


if __name__ == "__main__":
    main()
