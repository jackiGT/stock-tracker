function goNewPage(stock){
    window.location.href = `stock.html?symbol=${stock}`;

}

searchForm.addEventListener('submit', (e) => {
    e.preventDefault()
    
    const stock = inputBox.value
    console.log(stock)

    goNewPage(stock)
})
