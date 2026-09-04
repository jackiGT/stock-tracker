// Fetch stock identity from api using input
export async function fetchStock(input, type){
    const url = `http://localhost:8000/api/${type}/${input}`;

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