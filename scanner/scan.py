import nmap
from datetime import datetime
from rich.console import Console
from db import queries

console = Console()

def run_scan(target: str, ports: str = "1-1024", args: str = "-sV") -> int:
    """
    Scan target with nmap, save results, return scan_id
    """
    nm = nmap.PortScanner()
    print(f"scanning host {target}")
    scan_id = queries.create_scan(target, args)

    nm.scan(hosts=target, ports=ports, arguments=args)

    for ip in nm.all_hosts():
        host = nm[ip]
        host_id = queries.insert_host(
            scan_id=scan_id,
            ip=ip,
            hostname=host.hostname() or None,
            status = host.state()
        )
        for proto in host.all_protocols():
            for port, pdata in host[proto].items():
                queries.insert_port(
                    host_id=host_id,
                    port=port,
                    protocol=proto,
                    state=pdata["state"],
                    service=pdata.get("name"),
                    version=pdata.get("version")
                )
        console.print(f"  [cyan]{ip}[/] [dim]({host.hostname() or 'no hostname'})[/] — [green]{host.state()}[/]")    
    queries.finish_scan(scan_id)
    console.print(f"\n[bold green]Scan complete[/] [dim](ID: {scan_id})[/]")
    return scan_id