from db.queries import get_hosts_for_scan, get_ports_for_host, insert_change
import ipaddress

def _host_in_target(ip: str, target: str) -> bool:
    try:
        return ipaddress.ip_address(ip) in ipaddress.ip_network(target, strict=False)
    except ValueError:
        return ip == target


def compare_scans(prev_id: int, curr_id: int, target: str) -> list[dict]:
    """
    Compare two scans and persist detected changes.
    Returns a list of change dicts for immediate display.
    """
    changes = []

    # Fetch everything while sessions are still open
    prev_hosts = {h.ip: h for h in get_hosts_for_scan(prev_id)}
    curr_hosts = {h.ip: h for h in get_hosts_for_scan(curr_id)}

    if not curr_hosts:
        return changes

    prev_ports = {ip: _port_set(h.id) for ip, h in prev_hosts.items()}
    curr_ports = {ip: _port_set(h.id) for ip, h in curr_hosts.items()}

    # New hosts
    for ip in curr_hosts.keys() - prev_hosts.keys():
        if not _host_in_target(ip, target):
            continue 
        insert_change(curr_id, ip, "new_host")
        changes.append({"ip": ip, "type": "new_host", "detail": None})

    # Hosts that went down
    for ip in prev_hosts.keys() - curr_hosts.keys():
        insert_change(curr_id, ip, "host_down")
        changes.append({"ip": ip, "type": "host_down", "detail": None})

    # Port-level diff for hosts present in both scans
    for ip in prev_hosts.keys() & curr_hosts.keys():
        prev = prev_ports.get(ip, set())
        curr = curr_ports.get(ip, set())

        for port, proto in curr - prev:
            detail = f"port {port}/{proto} opened"
            insert_change(curr_id, ip, "port_opened", detail)
            changes.append({"ip": ip, "type": "port_opened", "detail": detail})

        for port, proto in prev - curr:
            detail = f"port {port}/{proto} closed"
            insert_change(curr_id, ip, "port_closed", detail)
            changes.append({"ip": ip, "type": "port_closed", "detail": detail})

    return changes


def _port_set(host_id: int) -> set[tuple]:
    """Return a set of (port, protocol) tuples for a host."""
    return {(p.port, p.protocol) for p in get_ports_for_host(host_id)}