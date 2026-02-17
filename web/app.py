from flask import Flask, render_template, abort
from db.models import init_db
from db.queries import (
    get_all_scans, get_scan, get_hosts_for_scan,
    get_ports_for_host, get_host_history, get_recent_changes,
)

app = Flask(__name__)


@app.route("/")
def index():
    scans = get_all_scans()
    changes = get_recent_changes(10)
    return render_template("index.html", scans=scans, changes=changes)


@app.route("/scan/<int:scan_id>")
def scan_detail(scan_id):
    scan = get_scan(scan_id)
    if not scan:
        abort(404)
    hosts = get_hosts_for_scan(scan_id)
    hosts_with_ports = [
        {"host": h, "ports": get_ports_for_host(h.id)}
        for h in hosts
    ]
    return render_template("scan.html", scan=scan, hosts=hosts_with_ports)


@app.route("/host/<ip>")
def host_detail(ip):
    history = get_host_history(ip)
    if not history:
        abort(404)
    return render_template("host.html", ip=ip, history=history)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)