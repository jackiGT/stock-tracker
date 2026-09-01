let exampleStocks = null;

async function getStockData(){
    let SP500Data = await fetch("data/sp500.json");
    const response = await SP500Data.json();

    exampleStocks = response;
}

getStockData();

// Data within the boxes
export const searchForm = document.getElementById('search-form');
const resultsBox = document.querySelector('.result-box');
export const inputBox = document.getElementById('input-box');

// When key entered, show autocomplete stock suggestions
inputBox.addEventListener('keyup', () => {
    let result = [];
    let input = inputBox.value;
    if(input.length > 0){
        // Compare user input to stock list symbol
        result = exampleStocks.filter((keyword) => {
            return (keyword.symbol).toLowerCase().includes(input.toLowerCase()) || 
                (keyword.name).toLowerCase().includes(input.toLowerCase());

        });
    }
    display(result);

    if(!result.length){
        resultsBox.firstChild.remove();
    }
});

// Rendering of the autocomplete
function display(result){
    const ul = document.createElement('ul');

    result.map((stock)=>{
        // Store current filtered stock symbol & name
        const symbol = stock.symbol;
        const name = stock.name;

        const li = document.createElement('li');

        const symbolP = document.createElement('p');
        const nameP = document.createElement('p');
        symbolP.classList.add('stock-symbol-p')

        li.addEventListener('click', () => {
            inputBox.value = symbol;
            ul.remove();
            searchForm.requestSubmit();

        });
        
        // Store stock symbol & name to a suggestion
        symbolP.textContent = symbol;
        nameP.textContent = name;

        li.appendChild(nameP);
        li.appendChild(symbolP);

        ul.appendChild(li);
        
    });

    resultsBox.appendChild(ul);


    if(resultsBox.children.length === 0){
        resultsBox.appendChild(ul);
    }else {
        resultsBox.firstChild.remove();
        resultsBox.appendChild(ul);
    }
}