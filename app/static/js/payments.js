document.addEventListener('DOMContentLoaded', async function() {
    await loadInvoicesSelect();
    loadPayments();
});

async function loadInvoicesSelect() {
    try {
        const data = await api('/financial/invoices?status=issued');
        const select = document.getElementById('paymentInvoice');
        if (select) select.innerHTML = data.invoices.map(inv => 
            `<option value="${inv.id}">${inv.invoice_number} - ${formatCurrency(inv.total_amount - inv.amount_paid)} due</option>`
        ).join('');
    } catch (e) {}
}

async function loadPayments() {
    try {
        const data = await api('/financial/payments');
        renderPayments(data.payments);
    } catch (e) {
        console.error('Failed to load payments:', e);
    }
}

function renderPayments(payments) {
    const list = document.getElementById('paymentList');
    if (!list) return;
    if (payments.length === 0) {
        list.innerHTML = '<div class="data-item">No payments found</div>';
        return;
    }
    list.innerHTML = payments.map(p => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${p.payment_number}</div>
                <div class="data-item-subtitle">
                    Invoice #${p.invoice_id} | ${formatDate(p.payment_date)} | 
                    ${formatCurrency(p.amount)} | ${p.payment_method || ''}
                </div>
            </div>
        </div>
    `).join('');
}

document.getElementById('paymentForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        invoice_id: document.getElementById('paymentInvoice').value,
        amount: parseFloat(document.getElementById('paymentAmount').value) || 0,
        payment_date: document.getElementById('paymentDate').value,
        payment_method: document.getElementById('paymentMethod').value,
        reference_number: document.getElementById('paymentRef').value
    };
    try {
        await api('/financial/payments', { method: 'POST', body: data });
        hideModal('paymentModal');
        loadPayments();
        loadInvoicesSelect();
    } catch (error) {
        alert(error.message);
    }
});
