import { symbol, stockPrice } from "./stock-detail.js";

const ws = new WebSocket("ws://localhost:8000/ws/trades");

const url = "http://localhost:8000/api/subscribe"

// Subscribe stock for websocket trades
async function subscribeStock(symbol){
    await fetch(url,
    {method: "POST",
     headers: {
        "Content-type": "application/json"
     },
     body: JSON.stringify({"type": "subscribe", "symbol": symbol})})
}

// test websocket
subscribeStock(symbol);

ws.addEventListener('open', () => {

    console.log("open connection")
    ws.addEventListener('message', (event) => {
        const tradeData = JSON.parse(event.data);
        if(tradeData.type === "trade" && tradeData.data[0]["s"] === symbol){
            console.log(tradeData);

            const rawPrice = tradeData.data[0]["p"];
            const formatPrice = new Intl.NumberFormat('en-US', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            }).format(rawPrice);

            console.log(formatPrice);

            stockPrice.textContent = formatPrice;
        }
        
    })
})
