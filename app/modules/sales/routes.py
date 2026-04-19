from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import Customer, SalesOrder, SalesOrderItem, Stock, Invoice, Product
from datetime import datetime, date
import uuid

sales_bp = Blueprint('sales', __name__)

def generate_order_number():
    return f"SO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

def generate_invoice_number():
    return f"INV-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

# Customer CRUD
@sales_bp.route('/customers', methods=['GET'])
@login_required
def list_customers():
    customers = Customer.query.all()
    return jsonify({'customers': [c.to_dict() for c in customers]})

@sales_bp.route('/customers/<int:customer_id>', methods=['GET'])
@login_required
def get_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    return jsonify({'customer': customer.to_dict()})

@sales_bp.route('/customers', methods=['POST'])
@login_required
def create_customer():
    data = request.get_json()
    
    customer = Customer(
        code=data.get('code'),
        name=data.get('name'),
        contact_person=data.get('contact_person'),
        email=data.get('email'),
        phone=data.get('phone'),
        address=data.get('address'),
        city=data.get('city'),
        country=data.get('country'),
        credit_limit=data.get('credit_limit', 0)
    )
    
    db.session.add(customer)
    db.session.commit()
    
    return jsonify({'message': 'Customer created', 'customer': customer.to_dict()}), 201

@sales_bp.route('/customers/<int:customer_id>', methods=['PUT'])
@login_required
def update_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    data = request.get_json()
    
    customer.code = data.get('code', customer.code)
    customer.name = data.get('name', customer.name)
    customer.contact_person = data.get('contact_person', customer.contact_person)
    customer.email = data.get('email', customer.email)
    customer.phone = data.get('phone', customer.phone)
    customer.address = data.get('address', customer.address)
    customer.city = data.get('city', customer.city)
    customer.country = data.get('country', customer.country)
    customer.credit_limit = data.get('credit_limit', customer.credit_limit)
    customer.is_active = data.get('is_active', customer.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Customer updated', 'customer': customer.to_dict()})

@sales_bp.route('/customers/<int:customer_id>', methods=['DELETE'])
@login_required
def delete_customer(customer_id):
    customer = Customer.query.get_or_404(customer_id)
    db.session.delete(customer)
    db.session.commit()
    return jsonify({'message': 'Customer deleted'})

# Sales Orders
@sales_bp.route('/sales-orders', methods=['GET'])
@login_required
def list_sales_orders():
    status = request.args.get('status')
    customer_id = request.args.get('customer_id')
    
    query = SalesOrder.query
    if status:
        query = query.filter_by(status=status)
    if customer_id:
        query = query.filter_by(customer_id=customer_id)
    
    orders = query.order_by(SalesOrder.created_at.desc()).all()
    return jsonify({'sales_orders': [so.to_dict() for so in orders]})

@sales_bp.route('/sales-orders/<int:so_id>', methods=['GET'])
@login_required
def get_sales_order(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    return jsonify({'sales_order': so.to_dict()})

@sales_bp.route('/sales-orders', methods=['POST'])
@login_required
def create_sales_order():
    data = request.get_json()
    
    customer = Customer.query.get(data.get('customer_id'))
    if not customer:
        return jsonify({'error': 'Customer not found'}), 400
    
    total_amount = 0
    items_data = data.get('items', [])
    
    for item_data in items_data:
        product = Product.query.get(item_data.get('product_id'))
        if product:
            qty = item_data.get('quantity', 0)
            unit_price = item_data.get('unit_price', float(product.unit_price))
            total_amount += qty * unit_price
    
    subtotal = total_amount
    tax_amount = subtotal * 0.10
    new_total = subtotal + tax_amount
    
    available_credit = float(customer.credit_limit) - float(customer.current_credit)
    if new_total > available_credit:
        return jsonify({'error': 'Order exceeds available credit limit'}), 400
    
    for item_data in items_data:
        stock = Stock.query.filter_by(
            product_id=item_data.get('product_id'),
            warehouse_id=data.get('warehouse_id')
        ).first()
        
        if not stock or stock.quantity < item_data.get('quantity', 0):
            return jsonify({'error': f'Insufficient stock for product {item_data.get("product_id")}'}), 400
    
    so = SalesOrder(
        order_number=generate_order_number(),
        customer_id=data.get('customer_id'),
        warehouse_id=data.get('warehouse_id'),
        order_date=data.get('order_date', date.today()),
        delivery_date=data.get('delivery_date'),
        notes=data.get('notes'),
        status='draft'
    )
    
    db.session.add(so)
    db.session.flush()
    
    for item_data in items_data:
        product = Product.query.get(item_data.get('product_id'))
        item = SalesOrderItem(
            sales_order_id=so.id,
            product_id=item_data.get('product_id'),
            quantity=item_data.get('quantity'),
            unit_price=item_data.get('unit_price', float(product.unit_price) if product else 0)
        )
        item.calculate_line_total()
        db.session.add(item)
    
    so.calculate_totals()
    db.session.commit()
    
    return jsonify({'message': 'Sales order created', 'sales_order': so.to_dict()}), 201

@sales_bp.route('/sales-orders/<int:so_id>', methods=['PUT'])
@login_required
def update_sales_order(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    data = request.get_json()
    
    if so.status not in ['draft']:
        return jsonify({'error': 'Cannot update order in current status'}), 400
    
    so.customer_id = data.get('customer_id', so.customer_id)
    so.warehouse_id = data.get('warehouse_id', so.warehouse_id)
    so.order_date = data.get('order_date', so.order_date)
    so.delivery_date = data.get('delivery_date', so.delivery_date)
    so.notes = data.get('notes', so.notes)
    
    if 'items' in data:
        SalesOrderItem.query.filter_by(sales_order_id=so.id).delete()
        for item_data in data['items']:
            product = Product.query.get(item_data.get('product_id'))
            item = SalesOrderItem(
                sales_order_id=so.id,
                product_id=item_data.get('product_id'),
                quantity=item_data.get('quantity'),
                unit_price=item_data.get('unit_price', float(product.unit_price) if product else 0)
            )
            item.calculate_line_total()
            db.session.add(item)
        so.calculate_totals()
    
    db.session.commit()
    return jsonify({'message': 'Sales order updated', 'sales_order': so.to_dict()})

@sales_bp.route('/sales-orders/<int:so_id>/status', methods=['PUT'])
@login_required
def update_sales_status(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    data = request.get_json()
    new_status = data.get('status')
    
    valid_transitions = {
        'draft': ['confirmed', 'cancelled'],
        'confirmed': ['shipped', 'cancelled'],
        'shipped': ['invoiced'],
        'invoiced': [],
        'cancelled': []
    }
    
    if new_status not in valid_transitions.get(so.status, []):
        return jsonify({'error': f'Cannot transition from {so.status} to {new_status}'}), 400
    
    if new_status == 'shipped':
        for item in so.items:
            stock = Stock.query.filter_by(
                product_id=item.product_id,
                warehouse_id=so.warehouse_id
            ).first()
            if stock:
                stock.quantity = stock.quantity - item.quantity
    
    if new_status == 'cancelled' and so.status == 'confirmed':
        for item in so.items:
            stock = Stock.query.filter_by(
                product_id=item.product_id,
                warehouse_id=so.warehouse_id
            ).first()
            if stock:
                stock.quantity = stock.quantity + item.quantity
    
    so.status = new_status
    db.session.commit()
    
    return jsonify({'message': f'Status updated to {new_status}', 'sales_order': so.to_dict()})

@sales_bp.route('/sales-orders/<int:so_id>/ship', methods=['POST'])
@login_required
def ship_order(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    
    if so.status != 'confirmed':
        return jsonify({'error': 'Order must be confirmed before shipping'}), 400
    
    for item in so.items:
        stock = Stock.query.filter_by(
            product_id=item.product_id,
            warehouse_id=so.warehouse_id
        ).first()
        
        if not stock or stock.quantity < item.quantity:
            return jsonify({'error': f'Insufficient stock for product {item.product_id}'}), 400
        
        stock.quantity = stock.quantity - item.quantity
    
    so.status = 'shipped'
    db.session.commit()
    
    return jsonify({'message': 'Order shipped', 'sales_order': so.to_dict()})

@sales_bp.route('/sales-orders/<int:so_id>/invoice', methods=['POST'])
@login_required
def create_invoice_from_order(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    
    if so.status != 'shipped':
        return jsonify({'error': 'Order must be shipped before invoicing'}), 400
    
    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        sales_order_id=so.id,
        customer_id=so.customer_id,
        invoice_date=date.today(),
        due_date=date.today() + datetime.timedelta(days=30),
        subtotal=so.subtotal,
        tax_amount=so.tax_amount,
        total_amount=so.total_amount,
        status='issued'
    )
    
    db.session.add(invoice)
    
    customer = Customer.query.get(so.customer_id)
    customer.current_credit = customer.current_credit + so.total_amount
    
    so.status = 'invoiced'
    db.session.commit()
    
    return jsonify({'message': 'Invoice created', 'invoice': invoice.to_dict()}), 201

@sales_bp.route('/sales-orders/<int:so_id>', methods=['DELETE'])
@login_required
def delete_sales_order(so_id):
    so = SalesOrder.query.get_or_404(so_id)
    if so.status != 'draft':
        return jsonify({'error': 'Only draft orders can be deleted'}), 400
    db.session.delete(so)
    db.session.commit()
    return jsonify({'message': 'Sales order deleted'})
