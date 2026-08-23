let ExampleKeywords = [
    'AAPL',
    'NVDA',
    'INTC',
    'NOK',
    'RBLX',
    'RDDT',
    'AMZN',
    'MCD',
    'UBER',
    'PANW',
    'O',
    'NKE',
    'PEP',
    'NNE'
];

// Data within the boxes
const searchForm = document.getElementById('search-form');
const resultsBox = document.querySelector('.result-box');
const inputBox = document.getElementById('input-box');

// When key entered, show autocomplete stock suggestions
inputBox.addEventListener('keyup', () => {
    let result = [];
    let input = inputBox.value;
    if(input.length > 0){
        result = ExampleKeywords.filter((keyword) => {
            return keyword.toLowerCase().includes(input.toLowerCase());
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
        const li = document.createElement('li');

        li.addEventListener('click', (e) => {
            inputBox.value = stock;
            ul.remove();
            searchForm.requestSubmit();

        });
        li.textContent = stock;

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

