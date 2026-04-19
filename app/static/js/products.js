document.addEventListener('DOMContentLoaded', loadProducts);

async function loadProducts() {
    try {
        const data = await api('/production/products');
        renderProducts(data.products);
    } catch (e) {
        console.error('Failed to load products:', e);
    }
}

function renderProducts(products) {
    const list = document.getElementById('productList');
    if (!list) return;
    if (products.length === 0) {
        list.innerHTML = '<div class="data-item">No products found</div>';
        return;
    }
    list.innerHTML = products.map(p => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${p.code} - ${p.name}</div>
                <div class="data-item-subtitle">${p.unit} | ${formatCurrency(p.unit_price)}</div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="editProduct(${p.id})">Edit</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('productForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        code: document.getElementById('productCode').value,
        name: document.getElementById('productName').value,
        description: document.getElementById('productDescription').value,
        unit: document.getElementById('productUnit').value,
        unit_price: parseFloat(document.getElementById('productUnitPrice').value) || 0
    };
    try {
        await api('/production/products', { method: 'POST', body: data });
        hideModal('productModal');
        loadProducts();
    } catch (error) {
        alert(error.message);
    }
});

async function editProduct(id) {
    try {
        const data = await api(`/production/products/${id}`);
        const p = data.product;
        document.getElementById('productCode').value = p.code;
        document.getElementById('productName').value = p.name;
        document.getElementById('productDescription').value = p.description || '';
        document.getElementById('productUnit').value = p.unit;
        document.getElementById('productUnitPrice').value = p.unit_price;
        showModal('productModal');
    } catch (e) {
        alert(e.message);
    }
}
