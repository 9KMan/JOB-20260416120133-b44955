from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import Supplier, Material, PurchaseOrder, PurchaseOrderItem
from datetime import datetime, date
import uuid

procurement_bp = Blueprint('procurement', __name__)

def generate_po_number():
    return f"PO-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

# Supplier CRUD
@procurement_bp.route('/suppliers', methods=['GET'])
@login_required
def list_suppliers():
    suppliers = Supplier.query.all()
    return jsonify({'suppliers': [s.to_dict() for s in suppliers]})

@procurement_bp.route('/suppliers/<int:supplier_id>', methods=['GET'])
@login_required
def get_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    return jsonify({'supplier': supplier.to_dict()})

@procurement_bp.route('/suppliers', methods=['POST'])
@login_required
def create_supplier():
    data = request.get_json()
    
    supplier = Supplier(
        code=data.get('code'),
        name=data.get('name'),
        contact_person=data.get('contact_person'),
        email=data.get('email'),
        phone=data.get('phone'),
        address=data.get('address'),
        city=data.get('city'),
        country=data.get('country')
    )
    
    db.session.add(supplier)
    db.session.commit()
    
    return jsonify({'message': 'Supplier created', 'supplier': supplier.to_dict()}), 201

@procurement_bp.route('/suppliers/<int:supplier_id>', methods=['PUT'])
@login_required
def update_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    data = request.get_json()
    
    supplier.code = data.get('code', supplier.code)
    supplier.name = data.get('name', supplier.name)
    supplier.contact_person = data.get('contact_person', supplier.contact_person)
    supplier.email = data.get('email', supplier.email)
    supplier.phone = data.get('phone', supplier.phone)
    supplier.address = data.get('address', supplier.address)
    supplier.city = data.get('city', supplier.city)
    supplier.country = data.get('country', supplier.country)
    supplier.is_active = data.get('is_active', supplier.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Supplier updated', 'supplier': supplier.to_dict()})

@procurement_bp.route('/suppliers/<int:supplier_id>', methods=['DELETE'])
@login_required
def delete_supplier(supplier_id):
    supplier = Supplier.query.get_or_404(supplier_id)
    db.session.delete(supplier)
    db.session.commit()
    return jsonify({'message': 'Supplier deleted'})

# Material Master
@procurement_bp.route('/materials', methods=['GET'])
@login_required
def list_materials():
    materials = Material.query.all()
    return jsonify({'materials': [m.to_dict() for m in materials]})

@procurement_bp.route('/materials/<int:material_id>', methods=['GET'])
@login_required
def get_material(material_id):
    material = Material.query.get_or_404(material_id)
    return jsonify({'material': material.to_dict()})

@procurement_bp.route('/materials', methods=['POST'])
@login_required
def create_material():
    data = request.get_json()
    
    material = Material(
        code=data.get('code'),
        name=data.get('name'),
        description=data.get('description'),
        unit=data.get('unit', 'EA'),
        unit_price=data.get('unit_price', 0),
        material_type=data.get('material_type'),
        preferred_supplier_id=data.get('preferred_supplier_id')
    )
    
    db.session.add(material)
    db.session.commit()
    
    return jsonify({'message': 'Material created', 'material': material.to_dict()}), 201

@procurement_bp.route('/materials/<int:material_id>', methods=['PUT'])
@login_required
def update_material(material_id):
    material = Material.query.get_or_404(material_id)
    data = request.get_json()
    
    material.code = data.get('code', material.code)
    material.name = data.get('name', material.name)
    material.description = data.get('description', material.description)
    material.unit = data.get('unit', material.unit)
    material.unit_price = data.get('unit_price', material.unit_price)
    material.material_type = data.get('material_type', material.material_type)
    material.preferred_supplier_id = data.get('preferred_supplier_id', material.preferred_supplier_id)
    material.is_active = data.get('is_active', material.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Material updated', 'material': material.to_dict()})

@procurement_bp.route('/materials/<int:material_id>', methods=['DELETE'])
@login_required
def delete_material(material_id):
    material = Material.query.get_or_404(material_id)
    db.session.delete(material)
    db.session.commit()
    return jsonify({'message': 'Material deleted'})

# Purchase Orders
@procurement_bp.route('/purchase-orders', methods=['GET'])
@login_required
def list_purchase_orders():
    status = request.args.get('status')
    supplier_id = request.args.get('supplier_id')
    
    query = PurchaseOrder.query
    if status:
        query = query.filter_by(status=status)
    if supplier_id:
        query = query.filter_by(supplier_id=supplier_id)
    
    orders = query.order_by(PurchaseOrder.created_at.desc()).all()
    return jsonify({'purchase_orders': [po.to_dict() for po in orders]})

@procurement_bp.route('/purchase-orders/<int:po_id>', methods=['GET'])
@login_required
def get_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    return jsonify({'purchase_order': po.to_dict()})

@procurement_bp.route('/purchase-orders', methods=['POST'])
@login_required
def create_purchase_order():
    data = request.get_json()
    
    po = PurchaseOrder(
        po_number=generate_po_number(),
        supplier_id=data.get('supplier_id'),
        order_date=data.get('order_date', date.today()),
        delivery_date=data.get('delivery_date'),
        notes=data.get('notes'),
        status='draft'
    )
    
    db.session.add(po)
    db.session.flush()
    
    items = data.get('items', [])
    for item_data in items:
        item = PurchaseOrderItem(
            purchase_order_id=po.id,
            material_id=item_data.get('material_id'),
            quantity=item_data.get('quantity'),
            unit_price=item_data.get('unit_price')
        )
        item.calculate_line_total()
        db.session.add(item)
    
    po.calculate_totals()
    db.session.commit()
    
    return jsonify({'message': 'Purchase order created', 'purchase_order': po.to_dict()}), 201

@procurement_bp.route('/purchase-orders/<int:po_id>', methods=['PUT'])
@login_required
def update_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    data = request.get_json()
    
    if po.status not in ['draft']:
        return jsonify({'error': 'Cannot update order in current status'}), 400
    
    po.supplier_id = data.get('supplier_id', po.supplier_id)
    po.order_date = data.get('order_date', po.order_date)
    po.delivery_date = data.get('delivery_date', po.delivery_date)
    po.notes = data.get('notes', po.notes)
    
    if 'items' in data:
        PurchaseOrderItem.query.filter_by(purchase_order_id=po.id).delete()
        for item_data in data['items']:
            item = PurchaseOrderItem(
                purchase_order_id=po.id,
                material_id=item_data.get('material_id'),
                quantity=item_data.get('quantity'),
                unit_price=item_data.get('unit_price')
            )
            item.calculate_line_total()
            db.session.add(item)
        po.calculate_totals()
    
    db.session.commit()
    return jsonify({'message': 'Purchase order updated', 'purchase_order': po.to_dict()})

@procurement_bp.route('/purchase-orders/<int:po_id>/status', methods=['PUT'])
@login_required
def update_po_status(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    data = request.get_json()
    new_status = data.get('status')
    
    valid_transitions = {
        'draft': ['submitted'],
        'submitted': ['approved', 'draft'],
        'approved': ['received', 'submitted'],
        'received': []
    }
    
    if new_status not in valid_transitions.get(po.status, []):
        return jsonify({'error': f'Cannot transition from {po.status} to {new_status}'}), 400
    
    po.status = new_status
    db.session.commit()
    
    return jsonify({'message': f'Status updated to {new_status}', 'purchase_order': po.to_dict()})

@procurement_bp.route('/purchase-orders/<int:po_id>', methods=['DELETE'])
@login_required
def delete_purchase_order(po_id):
    po = PurchaseOrder.query.get_or_404(po_id)
    if po.status != 'draft':
        return jsonify({'error': 'Only draft orders can be deleted'}), 400
    db.session.delete(po)
    db.session.commit()
    return jsonify({'message': 'Purchase order deleted'})
