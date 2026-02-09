from __future__ import annotations

import time
from typing import Callable, Dict, Optional

from scapy.all import IP, TCP, UDP, ICMP, sniff  # type: ignore

from owl_watcher.config import get_settings

PacketEvent = Dict[str, object]


def parse_packet(packet) -> Optional[PacketEvent]:
    if not packet.haslayer(IP):
        return None

    ip_layer = packet[IP]
    protocol = ip_layer.proto

    src_port = None
    dst_port = None
    flags = None

    if packet.haslayer(TCP):
        tcp_layer = packet[TCP]
        src_port = int(tcp_layer.sport)
        dst_port = int(tcp_layer.dport)
        flags = str(tcp_layer.flags)
        proto_name = "tcp"
    elif packet.haslayer(UDP):
        udp_layer = packet[UDP]
        src_port = int(udp_layer.sport)
        dst_port = int(udp_layer.dport)
        proto_name = "udp"
    elif packet.haslayer(ICMP):
        proto_name = "icmp"
    else:
        proto_name = str(protocol)

    return {
        "timestamp": time.time(),
        "src_ip": ip_layer.src,
        "dst_ip": ip_layer.dst,
        "src_port": src_port,
        "dst_port": dst_port,
        "protocol": proto_name,
        "size": len(packet),
        "ttl": int(ip_layer.ttl),
        "flags": flags,
    }


def capture_packets(
    on_event: Callable[[PacketEvent], None],
    *,
    interface: Optional[str] = None,
    bpf_filter: Optional[str] = None,
    count: int = 0,
) -> None:
    settings = get_settings()
    iface = interface or settings.capture_interface
    bpf = bpf_filter if bpf_filter is not None else settings.capture_bpf_filter

    def _handle(packet):
        event = parse_packet(packet)
        if event:
            on_event(event)

    sniff(iface=iface, filter=bpf or None, prn=_handle, store=False, count=count)
