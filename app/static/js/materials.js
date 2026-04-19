document.addEventListener('DOMContentLoaded', async function() {
    await loadSuppliersSelect();
    loadMaterials();
});

async function loadSuppliersSelect() {
    try {
        const data = await api('/procurement/suppliers');
        const select = document.getElementById('materialSupplier');
        if (select) {
            select.innerHTML = '<option value="">-- Select Supplier --</option>' +
                data.suppliers.map(s => `<option value="${s.id}">${s.code} - ${s.name}</option>`).join('');
        }
    } catch (e) {
        console.error('Failed to load suppliers:', e);
    }
}

async function loadMaterials() {
    try {
        const data = await api('/procurement/materials');
        renderMaterials(data.materials);
    } catch (e) {
        console.error('Failed to load materials:', e);
    }
}

function renderMaterials(materials) {
    const list = document.getElementById('materialList');
    if (!list) return;
    
    if (materials.length === 0) {
        list.innerHTML = '<div class="data-item">No materials found</div>';
        return;
    }
    
    list.innerHTML = materials.map(m => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${m.code} - ${m.name}</div>
                <div class="data-item-subtitle">${m.material_type || ''} | ${m.unit} | ${formatCurrency(m.unit_price)}</div>
            </div>
            <div class="data-item-actions">
                <button class="btn-secondary" onclick="editMaterial(${m.id})">Edit</button>
                <button class="btn-secondary" onclick="deleteMaterial(${m.id})">Delete</button>
            </div>
        </div>
    `).join('');
}

document.getElementById('materialForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const id = document.getElementById('materialId').value;
    const data = {
        code: document.getElementById('materialCode').value,
        name: document.getElementById('materialName').value,
        description: document.getElementById('materialDescription').value,
        unit: document.getElementById('materialUnit').value,
        unit_price: parseFloat(document.getElementById('materialUnitPrice').value) || 0,
        material_type: document.getElementById('materialType').value,
        preferred_supplier_id: document.getElementById('materialSupplier').value || null
    };
    
    try {
        if (id) {
            await api(`/procurement/materials/${id}`, { method: 'PUT', body: data });
        } else {
            await api('/procurement/materials', { method: 'POST', body: data });
        }
        hideModal('materialModal');
        loadMaterials();
    } catch (error) {
        alert(error.message);
    }
});

async function editMaterial(id) {
    try {
        const data = await api(`/procurement/materials/${id}`);
        const m = data.material;
        
        document.getElementById('materialId').value = m.id;
        document.getElementById('materialCode').value = m.code;
        document.getElementById('materialName').value = m.name;
        document.getElementById('materialDescription').value = m.description || '';
        document.getElementById('materialUnit').value = m.unit;
        document.getElementById('materialUnitPrice').value = m.unit_price;
        document.getElementById('materialType').value = m.material_type || 'raw_material';
        document.getElementById('materialSupplier').value = m.preferred_supplier_id || '';
        
        document.getElementById('modalTitle').textContent = 'Edit Material';
        showModal('materialModal');
    } catch (e) {
        alert(e.message);
    }
}

async function deleteMaterial(id) {
    if (!confirm('Are you sure you want to delete this material?')) return;
    
    try {
        await api(`/procurement/materials/${id}`, { method: 'DELETE' });
        loadMaterials();
    } catch (e) {
        alert(e.message);
    }
}
