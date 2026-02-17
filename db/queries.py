from contextlib import contextmanager
from datetime import datetime, UTC
from db.models import SessionLocal, Scan, Host, Port, Change


@contextmanager
def get_session():
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()



def create_scan(target: str, args: str) -> int:
    with get_session() as s:
        scan = Scan(target=target, scan_args=args)
        s.add(scan)
        s.flush()
        return scan.id


def finish_scan(scan_id: int):
    with get_session() as s:
        s.query(Scan).filter_by(id=scan_id).update({"finished_at": datetime.now(UTC)})


def get_all_scans() -> list[Scan]:
    with get_session() as s:
        return s.query(Scan).order_by(Scan.started_at.desc()).all()


def get_scan(scan_id: int) -> Scan | None:
    with get_session() as s:
        return s.query(Scan).filter_by(id=scan_id).first()



def insert_host(scan_id, ip, hostname, status) -> int:
    with get_session() as s:
        host = Host(scan_id=scan_id, ip=ip, hostname=hostname, status=status)
        s.add(host)
        s.flush()
        return host.id


def get_hosts_for_scan(scan_id: int) -> list[Host]:
    with get_session() as s:
        return s.query(Host).filter_by(scan_id=scan_id).all()


def get_host_history(ip: str) -> list:
    with get_session() as s:
        return (
            s.query(Host, Scan.started_at)
            .join(Scan)
            .filter(Host.ip == ip)
            .order_by(Scan.started_at.desc())
            .all()
        )



def insert_port(host_id, port, protocol, state, service, version):
    with get_session() as s:
        s.add(Port(
            host_id=host_id, port=port, protocol=protocol,
            state=state, service=service, version=version,
        ))


def get_ports_for_host(host_id: int) -> list[Port]:
    with get_session() as s:
        return s.query(Port).filter_by(host_id=host_id).order_by(Port.port).all()



def insert_change(scan_id, ip, change_type, detail=None):
    with get_session() as s:
        s.add(Change(scan_id=scan_id, ip=ip, change_type=change_type, detail=detail))


def get_recent_changes(limit: int = 50) -> list[Change]:
    with get_session() as s:
        return s.query(Change).order_by(Change.detected_at.desc()).limit(limit).all()