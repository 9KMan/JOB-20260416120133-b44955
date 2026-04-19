document.addEventListener('DOMContentLoaded', loadSuppliers);

async function loadSuppliers() {
    try {
        const data = await api('/procurement/suppliers');
        renderSuppliers(data.suppliers);
    } catch (e) {
        console.error('Failed to load suppliers:', e);
    }
}

function renderSuppliers(suppliers) {
    const list = document.getElementById('supplierList');
    if (!list) return;
    
    if (suppliers.length === 0) {
        list.innerHTML = '<div class="data-item">No suppliers found</div>';
        return;
    }
    
    list.innerHTML = suppliers.map(s => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${s.code} - ${s.name}</div>
                <div class="data-item-subtitle">${s.email || ''} | ${s.phone || ''} | ${s.city || ''}</div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="editSupplier(${s.id})">Edit</button>
                <button class="btn-secondary" onclick="deleteSupplier(${s.id})">Delete</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('supplierForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const id = document.getElementById('supplierId').value;
    const data = {
        code: document.getElementById('supplierCode').value,
        name: document.getElementById('supplierName').value,
        contact_person: document.getElementById('supplierContact').value,
        email: document.getElementById('supplierEmail').value,
        phone: document.getElementById('supplierPhone').value,
        address: document.getElementById('supplierAddress').value,
        city: document.getElementById('supplierCity').value,
        country: document.getElementById('supplierCountry').value
    };
    
    try {
        if (id) {
            await api(`/procurement/suppliers/${id}`, { method: 'PUT', body: data });
        } else {
            await api('/procurement/suppliers', { method: 'POST', body: data });
        }
        hideModal('supplierModal');
        loadSuppliers();
    } catch (error) {
        alert(error.message);
    }
});

async function editSupplier(id) {
    try {
        const data = await api(`/procurement/suppliers/${id}`);
        const s = data.supplier;
        
        document.getElementById('supplierId').value = s.id;
        document.getElementById('supplierCode').value = s.code;
        document.getElementById('supplierName').value = s.name;
        document.getElementById('supplierContact').value = s.contact_person || '';
        document.getElementById('supplierEmail').value = s.email || '';
        document.getElementById('supplierPhone').value = s.phone || '';
        document.getElementById('supplierAddress').value = s.address || '';
        document.getElementById('supplierCity').value = s.city || '';
        document.getElementById('supplierCountry').value = s.country || '';
        
        document.getElementById('modalTitle').textContent = 'Edit Supplier';
        showModal('supplierModal');
    } catch (e) {
        alert(e.message);
    }
}

async function deleteSupplier(id) {
    if (!confirm('Are you sure you want to delete this supplier?')) return;
    
    try {
        await api(`/procurement/suppliers/${id}`, { method: 'DELETE' });
        loadSuppliers();
    } catch (e) {
        alert(e.message);
    }
}
