import pytest
from app import create_app, db
from app.models.models import User, Supplier, Material, Customer, Product, Warehouse

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def auth_headers(client):
    response = client.post('/api/auth/register', json={
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'testpass123',
        'full_name': 'Test User'
    })
    client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'testpass123'
    })
    return {}

def test_health_check(client):
    response = client.get('/')
    assert response.status_code == 200

def test_user_registration(client):
    response = client.post('/api/auth/register', json={
        'username': 'newuser',
        'email': 'new@example.com',
        'password': 'password123',
        'full_name': 'New User'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert 'user' in data

def test_user_login(client):
    client.post('/api/auth/register', json={
        'username': 'loginuser',
        'email': 'login@example.com',
        'password': 'password123'
    })
    response = client.post('/api/auth/login', json={
        'username': 'loginuser',
        'password': 'password123'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert 'user' in data

def test_create_supplier(client):
    response = client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier',
        'email': 'supplier@test.com',
        'phone': '1234567890'
    })
    assert response.status_code == 201
    data = response.get_json()
    assert data['supplier']['code'] == 'SUP001'

def test_list_suppliers(client):
    client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier'
    })
    response = client.get('/api/procurement/suppliers')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['suppliers']) == 1

def test_create_material(client):
    response = client.post('/api/procurement/materials', json={
        'code': 'MAT001',
        'name': 'Test Material',
        'unit': 'KG',
        'unit_price': 10.50,
        'material_type': 'raw_material'
    })
    assert response.status_code == 201

def test_create_customer(client):
    response = client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer',
        'email': 'customer@test.com',
        'credit_limit': 10000
    })
    assert response.status_code == 201

def test_create_product(client):
    response = client.post('/api/production/products', json={
        'code': 'PROD001',
        'name': 'Test Product',
        'unit': 'EA',
        'unit_price': 25.00
    })
    assert response.status_code == 201

def test_create_warehouse(client):
    response = client.post('/api/goods-receiving/warehouses', json={
        'code': 'WH001',
        'name': 'Main Warehouse',
        'city': 'New York',
        'country': 'USA'
    })
    assert response.status_code == 201

def test_create_purchase_order(client):
    supplier_resp = client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier'
    })
    
    response = client.post('/api/procurement/purchase-orders', json={
        'supplier_id': 1,
        'items': [{
            'material_id': 1,
            'quantity': 100,
            'unit_price': 5.00
        }]
    })
    assert response.status_code == 201

def test_update_po_status(client):
    supplier_resp = client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier'
    })
    
    po_resp = client.post('/api/procurement/purchase-orders', json={
        'supplier_id': 1,
        'items': [{
            'material_id': 1,
            'quantity': 100,
            'unit_price': 5.00
        }]
    })
    
    response = client.put('/api/procurement/purchase-orders/1/status', json={
        'status': 'submitted'
    })
    assert response.status_code == 200

def test_create_sales_order(client):
    customer_resp = client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer',
        'credit_limit': 50000
    })
    
    product_resp = client.post('/api/production/products', json={
        'code': 'PROD001',
        'name': 'Test Product',
        'unit_price': 25.00
    })
    
    warehouse_resp = client.post('/api/goods-receiving/warehouses', json={
        'code': 'WH001',
        'name': 'Main Warehouse'
    })
    
    stock_resp = client.post('/api/goods-receiving/stock/adjust', json={
        'product_id': 1,
        'warehouse_id': 1,
        'quantity': 100,
        'unit_cost': 20.00
    })
    
    response = client.post('/api/sales/sales-orders', json={
        'customer_id': 1,
        'warehouse_id': 1,
        'items': [{
            'product_id': 1,
            'quantity': 10,
            'unit_price': 25.00
        }]
    })
    assert response.status_code == 201

def test_create_invoice(client):
    customer_resp = client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer'
    })
    
    response = client.post('/api/financial/invoices', json={
        'customer_id': 1,
        'subtotal': 1000.00,
        'tax_amount': 100.00,
        'total_amount': 1100.00
    })
    assert response.status_code == 201

def test_create_payment(client):
    customer_resp = client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer'
    })
    
    invoice_resp = client.post('/api/financial/invoices', json={
        'customer_id': 1,
        'subtotal': 1000.00,
        'tax_amount': 100.00,
        'total_amount': 1100.00
    })
    
    response = client.post('/api/financial/payments', json={
        'invoice_id': 1,
        'amount': 500.00,
        'payment_method': 'bank_transfer'
    })
    assert response.status_code == 201

def test_create_account(client):
    response = client.post('/api/financial/accounts', json={
        'account_code': '1001',
        'account_name': 'Cash',
        'account_type': 'asset'
    })
    assert response.status_code == 201

def test_create_journal_entry(client):
    client.post('/api/financial/accounts', json={
        'account_code': '1001',
        'account_name': 'Cash',
        'account_type': 'asset'
    })
    client.post('/api/financial/accounts', json={
        'account_code': '4001',
        'account_name': 'Sales Revenue',
        'account_type': 'revenue'
    })
    
    response = client.post('/api/financial/journal-entries', json={
        'description': 'Test entry',
        'lines': [
            {'account_id': 1, 'debit': 1000.00, 'credit': 0},
            {'account_id': 2, 'debit': 0, 'credit': 1000.00}
        ]
    })
    assert response.status_code == 201

def test_ar_aging(client):
    customer_resp = client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer'
    })
    
    client.post('/api/financial/invoices', json={
        'customer_id': 1,
        'subtotal': 1000.00,
        'tax_amount': 100.00,
        'total_amount': 1100.00
    })
    
    response = client.get('/api/financial/ar-aging')
    assert response.status_code == 200

def test_production_order_workflow(client):
    product_resp = client.post('/api/production/products', json={
        'code': 'PROD001',
        'name': 'Test Product',
        'unit_price': 25.00
    })
    
    warehouse_resp = client.post('/api/goods-receiving/warehouses', json={
        'code': 'WH001',
        'name': 'Main Warehouse'
    })
    
    bom_resp = client.post('/api/production/bom', json={
        'product_id': 1,
        'version': '1.0',
        'items': [{
            'component_id': 1,
            'quantity': 2.0
        }]
    })
    
    response = client.post('/api/production/production-orders', json={
        'product_id': 1,
        'warehouse_id': 1,
        'quantity': 10
    })
    assert response.status_code == 201

def test_packaging_order(client):
    product_resp = client.post('/api/production/products', json={
        'code': 'PROD001',
        'name': 'Test Product'
    })
    
    warehouse_resp = client.post('/api/goods-receiving/warehouses', json={
        'code': 'WH001',
        'name': 'Main Warehouse'
    })
    
    response = client.post('/api/packaging/packaging-orders', json={
        'product_id': 1,
        'warehouse_id': 1,
        'quantity': 100
    })
    assert response.status_code == 201

def test_goods_receipt(client):
    supplier_resp = client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier'
    })
    
    warehouse_resp = client.post('/api/goods-receiving/warehouses', json={
        'code': 'WH001',
        'name': 'Main Warehouse'
    })
    
    response = client.post('/api/goods-receiving/goods-receipts', json={
        'supplier_id': 1,
        'warehouse_id': 1,
        'items': [{
            'material_id': 1,
            'quantity': 100,
            'unit_cost': 5.00
        }]
    })
    assert response.status_code == 201

def test_delete_supplier(client):
    client.post('/api/procurement/suppliers', json={
        'code': 'SUP001',
        'name': 'Test Supplier'
    })
    
    response = client.delete('/api/procurement/suppliers/1')
    assert response.status_code == 200

def test_update_customer(client):
    client.post('/api/sales/customers', json={
        'code': 'CUST001',
        'name': 'Test Customer'
    })
    
    response = client.put('/api/sales/customers/1', json={
        'name': 'Updated Customer'
    })
    assert response.status_code == 200
    data = response.get_json()
    assert data['customer']['name'] == 'Updated Customer'
