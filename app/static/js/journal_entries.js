let jeLineCount = 0;
window.accountsCache = [];

document.addEventListener('DOMContentLoaded', async function() {
    await loadAccountsCache();
    loadJournalEntries();
});

async function loadAccountsCache() {
    try {
        const data = await api('/financial/accounts');
        window.accountsCache = data.accounts;
    } catch (e) {}
}

async function loadJournalEntries() {
    try {
        const data = await api('/financial/journal-entries');
        renderJournalEntries(data.journal_entries);
    } catch (e) {
        console.error('Failed to load journal entries:', e);
    }
}

function renderJournalEntries(entries) {
    const list = document.getElementById('jeList');
    if (!list) return;
    if (entries.length === 0) {
        list.innerHTML = '<div class="data-item">No journal entries found</div>';
        return;
    }
    list.innerHTML = entries.map(e => `
        <div class="data-item">
            <div class="data-item-content">
                <div class="data-item-title">${e.entry_number}</div>
                <div class="data-item-subtitle">
                    ${formatDate(e.entry_date)} | ${e.description || ''} | 
                    ${e.is_balanced ? 'Balanced' : 'Not Balanced'}
                </div>
            </div>
        </div>
    `).join('');
}

function addJELine() {
    const body = document.getElementById('jeLines');
    if (!body) return;
    jeLineCount++;
    const row = document.createElement('tr');
    row.innerHTML = `
        <td><select class="je-account">${getAccountsOptions()}</select></td>
        <td><input type="number" class="je-debit" value="0" step="0.01" onchange="calculateJETotals()"></td>
        <td><input type="number" class="je-credit" value="0" step="0.01" onchange="calculateJETotals()"></td>
        <td><button type="button" onclick="this.parentElement.parentElement.remove(); calculateJETotals()">X</button></td>
    `;
    body.appendChild(row);
}

function getAccountsOptions() {
    return window.accountsCache.map(a => `<option value="${a.id}">${a.account_code} - ${a.account_name}</option>`).join('');
}

function calculateJETotals() {
    let debitTotal = 0, creditTotal = 0;
    document.querySelectorAll('#jeLines tr').forEach(row => {
        debitTotal += parseFloat(row.querySelector('.je-debit')?.value) || 0;
        creditTotal += parseFloat(row.querySelector('.je-credit')?.value) || 0;
    });
    document.getElementById('jeDebitTotal').textContent = debitTotal.toFixed(2);
    document.getElementById('jeCreditTotal').textContent = creditTotal.toFixed(2);
}

document.getElementById('jeForm')?.addEventListener('submit', async function(e) {
    e.preventDefault();
    const rows = document.querySelectorAll('#jeLines tr');
    const lines = Array.from(rows).map(row => ({
        account_id: row.querySelector('.je-account')?.value,
        debit: parseFloat(row.querySelector('.je-debit')?.value) || 0,
        credit: parseFloat(row.querySelector('.je-credit')?.value) || 0
    })).filter(line => line.account_id && (line.debit > 0 || line.credit > 0));
    
    const data = {
        entry_date: document.getElementById('jeDate').value,
        description: document.getElementById('jeDescription').value,
        reference: document.getElementById('jeReference').value,
        lines: lines
    };
    
    try {
        await api('/financial/journal-entries', { method: 'POST', body: data });
        hideModal('jeModal');
        loadJournalEntries();
    } catch (error) {
        alert(error.message);
    }
});
