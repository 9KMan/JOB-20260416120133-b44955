import pytest
from app.models.models import (
    User, Supplier, Customer, Material, Product,
    Warehouse, Stock, PurchaseOrder, PurchaseOrderItem,
    GoodsReceipt, GoodsReceiptItem, ProductionOrder,
    PackagingOrder, SalesOrder, Invoice, Payment,
    Account, JournalEntry, JournalEntryLine, BillOfMaterials, BOMItem
)

def test_user_model(app):
    with app.app_context():
        user = User(username='test', email='test@test.com')
        user.set_password('password')
        assert user.check_password('password')
        assert not user.check_password('wrong')

def test_supplier_model(app):
    with app.app_context():
        supplier = Supplier(code='SUP001', name='Test Supplier')
        from app.models import db
        db.session.add(supplier)
        db.session.commit()
        assert supplier.id is not None
        assert supplier.code == 'SUP001'

def test_material_model(app):
    with app.app_context():
        supplier = Supplier(code='SUP001', name='Test Supplier')
        from app.models import db
        db.session.add(supplier)
        db.session.commit()
        
        material = Material(
            code='MAT001',
            name='Test Material',
            unit='KG',
            unit_price=10.00,
            material_type='raw_material',
            preferred_supplier_id=supplier.id
        )
        db.session.add(material)
        db.session.commit()
        assert material.id is not None

def test_customer_model(app):
    with app.app_context():
        customer = Customer(
            code='CUST001',
            name='Test Customer',
            credit_limit=10000
        )
        from app.models import db
        db.session.add(customer)
        db.session.commit()
        assert customer.id is not None
        assert float(customer.credit_limit) == 10000

def test_product_model(app):
    with app.app_context():
        product = Product(
            code='PROD001',
            name='Test Product',
            unit='EA',
            unit_price=25.00
        )
        from app.models import db
        db.session.add(product)
        db.session.commit()
        assert product.id is not None

def test_warehouse_model(app):
    with app.app_context():
        warehouse = Warehouse(
            code='WH001',
            name='Main Warehouse',
            city='New York'
        )
        from app.models import db
        db.session.add(warehouse)
        db.session.commit()
        assert warehouse.id is not None

def test_stock_model(app):
    with app.app_context():
        supplier = Supplier(code='SUP001', name='Test Supplier')
        from app.models import db
        db.session.add(supplier)
        db.session.commit()
        
        material = Material(code='MAT001', name='Test', unit='EA', unit_price=10)
        db.session.add(material)
        db.session.commit()
        
        warehouse = Warehouse(code='WH001', name='Main')
        db.session.add(warehouse)
        db.session.commit()
        
        stock = Stock(
            material_id=material.id,
            warehouse_id=warehouse.id,
            quantity=100,
            unit_cost=10.00
        )
        db.session.add(stock)
        db.session.commit()
        assert stock.id is not None

def test_purchase_order_model(app):
    with app.app_context():
        supplier = Supplier(code='SUP001', name='Test Supplier')
        from app.models import db
        db.session.add(supplier)
        db.session.commit()
        
        po = PurchaseOrder(
            po_number='PO-001',
            supplier_id=supplier.id
        )
        db.session.add(po)
        db.session.commit()
        
        assert po.id is not None
        assert po.status == 'draft'

def test_po_calculation(app):
    with app.app_context():
        supplier = Supplier(code='SUP001', name='Test Supplier')
        from app.models import db
        db.session.add(supplier)
        db.session.commit()
        
        po = PurchaseOrder(po_number='PO-001', supplier_id=supplier.id)
        db.session.add(po)
        db.session.flush()
        
        item1 = PurchaseOrderItem(
            purchase_order_id=po.id,
            material_id=1,
            quantity=10,
            unit_price=100
        )
        item1.calculate_line_total()
        item2 = PurchaseOrderItem(
            purchase_order_id=po.id,
            material_id=2,
            quantity=5,
            unit_price=50
        )
        item2.calculate_line_total()
        
        db.session.add_all([item1, item2])
        po.calculate_totals()
        db.session.commit()
        
        assert float(po.subtotal) == 1250.00
        assert float(po.tax_amount) == 125.00
        assert float(po.total_amount) == 1375.00

def test_sales_order_model(app):
    with app.app_context():
        customer = Customer(code='CUST001', name='Test Customer')
        from app.models import db
        db.session.add(customer)
        db.session.commit()
        
        so = SalesOrder(
            order_number='SO-001',
            customer_id=customer.id,
            warehouse_id=1
        )
        db.session.add(so)
        db.session.commit()
        
        assert so.id is not None

def test_invoice_model(app):
    with app.app_context():
        customer = Customer(code='CUST001', name='Test Customer')
        from app.models import db
        db.session.add(customer)
        db.session.commit()
        
        invoice = Invoice(
            invoice_number='INV-001',
            customer_id=customer.id,
            subtotal=1000,
            tax_amount=100,
            total_amount=1100
        )
        db.session.add(invoice)
        db.session.commit()
        
        assert invoice.id is not None
        assert invoice.status == 'draft'

def test_account_model(app):
    with app.app_context():
        account = Account(
            account_code='1001',
            account_name='Cash',
            account_type='asset'
        )
        from app.models import db
        db.session.add(account)
        db.session.commit()
        assert account.id is not None

def test_journal_entry_balanced(app):
    with app.app_context():
        acc1 = Account(account_code='1001', account_name='Cash', account_type='asset')
        acc2 = Account(account_code='4001', account_name='Revenue', account_type='revenue')
        from app.models import db
        db.session.add_all([acc1, acc2])
        db.session.commit()
        
        je = JournalEntry(
            entry_number='JE-001',
            description='Test entry'
        )
        db.session.add(je)
        db.session.flush()
        
        line1 = JournalEntryLine(journal_entry_id=je.id, account_id=acc1.id, debit=1000, credit=0)
        line2 = JournalEntryLine(journal_entry_id=je.id, account_id=acc2.id, debit=0, credit=1000)
        db.session.add_all([line1, line2])
        db.session.commit()
        
        assert je.is_balanced()

def test_bom_model(app):
    with app.app_context():
        product = Product(code='PROD001', name='Test Product')
        from app.models import db
        db.session.add(product)
        db.session.commit()
        
        material = Material(code='MAT001', name='Test', unit='EA')
        db.session.add(material)
        db.session.commit()
        
        bom = BillOfMaterials(product_id=product.id, version='1.0')
        db.session.add(bom)
        db.session.flush()
        
        item = BOMItem(bom_id=bom.id, component_id=material.id, quantity=2)
        db.session.add(item)
        db.session.commit()
        
        assert bom.id is not None
        assert bom.items.count() == 1

def test_production_order_model(app):
    with app.app_context():
        product = Product(code='PROD001', name='Test Product')
        from app.models import db
        db.session.add(product)
        db.session.commit()
        
        warehouse = Warehouse(code='WH001', name='Main')
        db.session.add(warehouse)
        db.session.commit()
        
        po = ProductionOrder(
            production_order_number='PROD-001',
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity=100
        )
        db.session.add(po)
        db.session.commit()
        
        assert po.id is not None
        assert po.status == 'planned'
