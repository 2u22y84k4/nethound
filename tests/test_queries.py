import pytest
from db import queries


def test_create_and_finish_scan():
    sid = queries.create_scan("192.168.1.0/24", "-sV")
    assert isinstance(sid, int)

    queries.finish_scan(sid)
    scan = queries.get_scan(sid)
    assert scan.finished_at is not None


def test_get_all_scans_ordered():
    id1 = queries.create_scan("10.0.0.1", "-sV")
    id2 = queries.create_scan("10.0.0.2", "-sV")
    scans = queries.get_all_scans()
    assert scans[0].id == id2
    assert scans[1].id == id1


def test_get_scan_not_found():
    assert queries.get_scan(999) is None


def test_insert_and_get_hosts():
    sid = queries.create_scan("10.0.0.0/24", "-sV")
    hid = queries.insert_host(sid, "10.0.0.1", "router.local", "up")
    assert isinstance(hid, int)

    hosts = queries.get_hosts_for_scan(sid)
    assert len(hosts) == 1
    assert hosts[0].ip == "10.0.0.1"
    assert hosts[0].hostname == "router.local"
    assert hosts[0].status == "up"


def test_get_hosts_empty_scan():
    sid = queries.create_scan("10.0.0.0/24", "-sV")
    assert queries.get_hosts_for_scan(sid) == []


def test_host_history_across_scans():
    sid1 = queries.create_scan("10.0.0.0/24", "-sV")
    sid2 = queries.create_scan("10.0.0.0/24", "-sV")
    queries.insert_host(sid1, "10.0.0.5", None, "up")
    queries.insert_host(sid2, "10.0.0.5", None, "up")

    history = queries.get_host_history("10.0.0.5")
    assert len(history) == 2


def test_insert_and_get_ports():
    sid = queries.create_scan("10.0.0.1", "-sV")
    hid = queries.insert_host(sid, "10.0.0.1", None, "up")
    queries.insert_port(hid, 22, "tcp", "open", "ssh", "OpenSSH 9.0")
    queries.insert_port(hid, 80, "tcp", "open", "http", "nginx")

    ports = queries.get_ports_for_host(hid)
    assert len(ports) == 2
    assert ports[0].port == 22
    assert ports[1].port == 80


def test_ports_ordered_by_number():
    sid = queries.create_scan("10.0.0.1", "-sV")
    hid = queries.insert_host(sid, "10.0.0.1", None, "up")
    for p in [443, 22, 8080, 80]:
        queries.insert_port(hid, p, "tcp", "open", None, None)

    ports = queries.get_ports_for_host(hid)
    nums = [p.port for p in ports]
    assert nums == sorted(nums)


def test_insert_and_get_changes():
    sid = queries.create_scan("10.0.0.0/24", "-sV")
    queries.insert_change(sid, "10.0.0.1", "new_host")
    queries.insert_change(sid, "10.0.0.2", "port_opened", "port 22/tcp opened")

    changes = queries.get_recent_changes()
    assert len(changes) == 2


def test_get_recent_changes_limit():
    sid = queries.create_scan("10.0.0.0/24", "-sV")
    for i in range(10):
        queries.insert_change(sid, f"10.0.0.{i}", "new_host")

    assert len(queries.get_recent_changes(limit=3)) == 3