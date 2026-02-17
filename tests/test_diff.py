import pytest
from db import queries
from scanner.diff import compare_scans


def _make_scan(target="10.0.0.0/24"):
    return queries.create_scan(target, "-sV")


def _add_host(sid, ip, ports: list[tuple] = None):
    hid = queries.insert_host(sid, ip, None, "up")
    for port, proto in (ports or []):
        queries.insert_port(hid, port, proto, "open", None, None)
    return hid


def test_new_host_detected():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(curr, "10.0.0.5")

    changes = compare_scans(prev, curr, "10.0.0.5")
    assert any(c["type"] == "new_host" and c["ip"] == "10.0.0.5" for c in changes)


def test_no_changes_same_hosts():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(prev, "10.0.0.1", [(22, "tcp"), (80, "tcp")])
    _add_host(curr, "10.0.0.1", [(22, "tcp"), (80, "tcp")])

    assert compare_scans(prev, curr, "10.0.0.1") == []


def test_port_opened_detected():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(prev, "10.0.0.1", [(22, "tcp")])
    _add_host(curr, "10.0.0.1", [(22, "tcp"), (443, "tcp")])

    changes = compare_scans(prev, curr, "10.0.0.1")
    assert any(c["type"] == "port_opened" and "443" in c["detail"] for c in changes)


def test_port_closed_detected():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(prev, "10.0.0.1", [(22, "tcp"), (8080, "tcp")])
    _add_host(curr, "10.0.0.1", [(22, "tcp")])

    changes = compare_scans(prev, curr, "10.0.0.1")
    assert any(c["type"] == "port_closed" and "8080" in c["detail"] for c in changes)


def test_multiple_changes_in_one_scan():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(prev, "10.0.0.1", [(22, "tcp")])  
    _add_host(curr, "10.0.0.1", [(80, "tcp")])   
    _add_host(curr, "10.0.0.99")                 

    changes = compare_scans(prev, curr, "10.0.0.99")
    types = [c["type"] for c in changes]
    assert "port_opened" in types
    assert "port_closed" in types
    assert "new_host" in types


def test_changes_persisted_to_db():
    prev = _make_scan()
    curr = _make_scan()
    _add_host(curr, "10.0.0.7")

    compare_scans(prev, curr, "10.0.0.7")

    saved = queries.get_recent_changes()
    assert any(c.ip == "10.0.0.7" and c.change_type == "new_host" for c in saved)