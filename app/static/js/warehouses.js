document.addEventListener('DOMContentLoaded', function() {
    loadWarehouses();
});

async function loadWarehouses() {
    try {
        const data = await api('/goods-receiving/warehouses');
        renderWarehouses(data.warehouses);
    } catch (e) {
        console.error('Failed to load warehouses:', e);
    }
}

function renderWarehouses(warehouses) {
    const list = document.getElementById('warehouseList');
    if (!list) return;
    if (warehouses.length === 0) {
        list.innerHTML = '<div class="data-item">No warehouses found</div>';
        return;
    }
    list.innerHTML = warehouses.map(w => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${w.code} - ${w.name}</div>
                <div class="data-item-subtitle">${w.city || ''} | ${w.country || ''}</div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="editWarehouse(${w.id})">Edit</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('warehouseForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        code: document.getElementById('warehouseCode').value,
        name: document.getElementById('warehouseName').value,
        address: document.getElementById('warehouseAddress').value,
        city: document.getElementById('warehouseCity').value,
        country: document.getElementById('warehouseCountry').value
    };
    try {
        await api('/goods-receiving/warehouses', { method: 'POST', body: data });
        hideModal('warehouseModal');
        loadWarehouses();
    } catch (error) {
        alert(error.message);
    }
});

async function editWarehouse(id) {
    try {
        const data = await api(`/goods-receiving/warehouses/${id}`);
        const w = data.warehouse;
        document.getElementById('warehouseCode').value = w.code;
        document.getElementById('warehouseName').value = w.name;
        document.getElementById('warehouseAddress').value = w.address || '';
        document.getElementById('warehouseCity').value = w.city || '';
        document.getElementById('warehouseCountry').value = w.country || '';
        showModal('warehouseModal');
    } catch (e) {
        alert(e.message);
    }
}
