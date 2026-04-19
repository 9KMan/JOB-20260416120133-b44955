document.addEventListener('DOMContentLoaded', async function() {
    await loadProductsSelect();
    await loadWarehousesSelect();
    await loadProductionOrdersSelect();
    loadPackagingOrders();
});

async function loadProductsSelect() {
    try {
        const data = await api('/production/products');
        const select = document.getElementById('pkgProduct');
        if (select) select.innerHTML = data.products.map(p => `<option value="${p.id}">${p.code} - ${p.name}</option>`).join('');
    } catch (e) {}
}

async function loadWarehousesSelect() {
    try {
        const data = await api('/goods-receiving/warehouses');
        const select = document.getElementById('pkgWarehouse');
        if (select) select.innerHTML = data.warehouses.map(w => `<option value="${w.id}">${w.code} - ${w.name}</option>`).join('');
    } catch (e) {}
}

async function loadProductionOrdersSelect() {
    try {
        const data = await api('/production/production-orders?status=completed');
        const select = document.getElementById('pkgProdOrder');
        if (select) select.innerHTML = '<option value="">-- Select --</option>' +
            data.production_orders.map(o => `<option value="${o.id}">${o.production_order_number}</option>`).join('');
    } catch (e) {}
}

async function loadPackagingOrders() {
    try {
        const data = await api('/packaging/packaging-orders');
        renderPackagingOrders(data.packaging_orders);
    } catch (e) {
        console.error('Failed to load packaging orders:', e);
    }
}

function renderPackagingOrders(orders) {
    const list = document.getElementById('pkgList');
    if (!list) return;
    if (orders.length === 0) {
        list.innerHTML = '<div class="data-item">No packaging orders found</div>';
        return;
    }
    list.innerHTML = orders.map(o => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${o.packaging_order_number}</div>
                <div class="data-item-subtitle">
                    ${o.product?.name || 'N/A'} | Qty: ${o.quantity} | 
                    <span class="${getStatusClass(o.status)}">${o.status}</span>
                </div>
            </div>
        </div>
    `).join('');
}

document.getElementById('pkgForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        production_order_id: document.getElementById('pkgProdOrder').value || null,
        product_id: document.getElementById('pkgProduct').value,
        warehouse_id: document.getElementById('pkgWarehouse').value,
        quantity: parseFloat(document.getElementById('pkgQuantity').value) || 0
    };
    try {
        await api('/packaging/packaging-orders', { method: 'POST', body: data });
        hideModal('pkgModal');
        loadPackagingOrders();
    } catch (error) {
        alert(error.message);
    }
});
