import { fetchStock, createOdometer } from "./api-functions.js";

// Extract query params
const urlParams = new URLSearchParams(window.location.search);

const stockName = urlParams.get('name');
export const symbol = urlParams.get('symbol');

// Set page title to stock name
document.title = stockName;

const nameHeader = document.querySelector('.stock-name')
const symbolSubheader = document.querySelector('.stock-symbol')
export const stockPrice = document.querySelector('.stock-price')

// Set header to stock name with symbol subheader
nameHeader.textContent = stockName;
symbolSubheader.textContent = symbol;

async function loadQuote(){
    const quoteData = await fetchStock(symbol, "quote");
    const priceData = quoteData.price;
    stockPrice.textContent = priceData;
    
}

loadQuote();
