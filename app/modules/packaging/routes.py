from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import PackagingOrder, PackagingOrderItem, Stock, ProductionOrder
from datetime import datetime, date
import uuid

packaging_bp = Blueprint('packaging', __name__)

def generate_packaging_order_number():
    return f"PKG-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

@packaging_bp.route('/packaging-orders', methods=['GET'])
@login_required
def list_packaging_orders():
    status = request.args.get('status')
    product_id = request.args.get('product_id')
    
    query = PackagingOrder.query
    if status:
        query = query.filter_by(status=status)
    if product_id:
        query = query.filter_by(product_id=product_id)
    
    orders = query.order_by(PackagingOrder.created_at.desc()).all()
    return jsonify({'packaging_orders': [po.to_dict() for po in orders]})

@packaging_bp.route('/packaging-orders/<int:po_id>', methods=['GET'])
@login_required
def get_packaging_order(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    return jsonify({'packaging_order': po.to_dict()})

@packaging_bp.route('/packaging-orders', methods=['POST'])
@login_required
def create_packaging_order():
    data = request.get_json()
    
    po = PackagingOrder(
        packaging_order_number=generate_packaging_order_number(),
        production_order_id=data.get('production_order_id'),
        product_id=data.get('product_id'),
        warehouse_id=data.get('warehouse_id'),
        quantity=data.get('quantity'),
        packaging_date=data.get('packaging_date'),
        notes=data.get('notes'),
        status='pending'
    )
    
    db.session.add(po)
    db.session.flush()
    
    items = data.get('items', [])
    for item_data in items:
        item = PackagingOrderItem(
            packaging_order_id=po.id,
            material_id=item_data.get('material_id'),
            quantity_required=item_data.get('quantity_required'),
            quantity_used=0,
            warehouse_id=data.get('warehouse_id')
        )
        db.session.add(item)
    
    db.session.commit()
    
    return jsonify({'message': 'Packaging order created', 'packaging_order': po.to_dict()}), 201

@packaging_bp.route('/packaging-orders/<int:po_id>', methods=['PUT'])
@login_required
def update_packaging_order(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    data = request.get_json()
    
    if po.status not in ['pending']:
        return jsonify({'error': 'Cannot update order in current status'}), 400
    
    po.product_id = data.get('product_id', po.product_id)
    po.warehouse_id = data.get('warehouse_id', po.warehouse_id)
    po.quantity = data.get('quantity', po.quantity)
    po.packaging_date = data.get('packaging_date', po.packaging_date)
    po.notes = data.get('notes', po.notes)
    
    if 'items' in data:
        PackagingOrderItem.query.filter_by(packaging_order_id=po.id).delete()
        for item_data in data['items']:
            item = PackagingOrderItem(
                packaging_order_id=po.id,
                material_id=item_data.get('material_id'),
                quantity_required=item_data.get('quantity_required'),
                quantity_used=0,
                warehouse_id=data.get('warehouse_id')
            )
            db.session.add(item)
    
    db.session.commit()
    return jsonify({'message': 'Packaging order updated', 'packaging_order': po.to_dict()})

@packaging_bp.route('/packaging-orders/<int:po_id>/status', methods=['PUT'])
@login_required
def update_packaging_status(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    data = request.get_json()
    new_status = data.get('status')
    
    valid_transitions = {
        'pending': ['in_progress'],
        'in_progress': ['completed', 'pending'],
        'completed': []
    }
    
    if new_status not in valid_transitions.get(po.status, []):
        return jsonify({'error': f'Cannot transition from {po.status} to {new_status}'}), 400
    
    po.status = new_status
    db.session.commit()
    
    return jsonify({'message': f'Status updated to {new_status}', 'packaging_order': po.to_dict()})

@packaging_bp.route('/packaging-orders/<int:po_id>/consume-materials', methods=['POST'])
@login_required
def consume_materials(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    data = request.get_json()
    
    if po.status != 'in_progress':
        return jsonify({'error': 'Packaging order must be in progress'}), 400
    
    items_consumed = []
    for item_data in data.get('items', []):
        item = PackagingOrderItem.query.get(item_data.get('id'))
        if item:
            qty_to_consume = item_data.get('quantity', item.quantity_required - item.quantity_used)
            
            stock = Stock.query.filter_by(
                material_id=item.material_id,
                warehouse_id=item.warehouse_id
            ).first()
            
            if not stock or stock.quantity < qty_to_consume:
                return jsonify({'error': f'Insufficient stock for material {item.material_id}'}), 400
            
            stock.quantity = stock.quantity - qty_to_consume
            item.quantity_used = item.quantity_used + qty_to_consume
            items_consumed.append(item.to_dict())
    
    db.session.commit()
    
    return jsonify({'message': 'Materials consumed', 'items': items_consumed})

@packaging_bp.route('/packaging-orders/<int:po_id>/complete', methods=['POST'])
@login_required
def complete_packaging(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    data = request.get_json() or {}
    
    if po.status != 'in_progress':
        return jsonify({'error': 'Packaging order must be in progress'}), 400
    
    for item in po.items:
        if item.quantity_used < item.quantity_required:
            return jsonify({'error': 'Not all packaging materials have been consumed'}), 400
    
    if po.production_order_id:
        prod_order = ProductionOrder.query.get(po.production_order_id)
        if prod_order and prod_order.status != 'completed':
            return jsonify({'error': 'Related production order must be completed first'}), 400
    
    po.status = 'completed'
    po.packaging_date = date.today()
    db.session.commit()
    
    return jsonify({'message': 'Packaging completed', 'packaging_order': po.to_dict()})

@packaging_bp.route('/packaging-orders/<int:po_id>', methods=['DELETE'])
@login_required
def delete_packaging_order(po_id):
    po = PackagingOrder.query.get_or_404(po_id)
    if po.status != 'pending':
        return jsonify({'error': 'Only pending orders can be deleted'}), 400
    db.session.delete(po)
    db.session.commit()
    return jsonify({'message': 'Packaging order deleted'})
