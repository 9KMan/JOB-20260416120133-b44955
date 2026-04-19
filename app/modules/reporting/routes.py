from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import (
    PurchaseOrder, GoodsReceipt, ProductionOrder, PackagingOrder,
    SalesOrder, Invoice, Payment, Stock, Material, Product,
    Customer, Supplier
)
from datetime import datetime, date, timedelta
from sqlalchemy import func

reporting_bp = Blueprint('reporting', __name__)

# Executive Dashboard KPIs
@reporting_bp.route('/dashboard/kpis', methods=['GET'])
@login_required
def dashboard_kpis():
    today = date.today()
    start_of_month = today.replace(day=1)
    start_of_year = today.replace(month=1, day=1)
    
    # Purchase Order Metrics
    po_total = db.session.query(func.sum(PurchaseOrder.total_amount)).filter(
        PurchaseOrder.status.in_(['approved', 'received'])
    ).scalar() or 0
    
    po_this_month = db.session.query(func.sum(PurchaseOrder.total_amount)).filter(
        PurchaseOrder.status.in_(['approved', 'received']),
        PurchaseOrder.order_date >= start_of_month
    ).scalar() or 0
    
    # Sales Order Metrics
    so_total = db.session.query(func.sum(SalesOrder.total_amount)).filter(
        SalesOrder.status.in_(['confirmed', 'shipped', 'invoiced'])
    ).scalar() or 0
    
    so_this_month = db.session.query(func.sum(SalesOrder.total_amount)).filter(
        SalesOrder.status.in_(['confirmed', 'shipped', 'invoiced']),
        SalesOrder.order_date >= start_of_month
    ).scalar() or 0
    
    # Invoice Metrics
    ar_total = db.session.query(func.sum(Invoice.total_amount - Invoice.amount_paid)).filter(
        Invoice.status.in_(['issued', 'overdue'])
    ).scalar() or 0
    
    overdue_invoices = Invoice.query.filter(
        Invoice.status == 'issued',
        Invoice.due_date < today
    ).count()
    
    # Production Metrics
    production_in_progress = ProductionOrder.query.filter_by(status='in_progress').count()
    production_completed_this_month = ProductionOrder.query.filter(
        ProductionOrder.status == 'completed',
        ProductionOrder.actual_end_date >= start_of_month
    ).count()
    
    # Inventory Value
    material_stock_value = db.session.query(
        func.sum(Stock.quantity * Stock.unit_cost)
    ).filter(Stock.material_id.isnot(None)).scalar() or 0
    
    product_stock_value = db.session.query(
        func.sum(Stock.quantity * Stock.unit_cost)
    ).filter(Stock.product_id.isnot(None)).scalar() or 0
    
    total_inventory_value = float(material_stock_value) + float(product_stock_value)
    
    # Customer & Supplier counts
    active_customers = Customer.query.filter_by(is_active=True).count()
    active_suppliers = Supplier.query.filter_by(is_active=True).count()
    
    return jsonify({
        'kpis': {
            'purchase_orders': {
                'total': float(po_total),
                'this_month': float(po_this_month)
            },
            'sales_orders': {
                'total': float(so_total),
                'this_month': float(so_this_month)
            },
            'accounts_receivable': {
                'total': float(ar_total),
                'overdue_count': overdue_invoices
            },
            'production': {
                'in_progress': production_in_progress,
                'completed_this_month': production_completed_this_month
            },
            'inventory': {
                'total_value': total_inventory_value
            },
            'customers': {
                'active': active_customers
            },
            'suppliers': {
                'active': active_suppliers
            }
        }
    })

# Inventory Valuation Report
@reporting_bp.route('/reports/inventory-valuation', methods=['GET'])
@login_required
def inventory_valuation():
    warehouse_id = request.args.get('warehouse_id')
    
    query = db.session.query(
        Stock.id,
        Material.code.label('item_code'),
        Material.name.label('item_name'),
        Material.unit,
        Stock.quantity,
        Stock.unit_cost,
        (Stock.quantity * Stock.unit_cost).label('total_value')
    ).join(Material, Stock.material_id == Material.id
    ).filter(Stock.material_id.isnot(None))
    
    if warehouse_id:
        query = query.filter(Stock.warehouse_id == warehouse_id)
    
    materials = query.all()
    
    product_query = db.session.query(
        Stock.id,
        Product.code.label('item_code'),
        Product.name.label('item_name'),
        Product.unit,
        Stock.quantity,
        Stock.unit_cost,
        (Stock.quantity * Stock.unit_cost).label('total_value')
    ).join(Product, Stock.product_id == Product.id
    ).filter(Stock.product_id.isnot(None))
    
    if warehouse_id:
        product_query = product_query.filter(Stock.warehouse_id == warehouse_id)
    
    products = product_query.all()
    
    total_value = sum(float(m.total_value or 0) for m in materials) + \
                  sum(float(p.total_value or 0) for p in products)
    
    return jsonify({
        'inventory_valuation': {
            'materials': [{
                'id': m.id,
                'code': m.item_code,
                'name': m.item_name,
                'unit': m.unit,
                'quantity': float(m.quantity),
                'unit_cost': float(m.unit_cost),
                'total_value': float(m.total_value)
            } for m in materials],
            'products': [{
                'id': p.id,
                'code': p.item_code,
                'name': p.item_name,
                'unit': p.unit,
                'quantity': float(p.quantity),
                'unit_cost': float(p.unit_cost),
                'total_value': float(p.total_value)
            } for p in products],
            'total_value': total_value
        }
    })

# Sales Analytics
@reporting_bp.route('/reports/sales-analytics', methods=['GET'])
@login_required
def sales_analytics():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date', date.today())
    
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    # Sales by customer
    sales_by_customer = db.session.query(
        Customer.id,
        Customer.code,
        Customer.name,
        func.sum(SalesOrder.total_amount).label('total_sales')
    ).join(SalesOrder, Customer.id == SalesOrder.customer_id
    ).filter(SalesOrder.status.in_(['confirmed', 'shipped', 'invoiced']))
    
    if start_date:
        sales_by_customer = sales_by_customer.filter(SalesOrder.order_date >= start_date)
    sales_by_customer = sales_by_customer.filter(SalesOrder.order_date <= end_date
    ).group_by(Customer.id, Customer.code, Customer.name).all()
    
    # Sales by product
    sales_by_product = db.session.query(
        Product.id,
        Product.code,
        Product.name,
        func.sum(SalesOrderItem.quantity).label('total_quantity'),
        func.sum(SalesOrderItem.line_total).label('total_sales')
    ).join(SalesOrderItem, Product.id == SalesOrderItem.product_id
    ).join(SalesOrder, SalesOrderItem.sales_order_id == SalesOrder.id
    ).filter(SalesOrder.status.in_(['confirmed', 'shipped', 'invoiced']))
    
    if start_date:
        sales_by_product = sales_by_product.filter(SalesOrder.order_date >= start_date)
    sales_by_product = sales_by_product.filter(SalesOrder.order_date <= end_date
    ).group_by(Product.id, Product.code, Product.name).all()
    
    # Monthly sales trend
    monthly_sales = db.session.query(
        func.extract('year', SalesOrder.order_date).label('year'),
        func.extract('month', SalesOrder.order_date).label('month'),
        func.sum(SalesOrder.total_amount).label('total_sales')
    ).filter(SalesOrder.status.in_(['confirmed', 'shipped', 'invoiced'])
    ).filter(SalesOrder.order_date <= end_date
    )
    
    if start_date:
        monthly_sales = monthly_sales.filter(SalesOrder.order_date >= start_date)
    
    monthly_sales = monthly_sales.group_by(
        func.extract('year', SalesOrder.order_date),
        func.extract('month', SalesOrder.order_date)
    ).order_by(
        func.extract('year', SalesOrder.order_date),
        func.extract('month', SalesOrder.order_date)
    ).all()
    
    return jsonify({
        'sales_analytics': {
            'by_customer': [{
                'id': c.id,
                'code': c.code,
                'name': c.name,
                'total_sales': float(c.total_sales or 0)
            } for c in sales_by_customer],
            'by_product': [{
                'id': p.id,
                'code': p.code,
                'name': p.name,
                'total_quantity': float(p.total_quantity or 0),
                'total_sales': float(p.total_sales or 0)
            } for p in sales_by_product],
            'monthly_trend': [{
                'year': int(s.year),
                'month': int(s.month),
                'total_sales': float(s.total_sales or 0)
            } for s in monthly_sales]
        }
    })

# Production Efficiency Report
@reporting_bp.route('/reports/production-efficiency', methods=['GET'])
@login_required
def production_efficiency():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date', date.today())
    
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    query = ProductionOrder.query.filter(ProductionOrder.status == 'completed')
    
    if start_date:
        query = query.filter(ProductionOrder.actual_end_date >= start_date)
    query = query.filter(ProductionOrder.actual_end_date <= end_date)
    
    orders = query.all()
    
    efficiency_data = []
    for order in orders:
        planned_days = (order.planned_end_date - order.planned_start_date).days if order.planned_end_date and order.planned_start_date else 0
        actual_days = (order.actual_end_date - order.actual_start_date).days if order.actual_end_date and order.actual_start_date else 0
        
        efficiency_data.append({
            'order_number': order.production_order_number,
            'product': order.product.name if order.product else None,
            'quantity': float(order.quantity),
            'planned_days': planned_days,
            'actual_days': actual_days,
            'efficiency': (planned_days / actual_days * 100) if actual_days > 0 else 100
        })
    
    avg_efficiency = sum(d['efficiency'] for d in efficiency_data) / len(efficiency_data) if efficiency_data else 0
    
    return jsonify({
        'production_efficiency': {
            'orders': efficiency_data,
            'average_efficiency': avg_efficiency,
            'total_orders': len(efficiency_data)
        }
    })

# AR Aging Report (Detailed)
@reporting_bp.route('/reports/ar-aging', methods=['GET'])
@login_required
def ar_aging_report():
    customer_id = request.args.get('customer_id')
    
    query = db.session.query(
        Invoice.id,
        Invoice.invoice_number,
        Customer.code.label('customer_code'),
        Customer.name.label('customer_name'),
        Invoice.invoice_date,
        Invoice.due_date,
        Invoice.total_amount,
        Invoice.amount_paid,
        (Invoice.total_amount - Invoice.amount_paid).label('balance_due'),
        (date.today() - Invoice.due_date).label('days_overdue')
    ).join(Customer, Invoice.customer_id == Customer.id
    ).filter(Invoice.status.in_(['issued', 'overdue']))
    
    if customer_id:
        query = query.filter(Customer.id == customer_id)
    
    invoices = query.all()
    
    aging_buckets = {
        'current': 0,
        '1-30': 0,
        '31-60': 0,
        '61-90': 0,
        'over_90': 0
    }
    
    details = []
    for inv in invoices:
        days_overdue = (date.today() - inv.due_date).days if inv.due_date else 0
        balance = float(inv.balance_due or 0)
        
        if days_overdue <= 0:
            aging_buckets['current'] += balance
        elif days_overdue <= 30:
            aging_buckets['1-30'] += balance
        elif days_overdue <= 60:
            aging_buckets['31-60'] += balance
        elif days_overdue <= 90:
            aging_buckets['61-90'] += balance
        else:
            aging_buckets['over_90'] += balance
        
        details.append({
            'invoice_id': inv.id,
            'invoice_number': inv.invoice_number,
            'customer_code': inv.customer_code,
            'customer_name': inv.customer_name,
            'invoice_date': inv.invoice_date.isoformat() if inv.invoice_date else None,
            'due_date': inv.due_date.isoformat() if inv.due_date else None,
            'total_amount': float(inv.total_amount or 0),
            'amount_paid': float(inv.amount_paid or 0),
            'balance_due': balance,
            'days_overdue': max(0, days_overdue)
        })
    
    return jsonify({
        'ar_aging_report': {
            'aging_buckets': aging_buckets,
            'total_aging': sum(aging_buckets.values()),
            'details': details
        }
    })

# Purchase Analysis
@reporting_bp.route('/reports/purchase-analysis', methods=['GET'])
@login_required
def purchase_analysis():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date', date.today())
    
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    # Purchase by supplier
    purchase_by_supplier = db.session.query(
        Supplier.id,
        Supplier.code,
        Supplier.name,
        func.sum(PurchaseOrder.total_amount).label('total_purchases')
    ).join(PurchaseOrder, Supplier.id == PurchaseOrder.supplier_id
    ).filter(PurchaseOrder.status.in_(['approved', 'received']))
    
    if start_date:
        purchase_by_supplier = purchase_by_supplier.filter(PurchaseOrder.order_date >= start_date)
    purchase_by_supplier = purchase_by_supplier.filter(PurchaseOrder.order_date <= end_date
    ).group_by(Supplier.id, Supplier.code, Supplier.name).all()
    
    # Purchase by material
    purchase_by_material = db.session.query(
        Material.id,
        Material.code,
        Material.name,
        func.sum(PurchaseOrderItem.quantity).label('total_quantity'),
        func.sum(PurchaseOrderItem.line_total).label('total_value')
    ).join(PurchaseOrderItem, Material.id == PurchaseOrderItem.material_id
    ).join(PurchaseOrder, PurchaseOrderItem.purchase_order_id == PurchaseOrder.id
    ).filter(PurchaseOrder.status.in_(['approved', 'received']))
    
    if start_date:
        purchase_by_material = purchase_by_material.filter(PurchaseOrder.order_date >= start_date)
    purchase_by_material = purchase_by_material.filter(PurchaseOrder.order_date <= end_date
    ).group_by(Material.id, Material.code, Material.name).all()
    
    return jsonify({
        'purchase_analysis': {
            'by_supplier': [{
                'id': s.id,
                'code': s.code,
                'name': s.name,
                'total_purchases': float(s.total_purchases or 0)
            } for s in purchase_by_supplier],
            'by_material': [{
                'id': m.id,
                'code': m.code,
                'name': m.name,
                'total_quantity': float(m.total_quantity or 0),
                'total_value': float(m.total_value or 0)
            } for m in purchase_by_material]
        }
    })
