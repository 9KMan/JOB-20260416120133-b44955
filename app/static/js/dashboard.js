document.addEventListener('DOMContentLoaded', loadDashboard);

async function loadDashboard() {
    try {
        const data = await api('/reporting/dashboard/kpis');
        renderKPIs(data.kpis);
    } catch (e) {
        console.error('Failed to load dashboard:', e);
    }
}

function renderKPIs(kpis) {
    const grid = document.getElementById('kpi-grid');
    if (!grid) return;
    
    grid.innerHTML = `
        <div class="kpi-card">
            <div class="kpi-card-title">Total Purchase Orders</div>
            <div class="kpi-card-value">${formatCurrency(kpis.purchase_orders.total)}</div>
            <div class="kpi-card-sub">This month: ${formatCurrency(kpis.purchase_orders.this_month)}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Total Sales Orders</div>
            <div class="kpi-card-value">${formatCurrency(kpis.sales_orders.total)}</div>
            <div class="kpi-card-sub">This month: ${formatCurrency(kpis.sales_orders.this_month)}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Accounts Receivable</div>
            <div class="kpi-card-value">${formatCurrency(kpis.accounts_receivable.total)}</div>
            <div class="kpi-card-sub">${kpis.accounts_receivable.overdue_count} overdue invoices</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Production In Progress</div>
            <div class="kpi-card-value">${kpis.production.in_progress}</div>
            <div class="kpi-card-sub">${kpis.production.completed_this_month} completed this month</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Inventory Value</div>
            <div class="kpi-card-value">${formatCurrency(kpis.inventory.total_value)}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Active Customers</div>
            <div class="kpi-card-value">${kpis.customers.active}</div>
        </div>
        <div class="kpi-card">
            <div class="kpi-card-title">Active Suppliers</div>
            <div class="kpi-card-value">${kpis.suppliers.active}</div>
        </div>
    `;
}
