from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import httpx, asyncio
import os
import websockets
import json
from websockets.asyncio.client import connect
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Pydantic Schema Models
class QuoteResponse(BaseModel):
    price: float
    change: float
    change_percent: float
    time: int

class Stock(BaseModel):
    description: str
    displaySymbol: str
    symbol: str
    type: str

class SearchResponse(BaseModel):
    count: int
    result: list[Stock]


class SubscribeMsg(BaseModel):
    type: str = "subscribe"
    symbol: str

class TradeInfo(BaseModel):
    price: float = Field(alias="p")
    symbol: str = Field(alias="s")
    time: int = Field(alias="t")
    volume: float = Field(alias="v")

class Trades(BaseModel):
    data: list[TradeInfo]
    type: str
    

# Load environment variables
load_dotenv()
api_key = os.getenv("API_KEY")

app = FastAPI()

origins = [
    "http://localhost:5500",
    "http://127.0.0.1:5500"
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
                                params={"q": stock, "exchange": "US", "token": api_key})
        response = data.json()
        return response
    
async def fetch_quote(symbol: str) -> QuoteResponse:
    async with httpx.AsyncClient() as client:
        data = await client.get(f"https://finnhub.io/api/v1/quote",
                                params={"symbol": symbol, "token": api_key})
        
        raw = data.json()

        return QuoteResponse(
            price=raw["c"],
            change=raw["d"],
            change_percent=raw["dp"],
            time=raw["t"]
        )

@app.get("/api/quote/{stock_symbol}")
async def quote_stock(stock_symbol: str):
    return await fetch_quote(stock_symbol)

@app.get("/api/stocks/{exchange}")
async def fetch_stock_list(exchange: str):
    async with httpx.AsyncClient() as client:
        data = await client.get(
            "https://finnhub.io/api/v1/stock/symbol",
            params={"exchange": exchange, "token": api_key}
        )
        # https://finnhub.io/api/v1/stock/symbol?exchange=US&mic=XNYS&token={api_key}
        response = data.json()
        return response

@app.post("/api/subscribe")
async def subscribe(msg: SubscribeMsg):

    if msg.symbol not in symbol_connects:

        await api_connection.send(msg.model_dump_json())
        symbol_connects[msg.symbol] = []

    return {"status": "subscribed", "symbol": msg.symbol}


# Websocket Connection (Finnhub Trades)

@app.on_event("startup")
async def startup():
    asyncio.create_task(websocket_connect())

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
    msg = SubscribeMsg(symbol=stock_symbol)

    
    await api_connection.send(msg.model_dump_json())

    browser_connects[websocket] = stock_symbol
    symbol_connects[stock_symbol] = {websocket}

    if stock_symbol in symbol_connects:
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

# Client to Server API (Finnhub)
async def finnhub_websocket():
    global api_connection
    # Connect with API websocket server
    async with connect(f"wss://ws.finnhub.io?token={api_key}") as ws:

        # Websocket can be interacted by other functions/endpoints
        api_connection = ws

        try:
            # Constant stream of raw data from server to client
            async for raw in ws:
                trades = json.loads(raw)
                
                # json data sent from api to each connection
                # for connection in active_connections:
                #     await connection.send_json(tradeRaw)
                if trades['type'] == 'trade':
                    for trade in trades['data']:
                        currentWebsockets = symbol_connects[trade['s']]

                        for websocket in currentWebsockets:
                            await websocket.send_json(trade)

        except websockets.exceptions.ConnectionClosed:
            print("Connection to API dropped")            

async def websocket_connect():
    while True:
        await finnhub_websocket()
        await asyncio.sleep(5)
        print("Reconnecting websocket...")