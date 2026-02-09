import pandas as pd

from owl_watcher.pipeline.preprocess import build_feature_batch


def test_build_feature_batch():
    events = [
        {
            "timestamp": 1700000000.0,
            "src_ip": "10.0.0.1",
            "dst_ip": "10.0.0.2",
            "src_port": 1234,
            "dst_port": 80,
            "protocol": "tcp",
            "size": 60,
            "ttl": 64,
            "flags": "S",
        },
        {
            "timestamp": 1700000001.0,
            "src_ip": "10.0.0.1",
            "dst_ip": "10.0.0.2",
            "src_port": 1234,
            "dst_port": 443,
            "protocol": "tcp",
            "size": 70,
            "ttl": 64,
            "flags": "A",
        },
    ]
    batch = build_feature_batch(events)
    assert isinstance(batch.features, pd.DataFrame)
    assert batch.features.shape[0] == 2
    assert "packet_rate" in batch.features.columns
