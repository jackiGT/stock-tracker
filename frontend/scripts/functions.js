
//const DNS = "http://184.197.30.54";
const DNS = "http://127.0.0.1:8000";


// Fetch stock identity from api using input
export async function fetchStock(symbol, info){
    const url = `${DNS}/api/${symbol}/${info}`;

    const data = await fetch(url);
    const json = await data.json();

    return json;
}

// Odometer (Animation counter for stock price)
export const createOdometer = (el, value) => {
    const odometer = new Odometer({
        el: el,
        value: value,
    });

    odometer.update(value);
}