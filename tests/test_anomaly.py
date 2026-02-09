import pandas as pd

from owl_watcher.analytics.anomaly import AnomalyDetector


def test_isolation_forest_detector():
    data = pd.DataFrame(
        {
            "size": [50, 60, 55, 1000],
            "ttl": [64, 64, 64, 1],
            "src_port": [1234, 1234, 1234, 22],
            "dst_port": [80, 80, 80, 2222],
            "packet_rate": [10, 12, 11, 1],
            "bytes_per_flow": [200, 200, 200, 1000],
            "port_entropy": [0.1, 0.1, 0.1, 0.5],
            "protocol_ratio": [0.9, 0.9, 0.9, 0.1],
        }
    )
    detector = AnomalyDetector()
    detector.fit(data)
    result = detector.predict(data)
    assert len(result.labels) == data.shape[0]
