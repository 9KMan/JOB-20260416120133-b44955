document.addEventListener('DOMContentLoaded', loadInvoices);

async function loadInvoices() {
    try {
        const data = await api('/financial/invoices');
        renderInvoices(data.invoices);
    } catch (e) {
        console.error('Failed to load invoices:', e);
    }
}

function renderInvoices(invoices) {
    const list = document.getElementById('invoiceList');
    if (!list) return;
    if (invoices.length === 0) {
        list.innerHTML = '<div class="data-item">No invoices found</div>';
        return;
    }
    list.innerHTML = invoices.map(inv => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${inv.invoice_number}</div>
                <div class="data-item-subtitle">
                    ${inv.customer?.name || 'N/A'} | ${formatDate(inv.invoice_date)} | 
                    Due: ${formatDate(inv.due_date)} | 
                    <span class="${getStatusClass(inv.status)}">${inv.status}</span> | 
                    ${formatCurrency(inv.total_amount)}
                </div>
            </div>
        </div>
    `).join('');
}
