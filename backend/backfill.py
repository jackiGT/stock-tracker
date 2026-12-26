from alpaca.data.historical.stock import StockHistoricalDataClient
from alpaca.data.requests import StockBarsRequest, StockTradesRequest, StockQuotesRequest
import asyncio, json, os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import httpx
from dotenv import load_dotenv
import database

load_dotenv()
alpaca_key = os.getenv("ALPACA_KEY")
alpaca_secret_key = os.getenv("ALPACA_SECRET_KEY")



client = StockHistoricalDataClient(alpaca_key, alpaca_secret_key)

req = StockBarsRequest(
    symbol_or_symbols = [SYMBOL],
    # specify start datetime, default=the beginning of the current day.
    start = now - timedelta(days = 365),
    # specify end datetime, default=now
    # end=None,
    # specify limit
    limit = 2,                                                
)

async def backfill(timeframe, interval, days):
    pass