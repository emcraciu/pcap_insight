import pytest
scapy = pytest.importorskip("scapy")
from parsers.pcap_parser import parse_pcap
from scapy.all import Ether, IP, TCP, wrpcap


def test_parse_generated_pcap(tmp_path):
    # create two TCP packets forming a simple request/response flow
    p1 = Ether() / IP(src='10.0.0.1', dst='10.0.0.2') / TCP(sport=1234, dport=80) / b'GET /'
    p2 = Ether() / IP(src='10.0.0.2', dst='10.0.0.1') / TCP(sport=80, dport=1234) / b'HTTP/1.1'
    pcap_file = tmp_path / 'sample.pcap'
    wrpcap(str(pcap_file), [p1, p2])

    features = parse_pcap(str(pcap_file))
    assert isinstance(features, list)
    assert len(features) >= 1
    for f in features:
        assert 'flow_id' in f
        assert 'src_ip' in f
        assert 'dst_ip' in f
        assert 'packets' in f
        assert 'bytes' in f
