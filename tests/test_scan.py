import pytest
from unittest.mock import MagicMock, patch
from scanner.scan import run_scan
from db import queries


def _make_nmap_mock(hosts: dict) -> MagicMock:
    """
    Build a minimal python-nmap PortScanner mock.
    hosts = { "10.0.0.1": { "tcp": { 22: {...}, 80: {...} } } }
    """
    nm = MagicMock()
    nm.all_hosts.return_value = list(hosts.keys())

    def host_getitem(ip):
        mock_host = MagicMock()
        mock_host.hostname.return_value = f"host-{ip}"
        mock_host.state.return_value = "up"
        proto_data = hosts[ip]
        mock_host.all_protocols.return_value = list(proto_data.keys())
        mock_host.__getitem__ = lambda self, proto: proto_data[proto]
        return mock_host

    nm.__getitem__ = lambda self, ip: host_getitem(ip)
    return nm


@patch("scanner.scan.nmap.PortScanner")
def test_run_scan_persists_hosts(mock_scanner_cls):
    mock_scanner_cls.return_value = _make_nmap_mock({
        "10.0.0.1": {
            "tcp": {
                22: {"state": "open", "name": "ssh", "version": "OpenSSH 9.0"},
            }
        }
    })

    sid = run_scan("10.0.0.1")

    hosts = queries.get_hosts_for_scan(sid)
    assert len(hosts) == 1
    assert hosts[0].ip == "10.0.0.1"


@patch("scanner.scan.nmap.PortScanner")
def test_run_scan_persists_ports(mock_scanner_cls):
    mock_scanner_cls.return_value = _make_nmap_mock({
        "10.0.0.1": {
            "tcp": {
                22:  {"state": "open", "name": "ssh",  "version": ""},
                443: {"state": "open", "name": "https", "version": ""},
            }
        }
    })

    sid = run_scan("10.0.0.1")
    hosts = queries.get_hosts_for_scan(sid)
    ports = queries.get_ports_for_host(hosts[0].id)

    assert len(ports) == 2
    assert {p.port for p in ports} == {22, 443}


@patch("scanner.scan.nmap.PortScanner")
def test_run_scan_multiple_hosts(mock_scanner_cls):
    mock_scanner_cls.return_value = _make_nmap_mock({
        "10.0.0.1": {"tcp": {80: {"state": "open", "name": "http", "version": ""}}},
        "10.0.0.2": {"tcp": {22: {"state": "open", "name": "ssh",  "version": ""}}},
    })

    sid = run_scan("10.0.0.0/24")
    hosts = queries.get_hosts_for_scan(sid)
    assert len(hosts) == 2


@patch("scanner.scan.nmap.PortScanner")
def test_run_scan_empty_result(mock_scanner_cls):
    nm = MagicMock()
    nm.all_hosts.return_value = []
    mock_scanner_cls.return_value = nm

    sid = run_scan("10.0.0.1")
    assert queries.get_hosts_for_scan(sid) == []
    scan = queries.get_scan(sid)
    assert scan.finished_at is not None