"""Streaming pcap -> canonical features parser

Provides:
- parse_pcap(pcap_path) -> List[dict]
- parse_job(job_id) -> List[dict] (reads pcap via storage.pcap_store)
- save_features(job_id, features) -> Path (writes JSON to parsers/output)

This module imports scapy at runtime inside functions so importing this module doesn't fail when scapy is absent. Tests should use pytest.importorskip('scapy') before importing parse_pcap.
"""
from pathlib import Path
import json
from typing import List, Dict, Optional


def parse_pcap(pcap_path: str, max_packets: Optional[int] = None) -> List[Dict]:
    """Parse a pcap file and return a list of flow feature dicts.

    Uses scapy.utils.PcapReader for streaming parsing.
    """
    HAS_SCAPY = True
    try:
        from scapy.utils import PcapReader
        from scapy.layers.inet import IP, TCP, UDP
        from scapy.all import Ether
    except Exception:
        HAS_SCAPY = False

    pcap_path = Path(pcap_path)
    if not pcap_path.exists():
        raise FileNotFoundError(str(pcap_path))

    # If scapy isn't available, return a lightweight fallback feature set
    if not HAS_SCAPY:
        data = pcap_path.read_bytes()
        return [{
            "flow_id": f"fallback:{pcap_path.name}",
            "start_ts": None,
            "end_ts": None,
            "src_ip": "0.0.0.0",
            "src_port": 0,
            "dst_ip": "0.0.0.0",
            "dst_port": 0,
            "protocol": "UNKNOWN",
            "bytes": len(data),
            "packets": 1,
            "metadata": {"note": "fallback parser (scapy missing)"},
        }]

    flows = {}
    with PcapReader(str(pcap_path)) as reader:
        for i, pkt in enumerate(reader):
            if max_packets and i >= max_packets:
                break
            ts = getattr(pkt, "time", None)
            # Normalize timestamp to float if possible
            if ts is not None:
                try:
                    ts = float(ts)
                except Exception:
                    try:
                        ts = float(str(ts))
                    except Exception:
                        ts = None

            # Some readers may yield raw bytes; ensure we have a Packet
            if not hasattr(pkt, "haslayer"):
                try:
                    pkt = Ether(pkt)
                except Exception:
                    continue

            if not pkt.haslayer(IP):
                continue

            ip = pkt[IP]
            src = ip.src
            dst = ip.dst
            sport = None
            dport = None
            protocol = None

            if pkt.haslayer(TCP):
                sport = pkt[TCP].sport
                dport = pkt[TCP].dport
                protocol = "TCP"
            elif pkt.haslayer(UDP):
                sport = pkt[UDP].sport
                dport = pkt[UDP].dport
                protocol = "UDP"
            else:
                protocol = str(ip.proto)

            flow_id = f"{src}:{sport or 0}->{dst}:{dport or 0}/{protocol}"
            if flow_id not in flows:
                flows[flow_id] = {
                    "flow_id": flow_id,
                    "start_ts": ts,
                    "end_ts": ts,
                    "src_ip": src,
                    "src_port": sport or 0,
                    "dst_ip": dst,
                    "dst_port": dport or 0,
                    "protocol": protocol,
                    "bytes": 0,
                    "packets": 0,
                    "metadata": {},
                }

            try:
                pkt_bytes = bytes(pkt)
            except Exception:
                pkt_bytes = b""

            flows[flow_id]["packets"] += 1
            flows[flow_id]["bytes"] += len(pkt_bytes)

            if ts is not None:
                if flows[flow_id]["start_ts"] is None or ts < flows[flow_id]["start_ts"]:
                    flows[flow_id]["start_ts"] = ts
                if flows[flow_id]["end_ts"] is None or ts > flows[flow_id]["end_ts"]:
                    flows[flow_id]["end_ts"] = ts

    return list(flows.values())


def save_features(job_id: str, features: List[Dict]) -> Path:
    out_dir = Path(__file__).parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{job_id}.json"
    out_path.write_text(json.dumps(features, indent=2))
    return out_path


def parse_job(job_id: str, max_packets: Optional[int] = None) -> List[Dict]:
    """Parse the pcap associated with a stored job id and persist features to parsers/output."""
    try:
        from storage.pcap_store import get_pcap_path
    except Exception as e:
        raise RuntimeError("storage.pcap_store is required to map job_id to a pcap path: {}".format(e))

    pcap_path = get_pcap_path(job_id)
    if not pcap_path:
        raise FileNotFoundError(f"No pcap found for job {job_id}")

    features = parse_pcap(str(pcap_path), max_packets=max_packets)
    save_features(job_id, features)
    return features


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Parse pcap to canonical features')
    parser.add_argument('pcap', help='Path to pcap file')
    parser.add_argument('--max', type=int, default=None)
    args = parser.parse_args()
    feats = parse_pcap(args.pcap, max_packets=args.max)
    print(json.dumps(feats, indent=2))
