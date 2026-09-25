import { symbol, stockPrice } from "./stock-detail.js";

// Opens websocket connection between browser & backend server
const ws = new WebSocket(`ws://localhost:8000/ws/trades/${symbol}`);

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
