import { fetchStock } from "./functions.js";

// Extract query params
const urlParams = new URLSearchParams(window.location.search);

const stockName = urlParams.get('name');
export const symbol = urlParams.get('symbol');

// Set page title to stock name
document.title = stockName;

const nameHeader = document.querySelector('.stock-name');
const symbolSubheader = document.querySelector('.stock-symbol');
export const stockPrice = document.querySelector('.stock-price');
const stockCap = document.querySelector('.stock-cap');
const stockEV = document.querySelector('.stock-EV');
const stockEPS = document.querySelector('.stock-EPS');
const stockPE = document.querySelector('.stock-PE');
const stockROE = document.querySelector('.stock-ROE');


// Set header to stock name with symbol subheader
nameHeader.textContent = stockName;
symbolSubheader.textContent = symbol;

async function loadQuote(){
    const quoteData = await fetchStock(symbol, "quote");
    const priceData = quoteData.price;
    stockPrice.textContent = priceData;
    
}

async function loadFinancial(){
    const quoteData = await fetchStock(symbol, "all");

    const capData = quoteData.metric.marketCapitalization;
    const evData = quoteData.metric.enterpriseValue;
    const epsData = quoteData.metric.epsTTM;
    const peData = quoteData.metric.peTTM;
    const roeData = quoteData.metric.roeTTM;

    stockCap.textContent = "$" + capData.toFixed(2);
    stockEV.textContent = "$" + evData.toFixed(2);
    stockEPS.textContent = "$" + epsData.toFixed(2);
    stockPE.textContent = peData.toFixed(2);
    stockROE.textContent = roeData.toFixed(2) + "%";
    
}

loadQuote();
loadFinancial();