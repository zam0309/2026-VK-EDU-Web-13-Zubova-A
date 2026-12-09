const answers = document.querySelector('#answers');
let update;

if (typeof Centrifuge !== 'undefined') {
    const client = new Centrifuge(answers.dataset.url, {token: answers.dataset.token});
    const sub = client.newSubscription(answers.dataset.channel);
    sub.on('publication', async ({data}) => {
        if (document.getElementById('answer-' + data.id)) return;
        if (answers.dataset.page !== '1') {
            alert('Появился новый ответ.');
            return;
        }
        update?.abort();
        update = new AbortController();
        try {
            const query = new URLSearchParams({answers: '1', new: data.id});
            const response = await fetch(location.pathname + '?' + query, {signal: update.signal});
            if (!response.ok) throw new Error();
            answers.innerHTML = await response.text();
            if (typeof bindVotes === 'function') bindVotes(answers);
        } catch (error) {
            if (error.name !== 'AbortError') alert('Появился новый ответ. Обновите страницу.');
        }
    });
    sub.subscribe();
    client.connect();
}
