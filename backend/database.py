from datetime import datetime
from sqlalchemy import create_engine, URL, ForeignKey, TIMESTAMP, UniqueConstraint, Numeric, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
from decimal import Decimal
from dotenv import load_dotenv
import os

load_dotenv()

# engine = create_engine('postgresql+psycopg://user:pass@host/name', echo=True)
url_object = URL.create(
    "postgresql+psycopg",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASS"),
    host=os.getenv("DB_HOST"),
    database=os.getenv("DB_NAME"),
)

engine = create_engine(url_object, echo=True)


class Base(DeclarativeBase):
    pass

class Stock(Base):
    __tablename__ = "stock"

    stock_id: Mapped[int] = mapped_column(primary_key=True)
    symbol: Mapped[str] = mapped_column(unique=True)

    name: Mapped[str]
    sector: Mapped[str | None]
    exchange: Mapped[str | None]

class Trade(Base):
    __tablename__ = "trade"

    trade_id: Mapped[int] = mapped_column(primary_key=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stock.stock_id"))

    volume: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    price: Mapped[Decimal] = mapped_column(Numeric(18, 6))

    timestamp: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True))


class Candle(Base):
    __tablename__ = "candle"
    __table_args__ = (UniqueConstraint("stock_id", "interval", "timestamp"),)

    candle_id: Mapped[int] = mapped_column(primary_key=True)
    stock_id: Mapped[int] = mapped_column(ForeignKey("stock.stock_id"))

    volume: Mapped[Decimal] = mapped_column(Numeric(20, 6))
    open: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    low: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    high: Mapped[Decimal] = mapped_column(Numeric(18, 6))
    close: Mapped[Decimal] = mapped_column(Numeric(18, 6))

    interval: Mapped[str]
    timestamp: Mapped[datetime] = mapped_column(TIMESTAMP(timezone=True))