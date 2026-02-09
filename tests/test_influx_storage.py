from owl_watcher.storage.influx import build_point


def test_build_point_line_protocol():
    event = {
        "timestamp": 1700000000.0,
        "src_ip": "10.0.0.1",
        "dst_ip": "10.0.0.2",
        "src_port": 1234,
        "dst_port": 80,
        "protocol": "tcp",
        "size": 64,
        "ttl": 64,
        "flags": "S",
    }
    point = build_point(event, "network_packets")
    line_protocol = point.to_line_protocol()
    assert "network_packets" in line_protocol
    assert "src_ip=10.0.0.1" in line_protocol
