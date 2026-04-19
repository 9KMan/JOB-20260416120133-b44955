async function loadInventoryValuation() {
    try {
        const data = await api('/reporting/reports/inventory-valuation');
        const container = document.getElementById('inventoryReport');
        if (!container) return;
        container.innerHTML = `
            <table class="data-table">
                <tr><th>Total Value:</th><td>${formatCurrency(data.inventory_valuation.total_value)}</td></tr>
            </table>
        `;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadSalesAnalytics() {
    const startDate = document.getElementById('salesStartDate')?.value;
    const endDate = document.getElementById('salesEndDate')?.value;
    let endpoint = '/reporting/reports/sales-analytics';
    const params = [];
    if (startDate) params.push(`start_date=${startDate}`);
    if (endDate) params.push(`end_date=${endDate}`);
    if (params.length) endpoint += '?' + params.join('&');
    
    try {
        const data = await api(endpoint);
        const container = document.getElementById('salesReport');
        if (!container) return;
        let html = '<table class="data-table"><thead><tr><th>Product</th><th>Quantity</th><th>Sales</th></tr></thead><tbody>';
        data.sales_analytics.by_product?.forEach(p => {
            html += `<tr><td>${p.name}</td><td>${p.total_quantity}</td><td>${formatCurrency(p.total_sales)}</td></tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadProductionEfficiency() {
    try {
        const data = await api('/reporting/reports/production-efficiency');
        const container = document.getElementById('productionReport');
        if (!container) return;
        container.innerHTML = `
            <p>Average Efficiency: ${(data.production_efficiency.average_efficiency || 0).toFixed(1)}%</p>
            <p>Total Orders: ${data.production_efficiency.total_orders}</p>
        `;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadARAging() {
    try {
        const data = await api('/reporting/reports/ar-aging');
        const container = document.getElementById('arReport');
        if (!container) return;
        const buckets = data.ar_aging_report.aging_buckets;
        container.innerHTML = `
            <table class="data-table">
                <tr><th>Current</th><td>${formatCurrency(buckets.current)}</td></tr>
                <tr><th>1-30 Days</th><td>${formatCurrency(buckets['1-30'])}</td></tr>
                <tr><th>31-60 Days</th><td>${formatCurrency(buckets['31-60'])}</td></tr>
                <tr><th>61-90 Days</th><td>${formatCurrency(buckets['61-90'])}</td></tr>
                <tr><th>Over 90 Days</th><td>${formatCurrency(buckets.over_90)}</td></tr>
                <tr><th><strong>Total</strong></th><td><strong>${formatCurrency(buckets.total_aging)}</strong></td></tr>
            </table>
        `;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadPurchaseAnalysis() {
    try {
        const data = await api('/reporting/reports/purchase-analysis');
        const container = document.getElementById('purchaseReport');
        if (!container) return;
        let html = '<h4>By Supplier</h4><table class="data-table"><thead><tr><th>Supplier</th><th>Total</th></tr></thead><tbody>';
        data.purchase_analysis.by_supplier?.forEach(s => {
            html += `<tr><td>${s.name}</td><td>${formatCurrency(s.total_purchases)}</td></tr>`;
        });
        html += '</tbody></table>';
        container.innerHTML = html;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadBalanceSheet() {
    try {
        const data = await api('/financial/balance-sheet');
        const container = document.getElementById('balanceSheetReport');
        if (!container) return;
        const bs = data.balance_sheet;
        container.innerHTML = `
            <h4>Assets: ${formatCurrency(bs.total_assets)}</h4>
            <h4>Liabilities: ${formatCurrency(bs.total_liabilities)}</h4>
            <h4>Equity: ${formatCurrency(bs.total_equity)}</h4>
        `;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}

async function loadIncomeStatement() {
    try {
        const data = await api('/financial/income-statement');
        const container = document.getElementById('incomeStatementReport');
        if (!container) return;
        const is = data.income_statement;
        container.innerHTML = `
            <h4>Revenue: ${formatCurrency(is.total_revenue)}</h4>
            <h4>Expenses: ${formatCurrency(is.total_expense)}</h4>
            <h4>Net Income: ${formatCurrency(is.net_income)}</h4>
        `;
    } catch (e) {
        console.error('Failed to load report:', e);
    }
}
