from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Tuple

import numpy as np
import pandas as pd

PacketEvent = Dict[str, object]


@dataclass
class FeatureBatch:
    features: pd.DataFrame
    raw: pd.DataFrame


def to_dataframe(events: Iterable[PacketEvent]) -> pd.DataFrame:
    df = pd.DataFrame(list(events))
    if df.empty:
        return df
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="s", errors="coerce")
    df["size"] = pd.to_numeric(df.get("size"), errors="coerce")
    df["ttl"] = pd.to_numeric(df.get("ttl"), errors="coerce")
    df["src_port"] = pd.to_numeric(df.get("src_port"), errors="coerce")
    df["dst_port"] = pd.to_numeric(df.get("dst_port"), errors="coerce")
    df["protocol"] = df.get("protocol").fillna("unknown")
    df["flags"] = df.get("flags").fillna("")
    return df


def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    df = df.copy()
    df = df.dropna(subset=["timestamp", "src_ip", "dst_ip"])
    df["size"] = df["size"].fillna(0).clip(lower=0)
    df["ttl"] = df["ttl"].fillna(0).clip(lower=0)
    df["src_port"] = df["src_port"].fillna(0).clip(lower=0)
    df["dst_port"] = df["dst_port"].fillna(0).clip(lower=0)
    return df


def extract_features(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return df
    features = pd.DataFrame(index=df.index)
    features["size"] = df["size"]
    features["ttl"] = df["ttl"]
    features["src_port"] = df["src_port"]
    features["dst_port"] = df["dst_port"]

    protocol_counts = df["protocol"].value_counts(normalize=True)
    features["protocol_ratio"] = df["protocol"].map(protocol_counts).fillna(0.0)

    df["minute"] = df["timestamp"].dt.floor("min")
    packet_rate = df.groupby("minute")["size"].transform("count")
    features["packet_rate"] = packet_rate

    df["flow_key"] = df["src_ip"].astype(str) + ":" + df["dst_ip"].astype(str)
    bytes_per_flow = df.groupby("flow_key")["size"].transform("sum")
    features["bytes_per_flow"] = bytes_per_flow

    port_entropy = df.groupby("flow_key")["dst_port"].transform(_entropy_series)
    features["port_entropy"] = port_entropy

    return features.fillna(0.0)


def _entropy_series(series: pd.Series) -> pd.Series:
    def _entropy(values: pd.Series) -> float:
        counts = values.value_counts()
        probs = counts / counts.sum()
        return float(-(probs * np.log2(probs + 1e-9)).sum())

    value = _entropy(series)
    return pd.Series(value, index=series.index)


def build_feature_batch(events: Iterable[PacketEvent]) -> FeatureBatch:
    raw = to_dataframe(events)
    clean = clean_dataframe(raw)
    features = extract_features(clean)
    return FeatureBatch(features=features, raw=clean)
