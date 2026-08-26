// Fetch stock identity from api using input
async function fetchStock(input){
    const url = `http://localhost:8000/api/search/${input}`;

    const data = await fetch(url);
    const json = await data.json();

    return json;
}

// Go to stock page from submitting search
searchForm.addEventListener('submit', async (e) => {
    e.preventDefault()
    
    // inputBox value from search-autocomplete
    const searchInput = inputBox.value;

    const searchData = await fetchStock(searchInput);

    if(searchData.count > 0){
        const stockInfo = searchData.result[0];

        const name = stockInfo.description;
        const symbol = stockInfo.symbol;

        // Go to new page with input
        window.location.href = `stock.html?input=${searchInput}?symbol=${symbol}?name=${name}`;
    } else {
        console.log("No Results.");
    }

})
