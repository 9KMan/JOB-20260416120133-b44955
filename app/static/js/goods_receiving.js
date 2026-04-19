document.addEventListener('DOMContentLoaded', loadGoodsReceipts);

async function loadGoodsReceipts() {
    try {
        const data = await api('/goods-receiving/goods-receipts');
        renderGR(data.goods_receipts);
    } catch (e) {
        console.error('Failed to load GRs:', e);
    }
}

function renderGR(receipts) {
    const list = document.getElementById('grList');
    if (!list) return;
    if (receipts.length === 0) {
        list.innerHTML = '<div class="data-item">No goods receipts found</div>';
        return;
    }
    list.innerHTML = receipts.map(gr => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${gr.gr_number}</div>
                <div class="data-item-subtitle">
                    ${gr.supplier?.name || 'N/A'} | ${formatDate(gr.receipt_date)} | 
                    <span class="${getStatusClass(gr.status)}">${gr.status}</span>
                </div>
            </div>
            <div class="data-item-actions">
                ${gr.status === 'pending' ? '<button class="btn-secondary" onclick="completeGR(' + gr.id + ')">Complete</button>' : ''}
            </div>
        </div>
    `).join('');
}

document.getElementById('grForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#grItemsBody tr');
    const items = Array.from(rows).map(row => ({
        material_id: row.querySelector('.gr-material')?.value,
        quantity: parseFloat(row.querySelector('.gr-qty')?.value) || 0,
        unit_cost: parseFloat(row.querySelector('.gr-cost')?.value) || 0
    })).filter(item => item.material_id && item.quantity > 0);
    
    const data = {
        purchase_order_id: document.getElementById('grPO').value || null,
        supplier_id: document.getElementById('grSupplier').value,
        warehouse_id: document.getElementById('grWarehouse').value,
        notes: document.getElementById('grNotes').value,
        items: items
    };
    
    try {
        await api('/goods-receiving/goods-receipts', { method: 'POST', body: data });
        hideModal('grModal');
        loadGoodsReceipts();
    } catch (error) {
        alert(error.message);
    }
});

async function completeGR(id) {
    try {
        await api(`/goods-receiving/goods-receipts/${id}/complete`, { method: 'PUT', body: {} });
        loadGoodsReceipts();
    } catch (e) {
        alert(e.message);
    }
}
