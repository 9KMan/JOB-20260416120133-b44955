document.addEventListener('DOMContentLoaded', async function() {
    await loadProductsSelect();
    await loadWarehousesSelect();
    loadProductionOrders();
});

async function loadProductsSelect() {
    try {
        const data = await api('/production/products');
        window.productsCache = data.products;
        const select = document.getElementById('prodProduct');
        if (select) select.innerHTML = data.products.map(p => `<option value="${p.id}">${p.code} - ${p.name}</option>`).join('');
    } catch (e) {
        console.error('Failed to load products:', e);
    }
}

async function loadWarehousesSelect() {
    try {
        const data = await api('/goods-receiving/warehouses');
        const select = document.getElementById('prodWarehouse');
        if (select) select.innerHTML = data.warehouses.map(w => `<option value="${w.id}">${w.code} - ${w.name}</option>`).join('');
    } catch (e) {
        console.error('Failed to load warehouses:', e);
    }
}

async function loadProductBOM() {
    const productId = document.getElementById('prodProduct').value;
    if (!productId) return;
    try {
        const data = await api(`/production/bom?product_id=${productId}`);
        if (data.bill_of_materials.length > 0) {
            await loadMaterialsForProd();
        }
    } catch (e) {
        console.error('Failed to load BOM:', e);
    }
}

async function loadMaterialsForProd() {
    try {
        const data = await api('/procurement/materials');
        window.prodMaterials = data.materials;
    } catch (e) {
        window.prodMaterials = [];
    }
}

async function loadProductionOrders() {
    try {
        const status = document.getElementById('statusFilter')?.value || '';
        const endpoint = status ? `/production/production-orders?status=${status}` : '/production/production-orders';
        const data = await api(endpoint);
        renderProductionOrders(data.production_orders);
    } catch (e) {
        console.error('Failed to load production orders:', e);
    }
}

function renderProductionOrders(orders) {
    const list = document.getElementById('prodList');
    if (!list) return;
    if (orders.length === 0) {
        list.innerHTML = '<div class="data-item">No production orders found</div>';
        return;
    }
    list.innerHTML = orders.map(o => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${o.production_order_number}</div>
                <div class="data-item-subtitle">
                    ${o.product?.name || 'N/A'} | Qty: ${o.quantity} | 
                    <span class="${getStatusClass(o.status)}">${o.status}</span>
                </div>
            </div>
            <div class="data-item-actions">
                ${o.status === 'planned' ? '<button class="btn-secondary" onclick="startProduction(' + o.id + ')">Start</button>' : ''}
                ${o.status === 'in_progress' ? '<button class="btn-secondary" onclick="completeProduction(' + o.id + ')">Complete</button>' : ''}
            </div>
        </div>
    `).join('');
}

document.getElementById('prodForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        product_id: document.getElementById('prodProduct').value,
        warehouse_id: document.getElementById('prodWarehouse').value,
        quantity: parseFloat(document.getElementById('prodQuantity').value) || 0,
        planned_start_date: document.getElementById('prodStartDate').value,
        planned_end_date: document.getElementById('prodEndDate').value,
        notes: document.getElementById('prodNotes').value
    };
    try {
        await api('/production/production-orders', { method: 'POST', body: data });
        hideModal('prodModal');
        loadProductionOrders();
    } catch (error) {
        alert(error.message);
    }
});

async function startProduction(id) {
    try {
        await api(`/production/production-orders/${id}/status`, { method: 'PUT', body: { status: 'in_progress' } });
        loadProductionOrders();
    } catch (e) {
        alert(e.message);
    }
}

async function completeProduction(id) {
    try {
        await api(`/production/production-orders/${id}/complete`, { method: 'POST', body: {} });
        loadProductionOrders();
    } catch (e) {
        alert(e.message);
    }
}
