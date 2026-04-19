document.addEventListener('DOMContentLoaded', function() {
    loadAccounts();
});

async function loadAccounts() {
    try {
        const type = document.getElementById('typeFilter')?.value || '';
        const endpoint = type ? `/financial/accounts?account_type=${type}` : '/financial/accounts';
        const data = await api(endpoint);
        renderAccounts(data.accounts);
    } catch (e) {
        console.error('Failed to load accounts:', e);
    }
}

function renderAccounts(accounts) {
    const list = document.getElementById('accountList');
    if (!list) return;
    if (accounts.length === 0) {
        list.innerHTML = '<div class="data-item">No accounts found</div>';
        return;
    }
    list.innerHTML = accounts.map(a => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${a.account_code} - ${a.account_name}</div>
                <div class="data-item-subtitle">${a.account_type}</div>
            </div>
        </div>
    `).join('');
}

document.getElementById('accountForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const data = {
        account_code: document.getElementById('accountCode').value,
        account_name: document.getElementById('accountName').value,
        account_type: document.getElementById('accountType').value,
        description: document.getElementById('accountDescription').value
    };
    try {
        await api('/financial/accounts', { method: 'POST', body: data });
        hideModal('accountModal');
        loadAccounts();
    } catch (error) {
        alert(error.message);
    }
});
