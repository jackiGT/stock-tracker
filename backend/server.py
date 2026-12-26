from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from websockets.asyncio.client import connect
from dotenv import load_dotenv
import httpx, asyncio
import os
import websockets
import json
import schemas
    
# Load environment variables
load_dotenv()
finnhub_key = os.getenv("FINNHUB_KEY")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup:
    task = asyncio.create_task(websocket_connect())
    yield

    # Shutdown:
    task.cancel()

app = FastAPI(lifespan=lifespan)

origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500",
    "http://localhost:5501",
    os.getenv("EC2_DNS")
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"Hello": "World"}


# Finnhub Endpoints
@app.get("/api/search/{stock}")
async def search_stock(stock: str):
    async with httpx.AsyncClient() as client:
        data = await client.get(f"https://finnhub.io/api/v1/search",
                                params={"q": stock, "exchange": "US", "token": finnhub_key})
        response = data.json()
        return response
    
async def fetch_quote(symbol: str) -> schemas.QuoteResponse:
    async with httpx.AsyncClient() as client:
        data = await client.get(
            "https://finnhub.io/api/v1/quote",
            params={"symbol": symbol, "token": finnhub_key})
        
        raw = data.json()

        return schemas.QuoteResponse(
            price=raw["c"],
            change=raw["d"],
            change_percent=raw["dp"],
            time=raw["t"]
        )

@app.get("/api/{stock_symbol}/quote")
async def quote_stock(stock_symbol: str):
    return await fetch_quote(stock_symbol)


@app.get("/api/stocks/{exchange}")
async def fetch_stock_list(exchange: str):
    async with httpx.AsyncClient() as client:
        data = await client.get(
            "https://finnhub.io/api/v1/stock/symbol",
            params={"exchange": exchange, "token": finnhub_key}
        )
        # https://finnhub.io/api/v1/stock/symbol?exchange=US&mic=XNYS&token={finnhub_key}
        response = data.json()
        return response

# Basic financial info
@app.get("/api/{stock_symbol}/{metric}")
async def stock_metric(stock_symbol: str, metric: str):
    async with httpx.AsyncClient() as client:
            data = await client.get(
                "https://finnhub.io/api/v1/stock/metric",
                params={"symbol": stock_symbol, "metric": metric, "token": finnhub_key})
            
            response = data.json()
            return response

async def subscribe_symbol(ws, symbol: str, action: str = "subscribe"):
    await ws.send(schemas.SubscribeMsg(type=action, symbol=symbol).model_dump_json())

# Websocket Connection (Finnhub Trades)

# List of browser to server active connections 
browser_connects: dict[WebSocket, str] = {}

symbol_connects: dict[str, set[WebSocket]] = {}

api_connection = None

# Server to Client (browser frontend)
@app.websocket("/ws/trades/{stock_symbol}")
async def websocket_trades(websocket: WebSocket, stock_symbol: str):
    # Server agrees to browser, handshake completes
    await websocket.accept()

    # Subscribes the current requested stock
    # msg = schemas.SubscribeMsg(symbol=stock_symbol)
    # await api_connection.send(msg.model_dump_json())

    browser_connects[websocket] = stock_symbol

    if stock_symbol not in symbol_connects:
        symbol_connects[stock_symbol] = set()
        if api_connection:
            await subscribe_symbol(api_connection, stock_symbol)

    symbol_connects[stock_symbol].add(websocket)

    try:
        while True:
            data = await websocket.receive_json()
            print(data)
            
    except WebSocketDisconnect:

        # Remove websocket from tracked connections
        browser_connects.pop(websocket)
        symbol_connects[stock_symbol].discard(websocket)

        # If no more connections for a specific stock, remove tracking for that stock
        if not symbol_connects[stock_symbol]:
            symbol_connects.pop(stock_symbol)

            if api_connection:
                await subscribe_symbol(api_connection, stock_symbol, "unsubscribe")

# Client to Server API (Finnhub)
async def finnhub_websocket():
    global api_connection

    # Connect with API websocket server
    async with connect(f"wss://ws.finnhub.io?token={finnhub_key}") as ws:

        # Websocket can be interacted by other functions/endpoints
        api_connection = ws

        for symbol in list(symbol_connects):
            await subscribe_symbol(ws, symbol, "subscribe")

        try:
            # Constant stream of raw data from server to client
            async for raw in ws:
                trades = json.loads(raw)
                
                # json data sent from api to each connection
                # for connection in active_connections:
                #     await connection.send_json(tradeRaw)
                if trades['type'] == 'trade':

                    for trade in trades['data']:
                        currentWebsockets = symbol_connects.get(trade['s'], set())

                        for websocket in list(currentWebsockets):
                            try:
                                await websocket.send_json(trade)
                            except Exception:
                                pass

        except websockets.exceptions.ConnectionClosed:
            print("Connection to API dropped")
        finally:
            api_connection = None


async def websocket_connect():
    while True:
        try:
            await finnhub_websocket()
        except Exception as e:
            print("Finnhub websocket error: ", e)

        await asyncio.sleep(5)
        print("Reconnecting websocket...")