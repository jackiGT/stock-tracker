import { symbol, stockPrice } from "./stock-detail.js";

// .env DNS
//const WS_DNS = "ws://184.197.30.54";
const WS_DNS = "ws://127.0.0.1:8000";

// Opens websocket connection between browser & backend server
const ws = new WebSocket(`${WS_DNS}/ws/trades/${symbol}`);

ws.addEventListener('open', () => {

    console.log("open connection")
    ws.addEventListener('message', (event) => {
        const tradeData = JSON.parse(event.data);
        if(tradeData["s"] === symbol){
            
            // Check incoming trade data
            console.log(tradeData);

            // Stock price always in the hundredths decimal place
            const rawPrice = tradeData["p"];
            const formatPrice = new Intl.NumberFormat('en-US', {
                minimumFractionDigits: 2,
                maximumFractionDigits: 2
            }).format(rawPrice);

            stockPrice.textContent = formatPrice;
        }
        
    })
})
