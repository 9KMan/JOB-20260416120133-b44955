let poItemCount = 0;

document.addEventListener('DOMContentLoaded', async function() {
    await loadSuppliersSelect();
    loadPurchaseOrders();
});

async function loadSuppliersSelect() {
    try {
        const data = await api('/procurement/suppliers');
        const select = document.getElementById('poSupplier');
        if (select) {
            select.innerHTML = data.suppliers.map(s => `<option value="${s.id}">${s.code} - ${s.name}</option>`).join('');
        }
    } catch (e) {
        console.error('Failed to load suppliers:', e);
    }
}

async function loadSupplierMaterials() {
    const supplierId = document.getElementById('poSupplier').value;
    if (!supplierId) return;
    
    try {
        const data = await api('/procurement/materials');
        renderPOItems(data.materials);
    } catch (e) {
        console.error('Failed to load materials:', e);
    }
}

function renderPOItems(materials) {
    const container = document.getElementById('poItems');
    if (!container) return;
    
    container.innerHTML = '<table class="data-table"><thead><tr><th>Material</th><th>Quantity</th><th>Unit Price</th><th>Total</th><th></th></tr></thead><tbody id="poItemsBody"></tbody></table>';
}

function addPOItem() {
    const body = document.getElementById('poItemsBody');
    if (!body) return;
    
    poItemCount++;
    const row = document.createElement('tr');
    row.innerHTML = `
        <td><select name="item_material_${poItemCount}" class="item-material" onchange="calculatePOTotals()">${getMaterialsOptions()}</select></td>
        <td><input type="number" name="item_qty_${poItemCount}" class="item-qty" value="1" min="0.001" step="0.001" onchange="calculatePOTotals()"></td>
        <td><input type="number" name="item_price_${poItemCount}" class="item-price" value="0" step="0.01" onchange="calculatePOTotals()"></td>
        <td><span class="item-total">0.00</span></td>
        <td><button type="button" onclick="this.parentElement.parentElement.remove(); calculatePOTotals()">X</button></td>
    `;
    body.appendChild(row);
}

function getMaterialsOptions() {
    return window.materialsCache?.map(m => `<option value="${m.id}">${m.code} - ${m.name}</option>`).join('') || '';
}

function calculatePOTotals() {
    let subtotal = 0;
    const rows = document.querySelectorAll('#poItemsBody tr');
    
    rows.forEach(row => {
        const qty = parseFloat(row.querySelector('.item-qty')?.value) || 0;
        const price = parseFloat(row.querySelector('.item-price')?.value) || 0;
        const total = qty * price;
        row.querySelector('.item-total').textContent = total.toFixed(2);
        subtotal += total;
    });
    
    const tax = subtotal * 0.10;
    const total = subtotal + tax;
    
    document.getElementById('poSubtotal').textContent = subtotal.toFixed(2);
    document.getElementById('poTax').textContent = tax.toFixed(2);
    document.getElementById('poTotal').textContent = total.toFixed(2);
}

async function loadPurchaseOrders() {
    try {
        const status = document.getElementById('statusFilter')?.value || '';
        const endpoint = status ? `/procurement/purchase-orders?status=${status}` : '/procurement/purchase-orders';
        const data = await api(endpoint);
        renderPurchaseOrders(data.purchase_orders);
    } catch (e) {
        console.error('Failed to load POs:', e);
    }
}

function renderPurchaseOrders(orders) {
    const list = document.getElementById('poList');
    if (!list) return;
    
    if (orders.length === 0) {
        list.innerHTML = '<div class="data-item">No purchase orders found</div>';
        return;
    }
    
    list.innerHTML = orders.map(po => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${po.po_number}</div>
                <div class="data-item-subtitle">
                    ${po.supplier?.name || 'N/A'} | ${formatDate(po.order_date)} | 
                    <span class="${getStatusClass(po.status)}">${po.status}</span> | 
                    ${formatCurrency(po.total_amount)}
                </div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="viewPO(${po.id})">View</button>
                ${po.status === 'draft' ? '<button class="btn-secondary" onclick="editPO(' + po.id + ')">Edit</button>' : ''}
                ${po.status !== 'received' ? '<button class="btn-secondary" onclick="updatePOStatus(' + po.id + ', \'submitted\')">Submit</button>' : ''}
            </div>
        </div>
    `).join('');
}

document.getElementById('poForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const rows = document.querySelectorAll('#poItemsBody tr');
    const items = Array.from(rows).map(row => ({
        material_id: row.querySelector('.item-material')?.value,
        quantity: parseFloat(row.querySelector('.item-qty')?.value) || 0,
        unit_price: parseFloat(row.querySelector('.item-price')?.value) || 0
    })).filter(item => item.material_id && item.quantity > 0);
    
    const data = {
        supplier_id: document.getElementById('poSupplier').value,
        order_date: document.getElementById('poOrderDate').value,
        delivery_date: document.getElementById('poDeliveryDate').value,
        notes: document.getElementById('poNotes').value,
        items: items
    };
    
    try {
        await api('/procurement/purchase-orders', { method: 'POST', body: data });
        hideModal('poModal');
        loadPurchaseOrders();
    } catch (error) {
        alert(error.message);
    }
});

async function editPO(id) {
    try {
        const data = await api(`/procurement/purchase-orders/${id}`);
        const po = data.purchase_order;
        
        document.getElementById('poSupplier').value = po.supplier_id;
        document.getElementById('poOrderDate').value = po.order_date || '';
        document.getElementById('poDeliveryDate').value = po.delivery_date || '';
        document.getElementById('poNotes').value = po.notes || '';
        
        // Load materials and populate items
        const matData = await api('/procurement/materials');
        window.materialsCache = matData.materials;
        
        const body = document.getElementById('poItemsBody');
        body.innerHTML = '';
        po.items?.forEach(item => {
            poItemCount++;
            const row = document.createElement('tr');
            row.innerHTML = `
                <td><select name="item_material_${poItemCount}" class="item-material" onchange="calculatePOTotals()">${getMaterialsOptions()}</select></td>
                <td><input type="number" name="item_qty_${poItemCount}" class="item-qty" value="${item.quantity}" min="0.001" step="0.001" onchange="calculatePOTotals()"></td>
                <td><input type="number" name="item_price_${poItemCount}" class="item-price" value="${item.unit_price}" step="0.01" onchange="calculatePOTotals()"></td>
                <td><span class="item-total">${item.line_total.toFixed(2)}</span></td>
                <td><button type="button" onclick="this.parentElement.parentElement.remove(); calculatePOTotals()">X</button></td>
            `;
            body.appendChild(row);
            row.querySelector('.item-material').value = item.material_id;
        });
        
        calculatePOTotals();
        showModal('poModal');
    } catch (e) {
        alert(e.message);
    }
}

async function updatePOStatus(id, status) {
    try {
        await api(`/procurement/purchase-orders/${id}/status`, { method: 'PUT', body: { status } });
        loadPurchaseOrders();
    } catch (e) {
        alert(e.message);
    }
}

function viewPO(id) {
    api(`/procurement/purchase-orders/${id}`).then(data => {
        const po = data.purchase_order;
        alert(`PO: ${po.po_number}\nSupplier: ${po.supplier?.name}\nStatus: ${po.status}\nTotal: ${formatCurrency(po.total_amount)}`);
    }).catch(e => alert(e.message));
}
