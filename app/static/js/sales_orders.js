let soItemCount = 0;
window.productsCache = [];

document.addEventListener('DOMContentLoaded', async function() {
    await loadCustomersSelect();
    await loadWarehousesSelect();
    await loadProductsCache();
    loadSalesOrders();
});

async function loadCustomersSelect() {
    try {
        const data = await api('/sales/customers');
        const select = document.getElementById('soCustomer');
        if (select) select.innerHTML = data.customers.map(c => `<option value="${c.id}">${c.code} - ${c.name}</option>`).join('');
    } catch (e) {}
}

async function loadWarehousesSelect() {
    try {
        const data = await api('/goods-receiving/warehouses');
        const select = document.getElementById('soWarehouse');
        if (select) select.innerHTML = data.warehouses.map(w => `<option value="${w.id}">${w.code} - ${w.name}</option>`).join('');
    } catch (e) {}
}

async function loadProductsCache() {
    try {
        const data = await api('/production/products');
        window.productsCache = data.products;
    } catch (e) {}
}

async function loadSalesOrders() {
    try {
        const status = document.getElementById('statusFilter')?.value || '';
        const endpoint = status ? `/sales/sales-orders?status=${status}` : '/sales/sales-orders';
        const data = await api(endpoint);
        renderSalesOrders(data.sales_orders);
    } catch (e) {
        console.error('Failed to load sales orders:', e);
    }
}

function renderSalesOrders(orders) {
    const list = document.getElementById('soList');
    if (!list) return;
    if (orders.length === 0) {
        list.innerHTML = '<div class="data-item">No sales orders found</div>';
        return;
    }
    list.innerHTML = orders.map(o => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${o.order_number}</div>
                <div class="data-item-subtitle">
                    ${o.customer?.name || 'N/A'} | ${formatDate(o.order_date)} | 
                    <span class="${getStatusClass(o.status)}">${o.status}</span> | 
                    ${formatCurrency(o.total_amount)}
                </div>
            </div>
            <div class="data-item-actions">
                ${o.status === 'draft' ? '<button class="btn-secondary" onclick="confirmSO(' + o.id + ')">Confirm</button>' : ''}
                ${o.status === 'confirmed' ? '<button class="btn-secondary" onclick="shipSO(' + o.id + ')">Ship</button>' : ''}
            </div>
        </div>
    `).join('');
}

function addSOItem() {
    const body = document.getElementById('soItemsBody');
    if (!body) return;
    soItemCount++;
    const row = document.createElement('tr');
    row.innerHTML = `
        <td><select class="so-product" onchange="calculateSOTotals()">${getProductsOptions()}</select></td>
        <td><input type="number" class="so-qty" value="1" min="1" onchange="calculateSOTotals()"></td>
        <td><input type="number" class="so-price" value="0" step="0.01" onchange="calculateSOTotals()"></td>
        <td><span class="so-total">0.00</span></td>
        <td><button type="button" onclick="this.parentElement.parentElement.remove(); calculateSOTotals()">X</button></td>
    `;
    body.appendChild(row);
}

function getProductsOptions() {
    return window.productsCache.map(p => `<option value="${p.id}">${p.code} - ${p.name}</option>`).join('');
}

function calculateSOTotals() {
    let subtotal = 0;
    const rows = document.querySelectorAll('#soItemsBody tr');
    rows.forEach(row => {
        const qty = parseFloat(row.querySelector('.so-qty')?.value) || 0;
        const price = parseFloat(row.querySelector('.so-price')?.value) || 0;
        const total = qty * price;
        row.querySelector('.so-total').textContent = total.toFixed(2);
        subtotal += total;
    });
    const tax = subtotal * 0.10;
    const total = subtotal + tax;
    document.getElementById('soSubtotal').textContent = subtotal.toFixed(2);
    document.getElementById('soTax').textContent = tax.toFixed(2);
    document.getElementById('soTotal').textContent = total.toFixed(2);
}

document.getElementById('soForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#soItemsBody tr');
    const items = Array.from(rows).map(row => ({
        product_id: row.querySelector('.so-product')?.value,
        quantity: parseFloat(row.querySelector('.so-qty')?.value) || 0,
        unit_price: parseFloat(row.querySelector('.so-price')?.value) || 0
    })).filter(item => item.product_id && item.quantity > 0);
    
    const data = {
        customer_id: document.getElementById('soCustomer').value,
        warehouse_id: document.getElementById('soWarehouse').value,
        delivery_date: document.getElementById('soDeliveryDate').value,
        items: items
    };
    
    try {
        await api('/sales/sales-orders', { method: 'POST', body: data });
        hideModal('soModal');
        loadSalesOrders();
    } catch (error) {
        alert(error.message);
    }
});

async function confirmSO(id) {
    try {
        await api(`/sales/sales-orders/${id}/status`, { method: 'PUT', body: { status: 'confirmed' } });
        loadSalesOrders();
    } catch (e) {
        alert(e.message);
    }
}

async function shipSO(id) {
    try {
        await api(`/sales/sales-orders/${id}/ship`, { method: 'POST', body: {} });
        loadSalesOrders();
    } catch (e) {
        alert(e.message);
    }
}
