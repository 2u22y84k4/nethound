from datetime import datetime, UTC
from typing import Optional
from sqlalchemy import create_engine, ForeignKey, String, Text
from sqlalchemy.orm import (
    DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker
)
from config import DB_URL


class Base(DeclarativeBase):
    pass


class Scan(Base):
    __tablename__ = "scans"

    id          : Mapped[int]               = mapped_column(primary_key=True)
    target      : Mapped[str]               = mapped_column(String)
    scan_args   : Mapped[Optional[str]]     = mapped_column(String,   nullable=True)
    started_at  : Mapped[datetime]          = mapped_column(default=lambda: datetime.now(UTC))
    finished_at : Mapped[Optional[datetime]]= mapped_column(nullable=True)

    hosts   : Mapped[list["Host"]]   = relationship(back_populates="scan", cascade="all, delete-orphan")
    changes : Mapped[list["Change"]] = relationship(back_populates="scan", cascade="all, delete-orphan")


class Host(Base):
    __tablename__ = "hosts"

    id       : Mapped[int]           = mapped_column(primary_key=True)
    scan_id  : Mapped[int]           = mapped_column(ForeignKey("scans.id"))
    ip       : Mapped[str]           = mapped_column(String)
    hostname : Mapped[Optional[str]] = mapped_column(String,  nullable=True)
    status   : Mapped[str]           = mapped_column(String)

    scan  : Mapped["Scan"]        = relationship(back_populates="hosts")
    ports : Mapped[list["Port"]]  = relationship(back_populates="host", cascade="all, delete-orphan")


class Port(Base):
    __tablename__ = "ports"

    id       : Mapped[int]           = mapped_column(primary_key=True)
    host_id  : Mapped[int]           = mapped_column(ForeignKey("hosts.id"))
    port     : Mapped[int]           = mapped_column()
    protocol : Mapped[str]           = mapped_column(String)
    state    : Mapped[str]           = mapped_column(String)
    service  : Mapped[Optional[str]] = mapped_column(String, nullable=True)
    version  : Mapped[Optional[str]] = mapped_column(String, nullable=True)

    host : Mapped["Host"] = relationship(back_populates="ports")


class Change(Base):
    __tablename__ = "changes"

    id          : Mapped[int]           = mapped_column(primary_key=True)
    scan_id     : Mapped[int]           = mapped_column(ForeignKey("scans.id"))
    ip          : Mapped[str]           = mapped_column(String)
    change_type : Mapped[str]           = mapped_column(String)
    detail      : Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    detected_at : Mapped[datetime]      = mapped_column(default=lambda: datetime.now(UTC))

    scan : Mapped["Scan"] = relationship(back_populates="changes")


engine = create_engine(DB_URL, echo=False)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)


def init_db():
    Base.metadata.create_all(engine)