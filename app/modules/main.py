from flask import Blueprint, render_template, jsonify
from flask_login import login_required

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('dashboard.html')

@main_bp.route('/suppliers')
@login_required
def suppliers():
    return render_template('suppliers.html')

@main_bp.route('/materials')
@login_required
def materials():
    return render_template('materials.html')

@main_bp.route('/purchase-orders')
@login_required
def purchase_orders():
    return render_template('purchase_orders.html')

@main_bp.route('/goods-receiving')
@login_required
def goods_receiving():
    return render_template('goods_receiving.html')

@main_bp.route('/products')
@login_required
def products():
    return render_template('products.html')

@main_bp.route('/bom')
@login_required
def bom():
    return render_template('bom.html')

@main_bp.route('/production-orders')
@login_required
def production_orders():
    return render_template('production_orders.html')

@main_bp.route('/packaging-orders')
@login_required
def packaging_orders():
    return render_template('packaging_orders.html')

@main_bp.route('/customers')
@login_required
def customers():
    return render_template('customers.html')

@main_bp.route('/sales-orders')
@login_required
def sales_orders():
    return render_template('sales_orders.html')

@main_bp.route('/invoices')
@login_required
def invoices():
    return render_template('invoices.html')

@main_bp.route('/payments')
@login_required
def payments():
    return render_template('payments.html')

@main_bp.route('/accounts')
@login_required
def accounts():
    return render_template('accounts.html')

@main_bp.route('/journal-entries')
@login_required
def journal_entries():
    return render_template('journal_entries.html')

@main_bp.route('/reports')
@login_required
def reports():
    return render_template('reports.html')

@main_bp.route('/warehouses')
@login_required
def warehouses():
    return render_template('warehouses.html')

@main_bp.route('/stock')
@login_required
def stock():
    return render_template('stock.html')
