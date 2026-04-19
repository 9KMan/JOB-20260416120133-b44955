from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import GoodsReceipt, GoodsReceiptItem, PurchaseOrder, Stock, Material
from datetime import datetime, date
import uuid

goods_receiving_bp = Blueprint('goods_receiving', __name__)

def generate_gr_number():
    return f"GR-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

@goods_receiving_bp.route('/goods-receipts', methods=['GET'])
@login_required
def list_goods_receipts():
    status = request.args.get('status')
    supplier_id = request.args.get('supplier_id')
    
    query = GoodsReceipt.query
    if status:
        query = query.filter_by(status=status)
    if supplier_id:
        query = query.filter_by(supplier_id=supplier_id)
    
    receipts = query.order_by(GoodsReceipt.created_at.desc()).all()
    return jsonify({'goods_receipts': [gr.to_dict() for gr in receipts]})

@goods_receiving_bp.route('/goods-receipts/<int:gr_id>', methods=['GET'])
@login_required
def get_goods_receipt(gr_id):
    gr = GoodsReceipt.query.get_or_404(gr_id)
    return jsonify({'goods_receipt': gr.to_dict()})

@goods_receiving_bp.route('/goods-receipts', methods=['POST'])
@login_required
def create_goods_receipt():
    data = request.get_json()
    
    gr = GoodsReceipt(
        gr_number=generate_gr_number(),
        purchase_order_id=data.get('purchase_order_id'),
        supplier_id=data.get('supplier_id'),
        warehouse_id=data.get('warehouse_id'),
        receipt_date=data.get('receipt_date', date.today()),
        notes=data.get('notes'),
        status='pending'
    )
    
    db.session.add(gr)
    db.session.flush()
    
    items = data.get('items', [])
    for item_data in items:
        po_item = None
        if data.get('purchase_order_id'):
            po_item = PurchaseOrderItem.query.filter_by(
                purchase_order_id=data['purchase_order_id'],
                material_id=item_data.get('material_id')
            ).first()
        
        item = GoodsReceiptItem(
            goods_receipt_id=gr.id,
            material_id=item_data.get('material_id'),
            quantity=item_data.get('quantity'),
            accepted_quantity=item_data.get('quantity', 0),
            unit_cost=item_data.get('unit_cost', po_item.unit_price if po_item else 0)
        )
        db.session.add(item)
    
    db.session.commit()
    
    return jsonify({'message': 'Goods receipt created', 'goods_receipt': gr.to_dict()}), 201

@goods_receiving_bp.route('/goods-receipts/<int:gr_id>', methods=['PUT'])
@login_required
def update_goods_receipt(gr_id):
    gr = GoodsReceipt.query.get_or_404(gr_id)
    data = request.get_json()
    
    if gr.status == 'completed':
        return jsonify({'error': 'Cannot update completed receipt'}), 400
    
    gr.notes = data.get('notes', gr.notes)
    
    if 'items' in data:
        GoodsReceiptItem.query.filter_by(goods_receipt_id=gr.id).delete()
        for item_data in data['items']:
            item = GoodsReceiptItem(
                goods_receipt_id=gr.id,
                material_id=item_data.get('material_id'),
                quantity=item_data.get('quantity'),
                accepted_quantity=item_data.get('accepted_quantity', item_data.get('quantity', 0)),
                rejected_quantity=item_data.get('rejected_quantity', 0),
                unit_cost=item_data.get('unit_cost', 0),
                quality_status=item_data.get('quality_status', 'pending')
            )
            db.session.add(item)
    
    db.session.commit()
    return jsonify({'message': 'Goods receipt updated', 'goods_receipt': gr.to_dict()})

@goods_receiving_bp.route('/goods-receipts/<int:gr_id>/quality-check', methods=['PUT'])
@login_required
def quality_check(gr_id):
    gr = GoodsReceipt.query.get_or_404(gr_id)
    data = request.get_json()
    
    if gr.status == 'completed':
        return jsonify({'error': 'Receipt already completed'}), 400
    
    for item_data in data.get('items', []):
        item = GoodsReceiptItem.query.get(item_data.get('id'))
        if item:
            item.accepted_quantity = item_data.get('accepted_quantity', item.accepted_quantity)
            item.rejected_quantity = item_data.get('rejected_quantity', item.rejected_quantity)
            item.quality_status = item_data.get('quality_status', item.quality_status)
    
    gr.status = 'quality_check'
    db.session.commit()
    
    return jsonify({'message': 'Quality check updated', 'goods_receipt': gr.to_dict()})

@goods_receiving_bp.route('/goods-receipts/<int:gr_id>/complete', methods=['PUT'])
@login_required
def complete_receipt(gr_id):
    gr = GoodsReceipt.query.get_or_404(gr_id)
    data = request.get_json() or {}
    
    if gr.status == 'completed':
        return jsonify({'error': 'Receipt already completed'}), 400
    
    warehouse_id = data.get('warehouse_id', gr.warehouse_id)
    
    for item in gr.items:
        if item.quality_status == 'passed' or item.quality_status == 'pending':
            accepted = item.accepted_quantity if item.accepted_quantity > 0 else item.quantity
            
            stock = Stock.query.filter_by(
                material_id=item.material_id,
                warehouse_id=warehouse_id
            ).first()
            
            if stock:
                new_quantity = stock.quantity + accepted
                total_cost = (stock.quantity * stock.unit_cost) + (accepted * item.unit_cost)
                stock.quantity = new_quantity
                stock.unit_cost = total_cost / new_quantity if new_quantity > 0 else 0
            else:
                stock = Stock(
                    material_id=item.material_id,
                    warehouse_id=warehouse_id,
                    quantity=accepted,
                    unit_cost=item.unit_cost
                )
                db.session.add(stock)
    
    if gr.purchase_order_id:
        po = PurchaseOrder.query.get(gr.purchase_order_id)
        if po and po.status == 'approved':
            po.status = 'received'
    
    gr.status = 'completed'
    db.session.commit()
    
    return jsonify({'message': 'Goods receipt completed', 'goods_receipt': gr.to_dict()})

@goods_receiving_bp.route('/goods-receipts/<int:gr_id>', methods=['DELETE'])
@login_required
def delete_goods_receipt(gr_id):
    gr = GoodsReceipt.query.get_or_404(gr_id)
    if gr.status == 'completed':
        return jsonify({'error': 'Cannot delete completed receipt'}), 400
    db.session.delete(gr)
    db.session.commit()
    return jsonify({'message': 'Goods receipt deleted'})

# Warehouse Management
from app.models.models import Warehouse

@goods_receiving_bp.route('/warehouses', methods=['GET'])
@login_required
def list_warehouses():
    warehouses = Warehouse.query.all()
    return jsonify({'warehouses': [w.to_dict() for w in warehouses]})

@goods_receiving_bp.route('/warehouses/<int:warehouse_id>', methods=['GET'])
@login_required
def get_warehouse(warehouse_id):
    warehouse = Warehouse.query.get_or_404(warehouse_id)
    return jsonify({'warehouse': warehouse.to_dict()})

@goods_receiving_bp.route('/warehouses', methods=['POST'])
@login_required
def create_warehouse():
    data = request.get_json()
    
    warehouse = Warehouse(
        code=data.get('code'),
        name=data.get('name'),
        address=data.get('address'),
        city=data.get('city'),
        country=data.get('country')
    )
    
    db.session.add(warehouse)
    db.session.commit()
    
    return jsonify({'message': 'Warehouse created', 'warehouse': warehouse.to_dict()}), 201

@goods_receiving_bp.route('/warehouses/<int:warehouse_id>', methods=['PUT'])
@login_required
def update_warehouse(warehouse_id):
    warehouse = Warehouse.query.get_or_404(warehouse_id)
    data = request.get_json()
    
    warehouse.code = data.get('code', warehouse.code)
    warehouse.name = data.get('name', warehouse.name)
    warehouse.address = data.get('address', warehouse.address)
    warehouse.city = data.get('city', warehouse.city)
    warehouse.country = data.get('country', warehouse.country)
    warehouse.is_active = data.get('is_active', warehouse.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Warehouse updated', 'warehouse': warehouse.to_dict()})

@goods_receiving_bp.route('/warehouses/<int:warehouse_id>', methods=['DELETE'])
@login_required
def delete_warehouse(warehouse_id):
    warehouse = Warehouse.query.get_or_404(warehouse_id)
    db.session.delete(warehouse)
    db.session.commit()
    return jsonify({'message': 'Warehouse deleted'})

# Stock Management
@goods_receiving_bp.route('/stock', methods=['GET'])
@login_required
def list_stock():
    warehouse_id = request.args.get('warehouse_id')
    material_id = request.args.get('material_id')
    
    query = Stock.query
    if warehouse_id:
        query = query.filter_by(warehouse_id=warehouse_id)
    if material_id:
        query = query.filter_by(material_id=material_id)
    
    stocks = query.all()
    return jsonify({'stocks': [s.to_dict() for s in stocks]})

@goods_receiving_bp.route('/stock/<int:stock_id>', methods=['GET'])
@login_required
def get_stock(stock_id):
    stock = Stock.query.get_or_404(stock_id)
    return jsonify({'stock': stock.to_dict()})

@goods_receiving_bp.route('/stock/adjust', methods=['POST'])
@login_required
def adjust_stock():
    data = request.get_json()
    
    stock = Stock.query.filter_by(
        material_id=data.get('material_id'),
        warehouse_id=data.get('warehouse_id')
    ).first()
    
    if stock:
        stock.quantity = data.get('quantity', stock.quantity)
        stock.unit_cost = data.get('unit_cost', stock.unit_cost)
    else:
        stock = Stock(
            material_id=data.get('material_id'),
            warehouse_id=data.get('warehouse_id'),
            quantity=data.get('quantity', 0),
            unit_cost=data.get('unit_cost', 0)
        )
        db.session.add(stock)
    
    db.session.commit()
    return jsonify({'message': 'Stock adjusted', 'stock': stock.to_dict()})
