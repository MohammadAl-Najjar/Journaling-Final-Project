function quote(){
    fetch('https://api.quotable.io/random')
    .then(response => response.json())
    .then(quote => {
        console.log(quote);

        let quote_field = document.getElementById("quote");
        let author_field = document.getElementById("author");

        quote_field.innerHTML = '"' + quote["content"] + '"';
        author_field.innerHTML = quote["author"];
    })
    .catch(error => console.log(error))
}

quote();