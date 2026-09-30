from pydantic import BaseModel, Field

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