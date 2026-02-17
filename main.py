import argparse
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from rich.text import Text

from db.models import init_db
from db.queries import get_all_scans, get_recent_changes
from scanner.scan import run_scan
from scanner.diff import compare_scans

console = Console()

CHANGE_STYLES = {
    "new_host":    ("green",  "✚"),
    "host_down":   ("red",    "✖"),
    "port_opened": ("yellow", "▲"),
    "port_closed": ("dim",    "▼"),
}


def cmd_scan(args):
    init_db()
    with console.status(f"[bold cyan]Scanning {args.target}...[/]", spinner="dots"):
        scan_id = run_scan(args.target, ports=args.ports, args=args.nmap_args)

    scans = get_all_scans()
    if len(scans) >= 2:
        prev_id = scans[1].id
        changes = compare_scans(prev_id, scan_id, target=args.target)
        if changes:
            console.print(Panel(
                f"[bold yellow]{len(changes)} change(s) detected since last scan[/]",
                style="yellow"
            ))
            t = Table(box=box.SIMPLE_HEAVY, show_header=True, header_style="bold")
            t.add_column("IP", style="cyan")
            t.add_column("Type")
            t.add_column("Detail", style="dim")
            for c in changes:
                style, icon = CHANGE_STYLES.get(c["type"], ("white", "?"))
                t.add_row(
                    c["ip"],
                    Text(f"{icon} {c['type']}", style=style),
                    c["detail"] or "—",
                )
            console.print(t)
        else:
            console.print(Panel("[green]No changes detected since last scan.[/]", style="green"))
    else:
        console.print(f"[green]First scan complete (ID: {scan_id})[/]")


def cmd_history(args):
    scans = get_all_scans()
    if not scans:
        console.print("[dim]No scans recorded yet.[/]")
        return

    t = Table(title="Scan History", box=box.ROUNDED, header_style="bold magenta")
    t.add_column("ID",       style="cyan",  justify="right")
    t.add_column("Target",   style="white")
    t.add_column("Args",     style="dim")
    t.add_column("Started",  style="green")
    t.add_column("Finished", style="green")

    for s in scans:
        t.add_row(
            str(s.id),
            s.target,
            s.scan_args or "—",
            str(s.started_at),
            str(s.finished_at) if s.finished_at else "[dim]running…[/]",
        )
    console.print(t)


def cmd_changes(args):
    rows = get_recent_changes(args.limit)
    if not rows:
        console.print("[dim]No changes recorded yet.[/]")
        return

    t = Table(title="Recent Changes", box=box.ROUNDED, header_style="bold magenta")
    t.add_column("Scan",    style="cyan", justify="right")
    t.add_column("IP",      style="cyan")
    t.add_column("Type")
    t.add_column("Detail",  style="dim")
    t.add_column("Detected", style="green")

    for r in rows:
        style, icon = CHANGE_STYLES.get(r.change_type, ("white", "?"))
        t.add_row(
            str(r.scan_id),
            r.ip,
            Text(f"{icon} {r.change_type}", style=style),
            r.detail or "—",
            str(r.detected_at),
        )
    console.print(t)


def main():
    parser = argparse.ArgumentParser(
        description="NetHound — network scanner & vulnerability tracker"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Run a new scan")
    p_scan.add_argument("target", help="Target IP, range, or CIDR (e.g. 192.168.1.0/24)")
    p_scan.add_argument("-p", "--ports", default="1-1024")
    p_scan.add_argument("-a", "--nmap-args", default="-sV")
    p_scan.set_defaults(func=cmd_scan)

    p_hist = sub.add_parser("history", help="List past scans")
    p_hist.set_defaults(func=cmd_history)

    p_chg = sub.add_parser("changes", help="Show detected changes")
    p_chg.add_argument("-n", "--limit", type=int, default=50)
    p_chg.set_defaults(func=cmd_changes)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()