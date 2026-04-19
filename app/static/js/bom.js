document.addEventListener('DOMContentLoaded', async function() {
    await loadProductsSelect();
    loadBOM();
});

async function loadProductsSelect() {
    try {
        const data = await api('/production/products');
        const select = document.getElementById('bomProduct');
        if (select) select.innerHTML = data.products.map(p => `<option value="${p.id}">${p.code} - ${p.name}</option>`).join('');
    } catch (e) {
        console.error('Failed to load products:', e);
    }
}

async function loadMaterialsForBOM() {
    try {
        const data = await api('/procurement/materials');
        return data.materials;
    } catch (e) {
        return [];
    }
}

async function loadBOM() {
    try {
        const data = await api('/production/bom');
        renderBOM(data.bill_of_materials);
    } catch (e) {
        console.error('Failed to load BOMs:', e);
    }
}

function renderBOM(boms) {
    const list = document.getElementById('bomList');
    if (!list) return;
    if (boms.length === 0) {
        list.innerHTML = '<div class="data-item">No BOMs found</div>';
        return;
    }
    list.innerHTML = boms.map(b => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${b.product?.name || 'N/A'} - v${b.version}</div>
                <div class="data-item-subtitle">${b.items?.length || 0} components</div>
            </div>
        </div>
    `).join('');
}

let bomMaterials = [];

document.getElementById('bomForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#bomItemsBody tr');
    const items = Array.from(rows).map(row => ({
        component_id: row.querySelector('.bom-component')?.value,
        quantity: parseFloat(row.querySelector('.bom-qty')?.value) || 0
    })).filter(item => item.component_id && item.quantity > 0);
    
    const data = {
        product_id: document.getElementById('bomProduct').value,
        version: document.getElementById('bomVersion').value,
        items: items
    };
    
    try {
        await api('/production/bom', { method: 'POST', body: data });
        hideModal('bomModal');
        loadBOM();
    } catch (error) {
        alert(error.message);
    }
});

async function addBOMItem() {
    if (bomMaterials.length === 0) {
        bomMaterials = await loadMaterialsForBOM();
    }
    const body = document.getElementById('bomItemsBody');
    if (!body) return;
    const row = document.createElement('tr');
    row.innerHTML = `
        <td><select class="bom-component">${bomMaterials.map(m => `<option value="${m.id}">${m.code} - ${m.name}</option>`).join('')}</select></td>
        <td><input type="number" class="bom-qty" value="1" min="0.001" step="0.001"></td>
        <td><button type="button" onclick="this.parentElement.parentElement.remove()">X</button></td>
    `;
    body.appendChild(row);
}
