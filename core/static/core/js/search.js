const search = document.querySelector('[data-search]');
const input = search.querySelector('input');
const results = search.querySelector('.list-group');
let timer;
let request;

async function find() {
    const text = input.value.trim();
    if (text.length < 2) return;
    request = new AbortController();
    try {
        const query = new URLSearchParams({q: text});
        const response = await fetch(search.dataset.search + '?' + query, {signal: request.signal});
        if (!response.ok) throw new Error();
        const data = await response.json();
        results.replaceChildren();
        for (const item of data.results) {
            const link = document.createElement('a');
            link.className = 'list-group-item list-group-item-action text-break';
            link.href = item.url;
            link.textContent = item.title;
            results.append(link);
        }
        if (!data.results.length) showMessage('Ничего не найдено.');
        results.hidden = false;
    } catch (error) {
        if (error.name !== 'AbortError') showMessage('Поиск пока недоступен.');
    }
}

function showMessage(text) {
    const message = document.createElement('div');
    message.className = 'list-group-item';
    message.textContent = text;
    results.replaceChildren(message);
    results.hidden = false;
}

input.addEventListener('input', () => {
    clearTimeout(timer);
    request?.abort();
    results.hidden = true;
    timer = setTimeout(find, 350);
});
search.addEventListener('submit', event => {
    event.preventDefault();
    clearTimeout(timer);
    request?.abort();
    find();
});
search.addEventListener('keydown', event => {
    if (event.key === 'Escape') {
        clearTimeout(timer);
        request?.abort();
        results.hidden = true;
        input.focus();
    }
});
