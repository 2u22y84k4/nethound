# NetHound

A network scanner and vulnerability tracker built with Python. NetHound scans your network using nmap, persists results in a local SQLite database, and detects changes between scans — new and/or downed hosts, opened and closed ports. Results are available both via a rich CLI and a web dashboard.

---

## Features

- **Automated scanning** via [python-nmap](https://pypi.org/project/python-nmap/)
- **Change detection** — compares every scan against the previous one and flags differences
- **Persistent history** — all scan results stored in SQLite via SQLAlchemy
- **Rich CLI** — color-coded tables and live scan output
- **Web dashboard** — Flask-based UI to browse scans, hosts, and changes

---

## Requirements

- Python 3.12+
- [uv](https://github.com/astral-sh/uv)
- [nmap](https://nmap.org/download.html) installed on your system

---

## Installation

```bash
git clone https://github.com/yourusername/nethound.git
cd nethound

uv sync
uv pip install -e .
```

---

## Usage

### Scan a target

```bash
# Single host
sudo uv run nethound scan 192.168.1.1

# Subnet
sudo uv run nethound scan 192.168.1.0/24

# Custom port range and nmap args
sudo uv run nethound scan 192.168.1.0/24 -p 1-65535 -a "-sV -O"
```

> **Linux/macOS:** nmap requires root privileges — prefix commands with `sudo`.
>
> **Windows:** install nmap from [nmap.org/download](https://nmap.org/download.html) and run your terminal (PowerShell or CMD) as Administrator. _Or_ just run under WSL2 :D

### View scan history

```bash
uv run nethound history
```

### View detected changes

```bash
uv run nethound changes
uv run nethound changes -n 20   # limit to last 20
```

### Start the web dashboard

```bash
uv run python web/app.py
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

---

## Project Structure

```
nethound/
├── scanner/
│   ├── scan.py         # nmap scanning logic
│   └── diff.py         # change detection between scans
├── db/
│   ├── models.py       # SQLAlchemy ORM models
│   └── queries.py      # database access layer
├── web/
│   ├── app.py          # Flask application
│   └── templates/      # Jinja2 HTML templates
├── tests/
│   ├── conftest.py     # in-memory DB fixture
│   ├── test_queries.py
│   ├── test_diff.py
│   └── test_scan.py
├── cli.py              # CLI entrypoint (argparse + rich)
├── config.py           # configuration (DB path)
└── pyproject.toml
```

---

## Running Tests

```bash
uv sync --dev
uv run pytest -v
```

nmap is never called during tests — the scanner is fully mocked.

---

## Configuration

By default the database is stored at `nethound.db` in the project root. Override it with an environment variable:

```bash
export NETHOUND_DB_URL="sqlite:////absolute/path/to/custom.db"
```

---

## Tech Stack

| Tool | Purpose |
|---|---|
| [python-nmap](https://pypi.org/project/python-nmap/) | nmap wrapper |
| [SQLAlchemy 2.0](https://docs.sqlalchemy.org/) | ORM & database layer |
| [Flask](https://flask.palletsprojects.com/) | Web dashboard |
| [Rich](https://github.com/Textualize/rich) | CLI output |
| [pytest](https://docs.pytest.org/) | Testing |
| [uv](https://github.com/astral-sh/uv) | Package management |