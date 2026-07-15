document.addEventListener('DOMContentLoaded', function () {
    const searchInput = document.getElementById('searchInput');
    const suggestionsBox = document.getElementById('suggestions');

    if (!searchInput || !suggestionsBox) return;

    let timer;
    searchInput.addEventListener('input', function () {
        const query = this.value.trim();
        if (timer) clearTimeout(timer);
        if (!query) {
            suggestionsBox.innerHTML = '';
            suggestionsBox.style.display = 'none';
            return;
        }
        timer = setTimeout(() => {
            fetch(`/search_suggestions?q=${encodeURIComponent(query)}`)
                .then(response => response.json())
                .then(data => {
                    if (!data.length) {
                        suggestionsBox.innerHTML = '<div class="p-3 text-muted">No matching products</div>';
                        suggestionsBox.style.display = 'block';
                        return;
                    }
                    suggestionsBox.innerHTML = data.map(item => `
                        <a class="suggestion-item" href="/product/${item.product_id}">
                            <img src="/static/${item.image ? ('images/' + item.image) : 'images/placeholder.jpg'}" alt="${item.product_name}" style="width:44px;height:44px;object-fit:cover;border-radius:10px;">
                            <div>
                                <div class="fw-semibold">${item.product_name}</div>
                                <div class="small text-muted">${item.category || 'Luxury'}</div>
                            </div>
                        </a>
                    `).join('');
                    suggestionsBox.style.display = 'block';
                });
        }, 180);
    });

    document.addEventListener('click', function (event) {
        if (!suggestionsBox.contains(event.target) && event.target !== searchInput) {
            suggestionsBox.style.display = 'none';
        }
    });
});
