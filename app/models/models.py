from datetime import datetime
from app.models import db

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(128))
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def set_password(self, password):
        from app.models import bcrypt
        self.password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
    
    def check_password(self, password):
        from app.models import bcrypt
        return bcrypt.check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'is_active': self.is_active,
            'is_admin': self.is_admin
        }


class Supplier(db.Model):
    __tablename__ = 'suppliers'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    contact_person = db.Column(db.String(128))
    email = db.Column(db.String(128))
    phone = db.Column(db.String(32))
    address = db.Column(db.Text)
    city = db.Column(db.String(64))
    country = db.Column(db.String(64))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    purchase_orders = db.relationship('PurchaseOrder', backref='supplier', lazy='dynamic')
    materials = db.relationship('Material', backref='preferred_supplier', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'contact_person': self.contact_person,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'country': self.country,
            'is_active': self.is_active
        }


class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    contact_person = db.Column(db.String(128))
    email = db.Column(db.String(128))
    phone = db.Column(db.String(32))
    address = db.Column(db.Text)
    city = db.Column(db.String(64))
    country = db.Column(db.String(64))
    credit_limit = db.Column(db.Numeric(15, 2), default=0)
    current_credit = db.Column(db.Numeric(15, 2), default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    sales_orders = db.relationship('SalesOrder', backref='customer', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'contact_person': self.contact_person,
            'email': self.email,
            'phone': self.phone,
            'address': self.address,
            'city': self.city,
            'country': self.country,
            'credit_limit': float(self.credit_limit) if self.credit_limit else 0,
            'current_credit': float(self.current_credit) if self.current_credit else 0,
            'is_active': self.is_active
        }


class Material(db.Model):
    __tablename__ = 'materials'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    unit = db.Column(db.String(32), default='EA')
    unit_price = db.Column(db.Numeric(15, 2), default=0)
    material_type = db.Column(db.String(32))  # raw_material, component, packaging
    preferred_supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    stock_items = db.relationship('Stock', backref='material', lazy='dynamic')
    bom_items = db.relationship('BOMItem', backref='material', lazy='dynamic', foreign_keys='BOMItem.component_id')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'unit': self.unit,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'material_type': self.material_type,
            'preferred_supplier_id': self.preferred_supplier_id,
            'is_active': self.is_active
        }


class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    description = db.Column(db.Text)
    unit = db.Column(db.String(32), default='EA')
    unit_price = db.Column(db.Numeric(15, 2), default=0)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    bom = db.relationship('BillOfMaterials', backref='product', uselist=False)
    stock_items = db.relationship('Stock', backref='product', lazy='dynamic')
    production_order_items = db.relationship('ProductionOrderItem', backref='product', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'description': self.description,
            'unit': self.unit,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'is_active': self.is_active
        }


class Warehouse(db.Model):
    __tablename__ = 'warehouses'
    
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(32), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    address = db.Column(db.Text)
    city = db.Column(db.String(64))
    country = db.Column(db.String(64))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    stock_items = db.relationship('Stock', backref='warehouse', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'code': self.code,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'country': self.country,
            'is_active': self.is_active
        }


class Stock(db.Model):
    __tablename__ = 'stocks'
    
    id = db.Column(db.Integer, primary_key=True)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), default=0)
    unit_cost = db.Column(db.Numeric(15, 2), default=0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    __table_args__ = (
        db.CheckConstraint('(material_id IS NOT NULL) != (product_id IS NOT NULL)', name='stock_type_check'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'material_id': self.material_id,
            'product_id': self.product_id,
            'warehouse_id': self.warehouse_id,
            'quantity': float(self.quantity) if self.quantity else 0,
            'unit_cost': float(self.unit_cost) if self.unit_cost else 0,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class PurchaseOrder(db.Model):
    __tablename__ = 'purchase_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    po_number = db.Column(db.String(32), unique=True, nullable=False)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    status = db.Column(db.String(32), default='draft')  # draft, submitted, approved, received
    order_date = db.Column(db.Date)
    delivery_date = db.Column(db.Date)
    subtotal = db.Column(db.Numeric(15, 2), default=0)
    tax_amount = db.Column(db.Numeric(15, 2), default=0)
    total_amount = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('PurchaseOrderItem', backref='purchase_order', lazy='dynamic', cascade='all, delete-orphan')
    
    def calculate_totals(self):
        self.subtotal = sum(item.line_total for item in self.items)
        self.tax_amount = self.subtotal * 0.10
        self.total_amount = self.subtotal + self.tax_amount
    
    def to_dict(self):
        return {
            'id': self.id,
            'po_number': self.po_number,
            'supplier_id': self.supplier_id,
            'supplier': self.supplier.to_dict() if self.supplier else None,
            'status': self.status,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'delivery_date': self.delivery_date.isoformat() if self.delivery_date else None,
            'subtotal': float(self.subtotal) if self.subtotal else 0,
            'tax_amount': float(self.tax_amount) if self.tax_amount else 0,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'notes': self.notes,
            'items': [item.to_dict() for item in self.items]
        }


class PurchaseOrderItem(db.Model):
    __tablename__ = 'purchase_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    purchase_order_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    unit_price = db.Column(db.Numeric(15, 2), nullable=False)
    line_total = db.Column(db.Numeric(15, 2), default=0)
    
    material = db.relationship('Material')
    
    def calculate_line_total(self):
        self.line_total = self.quantity * self.unit_price
    
    def to_dict(self):
        return {
            'id': self.id,
            'purchase_order_id': self.purchase_order_id,
            'material_id': self.material_id,
            'material': self.material.to_dict() if self.material else None,
            'quantity': float(self.quantity) if self.quantity else 0,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'line_total': float(self.line_total) if self.line_total else 0
        }


class GoodsReceipt(db.Model):
    __tablename__ = 'goods_receipts'
    
    id = db.Column(db.Integer, primary_key=True)
    gr_number = db.Column(db.String(32), unique=True, nullable=False)
    purchase_order_id = db.Column(db.Integer, db.ForeignKey('purchase_orders.id'), nullable=True)
    supplier_id = db.Column(db.Integer, db.ForeignKey('suppliers.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    receipt_date = db.Column(db.Date, default=datetime.utcnow)
    status = db.Column(db.String(32), default='pending')  # pending, quality_check, completed
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('GoodsReceiptItem', backref='goods_receipt', lazy='dynamic', cascade='all, delete-orphan')
    purchase_order = db.relationship('PurchaseOrder', backref='goods_receipt')
    
    def to_dict(self):
        return {
            'id': self.id,
            'gr_number': self.gr_number,
            'purchase_order_id': self.purchase_order_id,
            'supplier_id': self.supplier_id,
            'supplier': self.supplier.to_dict() if self.supplier else None,
            'warehouse_id': self.warehouse_id,
            'receipt_date': self.receipt_date.isoformat() if self.receipt_date else None,
            'status': self.status,
            'notes': self.notes,
            'items': [item.to_dict() for item in self.items]
        }


class GoodsReceiptItem(db.Model):
    __tablename__ = 'goods_receipt_items'
    
    id = db.Column(db.Integer, primary_key=True)
    goods_receipt_id = db.Column(db.Integer, db.ForeignKey('goods_receipts.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    accepted_quantity = db.Column(db.Numeric(15, 3), default=0)
    rejected_quantity = db.Column(db.Numeric(15, 3), default=0)
    unit_cost = db.Column(db.Numeric(15, 2), nullable=False)
    quality_status = db.Column(db.String(32), default='pending')  # pending, passed, failed
    
    material = db.relationship('Material')
    
    def to_dict(self):
        return {
            'id': self.id,
            'goods_receipt_id': self.goods_receipt_id,
            'material_id': self.material_id,
            'material': self.material.to_dict() if self.material else None,
            'quantity': float(self.quantity) if self.quantity else 0,
            'accepted_quantity': float(self.accepted_quantity) if self.accepted_quantity else 0,
            'rejected_quantity': float(self.rejected_quantity) if self.rejected_quantity else 0,
            'unit_cost': float(self.unit_cost) if self.unit_cost else 0,
            'quality_status': self.quality_status
        }


class BillOfMaterials(db.Model):
    __tablename__ = 'bill_of_materials'
    
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    version = db.Column(db.String(16), default='1.0')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('BOMItem', backref='bom', lazy='dynamic', cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'version': self.version,
            'is_active': self.is_active,
            'items': [item.to_dict() for item in self.items]
        }


class BOMItem(db.Model):
    __tablename__ = 'bom_items'
    
    id = db.Column(db.Integer, primary_key=True)
    bom_id = db.Column(db.Integer, db.ForeignKey('bill_of_materials.id'), nullable=False)
    component_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    is_optional = db.Column(db.Boolean, default=False)
    
    component = db.relationship('Material', foreign_keys=[component_id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'bom_id': self.bom_id,
            'component_id': self.component_id,
            'component': self.component.to_dict() if self.component else None,
            'quantity': float(self.quantity) if self.quantity else 0,
            'is_optional': self.is_optional
        }


class ProductionOrder(db.Model):
    __tablename__ = 'production_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    production_order_number = db.Column(db.String(32), unique=True, nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    status = db.Column(db.String(32), default='planned')  # planned, in_progress, completed, cancelled
    planned_start_date = db.Column(db.Date)
    planned_end_date = db.Column(db.Date)
    actual_start_date = db.Column(db.Date)
    actual_end_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('ProductionOrderItem', backref='production_order', lazy='dynamic', cascade='all, delete-orphan')
    product = db.relationship('Product')
    warehouse = db.relationship('Warehouse')
    
    def to_dict(self):
        return {
            'id': self.id,
            'production_order_number': self.production_order_number,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'warehouse_id': self.warehouse_id,
            'quantity': float(self.quantity) if self.quantity else 0,
            'status': self.status,
            'planned_start_date': self.planned_start_date.isoformat() if self.planned_start_date else None,
            'planned_end_date': self.planned_end_date.isoformat() if self.planned_end_date else None,
            'actual_start_date': self.actual_start_date.isoformat() if self.actual_start_date else None,
            'actual_end_date': self.actual_end_date.isoformat() if self.actual_end_date else None,
            'notes': self.notes,
            'items': [item.to_dict() for item in self.items]
        }


class ProductionOrderItem(db.Model):
    __tablename__ = 'production_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    production_order_id = db.Column(db.Integer, db.ForeignKey('production_orders.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity_required = db.Column(db.Numeric(15, 3), nullable=False)
    quantity_issued = db.Column(db.Numeric(15, 3), default=0)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    
    material = db.relationship('Material')
    warehouse = db.relationship('Warehouse')
    
    def to_dict(self):
        return {
            'id': self.id,
            'production_order_id': self.production_order_id,
            'material_id': self.material_id,
            'material': self.material.to_dict() if self.material else None,
            'quantity_required': float(self.quantity_required) if self.quantity_required else 0,
            'quantity_issued': float(self.quantity_issued) if self.quantity_issued else 0,
            'warehouse_id': self.warehouse_id
        }


class PackagingOrder(db.Model):
    __tablename__ = 'packaging_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    packaging_order_number = db.Column(db.String(32), unique=True, nullable=False)
    production_order_id = db.Column(db.Integer, db.ForeignKey('production_orders.id'), nullable=True)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    status = db.Column(db.String(32), default='pending')  # pending, in_progress, completed
    packaging_date = db.Column(db.Date)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('PackagingOrderItem', backref='packaging_order', lazy='dynamic', cascade='all, delete-orphan')
    product = db.relationship('Product')
    production_order = db.relationship('ProductionOrder', backref='packaging_order')
    
    def to_dict(self):
        return {
            'id': self.id,
            'packaging_order_number': self.packaging_order_number,
            'production_order_id': self.production_order_id,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'warehouse_id': self.warehouse_id,
            'quantity': float(self.quantity) if self.quantity else 0,
            'status': self.status,
            'packaging_date': self.packaging_date.isoformat() if self.packaging_date else None,
            'notes': self.notes,
            'items': [item.to_dict() for item in self.items]
        }


class PackagingOrderItem(db.Model):
    __tablename__ = 'packaging_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    packaging_order_id = db.Column(db.Integer, db.ForeignKey('packaging_orders.id'), nullable=False)
    material_id = db.Column(db.Integer, db.ForeignKey('materials.id'), nullable=False)
    quantity_required = db.Column(db.Numeric(15, 3), nullable=False)
    quantity_used = db.Column(db.Numeric(15, 3), default=0)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    
    material = db.relationship('Material')
    warehouse = db.relationship('Warehouse')
    
    def to_dict(self):
        return {
            'id': self.id,
            'packaging_order_id': self.packaging_order_id,
            'material_id': self.material_id,
            'material': self.material.to_dict() if self.material else None,
            'quantity_required': float(self.quantity_required) if self.quantity_required else 0,
            'quantity_used': float(self.quantity_used) if self.quantity_used else 0,
            'warehouse_id': self.warehouse_id
        }


class SalesOrder(db.Model):
    __tablename__ = 'sales_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(32), unique=True, nullable=False)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    warehouse_id = db.Column(db.Integer, db.ForeignKey('warehouses.id'), nullable=False)
    order_date = db.Column(db.Date, default=datetime.utcnow)
    delivery_date = db.Column(db.Date)
    status = db.Column(db.String(32), default='draft')  # draft, confirmed, shipped, invoiced, cancelled
    subtotal = db.Column(db.Numeric(15, 2), default=0)
    tax_amount = db.Column(db.Numeric(15, 2), default=0)
    total_amount = db.Column(db.Numeric(15, 2), default=0)
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    items = db.relationship('SalesOrderItem', backref='sales_order', lazy='dynamic', cascade='all, delete-orphan')
    customer = db.relationship('Customer')
    warehouse = db.relationship('Warehouse')
    
    def calculate_totals(self):
        self.subtotal = sum(item.line_total for item in self.items)
        self.tax_amount = self.subtotal * 0.10
        self.total_amount = self.subtotal + self.tax_amount
    
    def to_dict(self):
        return {
            'id': self.id,
            'order_number': self.order_number,
            'customer_id': self.customer_id,
            'customer': self.customer.to_dict() if self.customer else None,
            'warehouse_id': self.warehouse_id,
            'order_date': self.order_date.isoformat() if self.order_date else None,
            'delivery_date': self.delivery_date.isoformat() if self.delivery_date else None,
            'status': self.status,
            'subtotal': float(self.subtotal) if self.subtotal else 0,
            'tax_amount': float(self.tax_amount) if self.tax_amount else 0,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'notes': self.notes,
            'items': [item.to_dict() for item in self.items]
        }


class SalesOrderItem(db.Model):
    __tablename__ = 'sales_order_items'
    
    id = db.Column(db.Integer, primary_key=True)
    sales_order_id = db.Column(db.Integer, db.ForeignKey('sales_orders.id'), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Numeric(15, 3), nullable=False)
    unit_price = db.Column(db.Numeric(15, 2), nullable=False)
    line_total = db.Column(db.Numeric(15, 2), default=0)
    
    product = db.relationship('Product')
    
    def calculate_line_total(self):
        self.line_total = self.quantity * self.unit_price
    
    def to_dict(self):
        return {
            'id': self.id,
            'sales_order_id': self.sales_order_id,
            'product_id': self.product_id,
            'product': self.product.to_dict() if self.product else None,
            'quantity': float(self.quantity) if self.quantity else 0,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'line_total': float(self.line_total) if self.line_total else 0
        }


class Invoice(db.Model):
    __tablename__ = 'invoices'
    
    id = db.Column(db.Integer, primary_key=True)
    invoice_number = db.Column(db.String(32), unique=True, nullable=False)
    sales_order_id = db.Column(db.Integer, db.ForeignKey('sales_orders.id'), nullable=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=False)
    invoice_date = db.Column(db.Date, default=datetime.utcnow)
    due_date = db.Column(db.Date)
    subtotal = db.Column(db.Numeric(15, 2), default=0)
    tax_amount = db.Column(db.Numeric(15, 2), default=0)
    total_amount = db.Column(db.Numeric(15, 2), default=0)
    amount_paid = db.Column(db.Numeric(15, 2), default=0)
    status = db.Column(db.String(32), default='draft')  # draft, issued, paid, overdue, cancelled
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    customer = db.relationship('Customer')
    sales_order = db.relationship('SalesOrder', backref='invoice')
    payments = db.relationship('Payment', backref='invoice', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'invoice_number': self.invoice_number,
            'sales_order_id': self.sales_order_id,
            'customer_id': self.customer_id,
            'customer': self.customer.to_dict() if self.customer else None,
            'invoice_date': self.invoice_date.isoformat() if self.invoice_date else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'subtotal': float(self.subtotal) if self.subtotal else 0,
            'tax_amount': float(self.tax_amount) if self.tax_amount else 0,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'amount_paid': float(self.amount_paid) if self.amount_paid else 0,
            'status': self.status,
            'notes': self.notes
        }


class Payment(db.Model):
    __tablename__ = 'payments'
    
    id = db.Column(db.Integer, primary_key=True)
    payment_number = db.Column(db.String(32), unique=True, nullable=False)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoices.id'), nullable=False)
    payment_date = db.Column(db.Date, default=datetime.utcnow)
    amount = db.Column(db.Numeric(15, 2), nullable=False)
    payment_method = db.Column(db.String(32))  # cash, bank_transfer, check
    reference_number = db.Column(db.String(64))
    notes = db.Column(db.Text)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'payment_number': self.payment_number,
            'invoice_id': self.invoice_id,
            'payment_date': self.payment_date.isoformat() if self.payment_date else None,
            'amount': float(self.amount) if self.amount else 0,
            'payment_method': self.payment_method,
            'reference_number': self.reference_number,
            'notes': self.notes
        }


class Account(db.Model):
    __tablename__ = 'accounts'
    
    id = db.Column(db.Integer, primary_key=True)
    account_code = db.Column(db.String(32), unique=True, nullable=False)
    account_name = db.Column(db.String(128), nullable=False)
    account_type = db.Column(db.String(32), nullable=False)  # asset, liability, equity, revenue, expense
    parent_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    parent = db.relationship('Account', remote_side=[id], backref='children')
    journal_entries = db.relationship('JournalEntry', backref='account', lazy='dynamic')
    
    def to_dict(self):
        return {
            'id': self.id,
            'account_code': self.account_code,
            'account_name': self.account_name,
            'account_type': self.account_type,
            'parent_id': self.parent_id,
            'is_active': self.is_active,
            'description': self.description
        }


class JournalEntry(db.Model):
    __tablename__ = 'journal_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    entry_number = db.Column(db.String(32), unique=True, nullable=False)
    entry_date = db.Column(db.Date, default=datetime.utcnow)
    description = db.Column(db.Text)
    reference = db.Column(db.String(64))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    lines = db.relationship('JournalEntryLine', backref='journal_entry', lazy='dynamic', cascade='all, delete-orphan')
    
    def is_balanced(self):
        debit_total = sum(line.debit for line in self.lines)
        credit_total = sum(line.credit for line in self.lines)
        return debit_total == credit_total
    
    def to_dict(self):
        return {
            'id': self.id,
            'entry_number': self.entry_number,
            'entry_date': self.entry_date.isoformat() if self.entry_date else None,
            'description': self.description,
            'reference': self.reference,
            'lines': [line.to_dict() for line in self.lines],
            'is_balanced': self.is_balanced()
        }


class JournalEntryLine(db.Model):
    __tablename__ = 'journal_entry_lines'
    
    id = db.Column(db.Integer, primary_key=True)
    journal_entry_id = db.Column(db.Integer, db.ForeignKey('journal_entries.id'), nullable=False)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False)
    debit = db.Column(db.Numeric(15, 2), default=0)
    credit = db.Column(db.Numeric(15, 2), default=0)
    
    account = db.relationship('Account')
    
    def to_dict(self):
        return {
            'id': self.id,
            'journal_entry_id': self.journal_entry_id,
            'account_id': self.account_id,
            'account': self.account.to_dict() if self.account else None,
            'debit': float(self.debit) if self.debit else 0,
            'credit': float(self.credit) if self.credit else 0
        }
