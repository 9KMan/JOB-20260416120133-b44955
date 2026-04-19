document.addEventListener('DOMContentLoaded', async function() {
    await loadWarehousesSelect();
    await loadMaterialsSelect();
    loadStock();
});

async function loadWarehousesSelect() {
    try {
        const data = await api('/goods-receiving/warehouses');
        const select = document.getElementById('stockWarehouse');
        const filter = document.getElementById('warehouseFilter');
        const options = data.warehouses.map(w => `<option value="${w.id}">${w.code} - ${w.name}</option>`).join('');
        if (select) select.innerHTML = options;
        if (filter) filter.innerHTML = '<option value="">All Warehouses</option>' + options;
    } catch (e) {
        console.error('Failed to load warehouses:', e);
    }
}

async function loadMaterialsSelect() {
    try {
        const data = await api('/procurement/materials');
        const select = document.getElementById('stockMaterial');
        if (select) select.innerHTML = '<option value="">-- Select Material --</option>' +
            data.materials.map(m => `<option value="${m.id}">${m.code} - ${m.name}</option>`).join('');
    } catch (e) {
        console.error('Failed to load materials:', e);
    }
}

async function loadStock() {
    try {
        const warehouseId = document.getElementById('warehouseFilter')?.value || '';
        const endpoint = warehouseId ? `/goods-receiving/stock?warehouse_id=${warehouseId}` : '/goods-receiving/stock';
        const data = await api(endpoint);
        renderStock(data.stocks);
    } catch (e) {
        console.error('Failed to load stock:', e);
    }
}

function renderStock(stocks) {
    const list = document.getElementById('stockList');
    if (!list) return;
    if (stocks.length === 0) {
        list.innerHTML = '<div class="data-item">No stock found</div>';
        return;
    }
    list.innerHTML = stocks.map(s => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">Material ID: ${s.material_id || s.product_id}</div>
                <div class="data-item-subtitle">Quantity: ${s.quantity} | Unit Cost: ${formatCurrency(s.unit_cost)}</div>
            </div>
        </div>
    `).join('');
}

document.getElementById('stockForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        material_id: document.getElementById('stockMaterial').value || null,
        warehouse_id: document.getElementById('stockWarehouse').value,
        quantity: parseFloat(document.getElementById('stockQuantity').value) || 0,
        unit_cost: parseFloat(document.getElementById('stockUnitCost').value) || 0
    };
    try {
        await api('/goods-receiving/stock/adjust', { method: 'POST', body: data });
        hideModal('stockModal');
        loadStock();
    } catch (error) {
        alert(error.message);
    }
});
