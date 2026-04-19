from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import Product, BillOfMaterials, BOMItem, ProductionOrder, ProductionOrderItem, Stock
from datetime import datetime, date
import uuid

production_bp = Blueprint('production', __name__)

def generate_production_order_number():
    return f"PROD-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

# Product Master
@production_bp.route('/products', methods=['GET'])
@login_required
def list_products():
    products = Product.query.all()
    return jsonify({'products': [p.to_dict() for p in products]})

@production_bp.route('/products/<int:product_id>', methods=['GET'])
@login_required
def get_product(product_id):
    product = Product.query.get_or_404(product_id)
    return jsonify({'product': product.to_dict()})

@production_bp.route('/products', methods=['POST'])
@login_required
def create_product():
    data = request.get_json()
    
    product = Product(
        code=data.get('code'),
        name=data.get('name'),
        description=data.get('description'),
        unit=data.get('unit', 'EA'),
        unit_price=data.get('unit_price', 0)
    )
    
    db.session.add(product)
    db.session.commit()
    
    return jsonify({'message': 'Product created', 'product': product.to_dict()}), 201

@production_bp.route('/products/<int:product_id>', methods=['PUT'])
@login_required
def update_product(product_id):
    product = Product.query.get_or_404(product_id)
    data = request.get_json()
    
    product.code = data.get('code', product.code)
    product.name = data.get('name', product.name)
    product.description = data.get('description', product.description)
    product.unit = data.get('unit', product.unit)
    product.unit_price = data.get('unit_price', product.unit_price)
    product.is_active = data.get('is_active', product.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Product updated', 'product': product.to_dict()})

@production_bp.route('/products/<int:product_id>', methods=['DELETE'])
@login_required
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    return jsonify({'message': 'Product deleted'})

# Bill of Materials
@production_bp.route('/bom', methods=['GET'])
@login_required
def list_bom():
    product_id = request.args.get('product_id')
    
    query = BillOfMaterials.query.filter_by(is_active=True)
    if product_id:
        query = query.filter_by(product_id=product_id)
    
    boms = query.all()
    return jsonify({'bill_of_materials': [b.to_dict() for b in boms]})

@production_bp.route('/bom/<int:bom_id>', methods=['GET'])
@login_required
def get_bom(bom_id):
    bom = BillOfMaterials.query.get_or_404(bom_id)
    return jsonify({'bill_of_materials': bom.to_dict()})

@production_bp.route('/bom', methods=['POST'])
@login_required
def create_bom():
    data = request.get_json()
    
    existing = BillOfMaterials.query.filter_by(
        product_id=data.get('product_id'),
        version=data.get('version', '1.0')
    ).first()
    
    if existing:
        return jsonify({'error': 'BOM version already exists for this product'}), 400
    
    bom = BillOfMaterials(
        product_id=data.get('product_id'),
        version=data.get('version', '1.0')
    )
    
    db.session.add(bom)
    db.session.flush()
    
    items = data.get('items', [])
    for item_data in items:
        item = BOMItem(
            bom_id=bom.id,
            component_id=item_data.get('component_id'),
            quantity=item_data.get('quantity'),
            is_optional=item_data.get('is_optional', False)
        )
        db.session.add(item)
    
    db.session.commit()
    
    return jsonify({'message': 'BOM created', 'bill_of_materials': bom.to_dict()}), 201

@production_bp.route('/bom/<int:bom_id>', methods=['PUT'])
@login_required
def update_bom(bom_id):
    bom = BillOfMaterials.query.get_or_404(bom_id)
    data = request.get_json()
    
    bom.version = data.get('version', bom.version)
    bom.is_active = data.get('is_active', bom.is_active)
    
    if 'items' in data:
        BOMItem.query.filter_by(bom_id=bom.id).delete()
        for item_data in data['items']:
            item = BOMItem(
                bom_id=bom.id,
                component_id=item_data.get('component_id'),
                quantity=item_data.get('quantity'),
                is_optional=item_data.get('is_optional', False)
            )
            db.session.add(item)
    
    db.session.commit()
    return jsonify({'message': 'BOM updated', 'bill_of_materials': bom.to_dict()})

@production_bp.route('/bom/<int:bom_id>', methods=['DELETE'])
@login_required
def delete_bom(bom_id):
    bom = BillOfMaterials.query.get_or_404(bom_id)
    bom.is_active = False
    db.session.commit()
    return jsonify({'message': 'BOM deactivated'})

# BOM Explosion
@production_bp.route('/bom/<int:bom_id>/explode', methods=['GET'])
@login_required
def explode_bom(bom_id):
    bom = BillOfMaterials.query.get_or_404(bom_id)
    quantity = float(request.args.get('quantity', 1))
    
    exploded = []
    for item in bom.items:
        exploded.append({
            'material_id': item.component_id,
            'material': item.component.to_dict(),
            'quantity_required': float(item.quantity) * quantity,
            'is_optional': item.is_optional
        })
    
    return jsonify({
        'bom': bom.to_dict(),
        'exploded_materials': exploded,
        'production_quantity': quantity
    })

# Production Orders
@production_bp.route('/production-orders', methods=['GET'])
@login_required
def list_production_orders():
    status = request.args.get('status')
    product_id = request.args.get('product_id')
    
    query = ProductionOrder.query
    if status:
        query = query.filter_by(status=status)
    if product_id:
        query = query.filter_by(product_id=product_id)
    
    orders = query.order_by(ProductionOrder.created_at.desc()).all()
    return jsonify({'production_orders': [po.to_dict() for po in orders]})

@production_bp.route('/production-orders/<int:po_id>', methods=['GET'])
@login_required
def get_production_order(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    return jsonify({'production_order': po.to_dict()})

@production_bp.route('/production-orders', methods=['POST'])
@login_required
def create_production_order():
    data = request.get_json()
    
    po = ProductionOrder(
        production_order_number=generate_production_order_number(),
        product_id=data.get('product_id'),
        warehouse_id=data.get('warehouse_id'),
        quantity=data.get('quantity'),
        planned_start_date=data.get('planned_start_date'),
        planned_end_date=data.get('planned_end_date'),
        notes=data.get('notes'),
        status='planned'
    )
    
    db.session.add(po)
    db.session.flush()
    
    bom = BillOfMaterials.query.filter_by(product_id=data.get('product_id'), is_active=True).first()
    if bom:
        for item in bom.items:
            prod_item = ProductionOrderItem(
                production_order_id=po.id,
                material_id=item.component_id,
                quantity_required=float(item.quantity) * float(po.quantity),
                quantity_issued=0,
                warehouse_id=data.get('warehouse_id')
            )
            db.session.add(prod_item)
    
    db.session.commit()
    
    return jsonify({'message': 'Production order created', 'production_order': po.to_dict()}), 201

@production_bp.route('/production-orders/<int:po_id>', methods=['PUT'])
@login_required
def update_production_order(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    data = request.get_json()
    
    if po.status not in ['planned']:
        return jsonify({'error': 'Cannot update order in current status'}), 400
    
    po.product_id = data.get('product_id', po.product_id)
    po.warehouse_id = data.get('warehouse_id', po.warehouse_id)
    po.quantity = data.get('quantity', po.quantity)
    po.planned_start_date = data.get('planned_start_date', po.planned_start_date)
    po.planned_end_date = data.get('planned_end_date', po.planned_end_date)
    po.notes = data.get('notes', po.notes)
    
    db.session.commit()
    return jsonify({'message': 'Production order updated', 'production_order': po.to_dict()})

@production_bp.route('/production-orders/<int:po_id>/status', methods=['PUT'])
@login_required
def update_production_status(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    data = request.get_json()
    new_status = data.get('status')
    
    valid_transitions = {
        'planned': ['in_progress'],
        'in_progress': ['completed', 'planned'],
        'completed': [],
        'cancelled': []
    }
    
    if new_status not in valid_transitions.get(po.status, []):
        return jsonify({'error': f'Cannot transition from {po.status} to {new_status}'}), 400
    
    if new_status == 'in_progress' and not po.actual_start_date:
        po.actual_start_date = date.today()
    elif new_status == 'completed':
        po.actual_end_date = date.today()
    
    po.status = new_status
    db.session.commit()
    
    return jsonify({'message': f'Status updated to {new_status}', 'production_order': po.to_dict()})

@production_bp.route('/production-orders/<int:po_id>/issue-materials', methods=['POST'])
@login_required
def issue_materials(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    data = request.get_json()
    
    if po.status != 'in_progress':
        return jsonify({'error': 'Production order must be in progress'}), 400
    
    items_issued = []
    for item_data in data.get('items', []):
        item = ProductionOrderItem.query.get(item_data.get('id'))
        if item:
            qty_to_issue = item_data.get('quantity', item.quantity_required - item.quantity_issued)
            
            stock = Stock.query.filter_by(
                material_id=item.material_id,
                warehouse_id=item.warehouse_id
            ).first()
            
            if not stock or stock.quantity < qty_to_issue:
                return jsonify({'error': f'Insufficient stock for material {item.material_id}'}), 400
            
            stock.quantity = stock.quantity - qty_to_issue
            item.quantity_issued = item.quantity_issued + qty_to_issue
            items_issued.append(item.to_dict())
    
    db.session.commit()
    
    return jsonify({'message': 'Materials issued', 'items': items_issued})

@production_bp.route('/production-orders/<int:po_id>/complete', methods=['POST'])
@login_required
def complete_production(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    data = request.get_json() or {}
    
    if po.status != 'in_progress':
        return jsonify({'error': 'Production order must be in progress'}), 400
    
    warehouse_id = data.get('warehouse_id', po.warehouse_id)
    
    for item in po.items:
        if item.quantity_issued < item.quantity_required:
            return jsonify({'error': 'Not all materials have been issued'}), 400
    
    stock = Stock.query.filter_by(
        product_id=po.product_id,
        warehouse_id=warehouse_id
    ).first()
    
    if stock:
        stock.quantity = stock.quantity + po.quantity
    else:
        stock = Stock(
            product_id=po.product_id,
            warehouse_id=warehouse_id,
            quantity=po.quantity,
            unit_cost=data.get('unit_cost', 0)
        )
        db.session.add(stock)
    
    po.status = 'completed'
    po.actual_end_date = date.today()
    db.session.commit()
    
    return jsonify({'message': 'Production completed', 'production_order': po.to_dict()})

@production_bp.route('/production-orders/<int:po_id>', methods=['DELETE'])
@login_required
def delete_production_order(po_id):
    po = ProductionOrder.query.get_or_404(po_id)
    if po.status != 'planned':
        return jsonify({'error': 'Only planned orders can be deleted'}), 400
    db.session.delete(po)
    db.session.commit()
    return jsonify({'message': 'Production order deleted'})
