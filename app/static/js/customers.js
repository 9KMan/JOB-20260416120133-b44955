document.addEventListener('DOMContentLoaded', loadCustomers);

async function loadCustomers() {
    try {
        const data = await api('/sales/customers');
        renderCustomers(data.customers);
    } catch (e) {
        console.error('Failed to load customers:', e);
    }
}

function renderCustomers(customers) {
    const list = document.getElementById('customerList');
    if (!list) return;
    if (customers.length === 0) {
        list.innerHTML = '<div class="data-item">No customers found</div>';
        return;
    }
    list.innerHTML = customers.map(c => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${c.code} - ${c.name}</div>
                <div class="data-item-subtitle">${c.email || ''} | Credit Limit: ${formatCurrency(c.credit_limit)}</div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="editCustomer(${c.id})">Edit</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('customerForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        code: document.getElementById('customerCode').value,
        name: document.getElementById('customerName').value,
        contact_person: document.getElementById('customerContact').value,
        email: document.getElementById('customerEmail').value,
        phone: document.getElementById('customerPhone').value,
        address: document.getElementById('customerAddress').value,
        credit_limit: parseFloat(document.getElementById('customerCreditLimit').value) || 0
    };
    try {
        await api('/sales/customers', { method: 'POST', body: data });
        hideModal('customerModal');
        loadCustomers();
    } catch (error) {
        alert(error.message);
    }
});

async function editCustomer(id) {
    try {
        const data = await api(`/sales/customers/${id}`);
        const c = data.customer;
        document.getElementById('customerCode').value = c.code;
        document.getElementById('customerName').value = c.name;
        document.getElementById('customerContact').value = c.contact_person || '';
        document.getElementById('customerEmail').value = c.email || '';
        document.getElementById('customerPhone').value = c.phone || '';
        document.getElementById('customerAddress').value = c.address || '';
        document.getElementById('customerCreditLimit').value = c.credit_limit;
        showModal('customerModal');
    } catch (e) {
        alert(e.message);
    }
}
