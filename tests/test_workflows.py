import pytest
from app import create_app, db
from app.models.models import (
    Supplier, Material, Product, Warehouse, Stock,
    PurchaseOrder, GoodsReceipt, ProductionOrder, SalesOrder, Customer
)

@pytest.fixture
def workflow_app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        
        supplier = Supplier(code='SUP001', name='Test Supplier')
        db.session.add(supplier)
        
        customer = Customer(code='CUST001', name='Test Customer', credit_limit=100000)
        db.session.add(customer)
        
        product = Product(code='PROD001', name='Test Product', unit_price=100)
        db.session.add(product)
        
        material = Material(code='MAT001', name='Test Material', unit_price=50)
        db.session.add(material)
        
        warehouse = Warehouse(code='WH001', name='Main Warehouse')
        db.session.add(warehouse)
        
        db.session.commit()
        
        yield app
        
        db.session.remove()
        db.drop_all()

def test_procurement_workflow(workflow_app):
    with workflow_app.app_context():
        response = workflow_app.test_client().post('/api/procurement/purchase-orders', json={
            'supplier_id': 1,
            'order_date': '2024-01-15',
            'items': [{
                'material_id': 1,
                'quantity': 100,
                'unit_price': 50
            }]
        })
        assert response.status_code == 201
        po_data = response.get_json()
        assert po_data['purchase_order']['po_number'].startswith('PO-')
        assert float(po_data['purchase_order']['subtotal']) == 5000.00
        
        response = workflow_app.test_client().put('/api/procurement/purchase-orders/1/status', json={
            'status': 'submitted'
        })
        assert response.status_code == 200
        
        response = workflow_app.test_client().put('/api/procurement/purchase-orders/1/status', json={
            'status': 'approved'
        })
        assert response.status_code == 200

def test_goods_receiving_workflow(workflow_app):
    with workflow_app.app_context():
        workflow_app.test_client().post('/api/procurement/purchase-orders', json={
            'supplier_id': 1,
            'items': [{'material_id': 1, 'quantity': 100, 'unit_price': 50}]
        })
        
        response = workflow_app.test_client().post('/api/goods-receiving/goods-receipts', json={
            'purchase_order_id': 1,
            'supplier_id': 1,
            'warehouse_id': 1,
            'items': [{
                'material_id': 1,
                'quantity': 100,
                'unit_cost': 50
            }]
        })
        assert response.status_code == 201
        
        response = workflow_app.test_client().put('/api/goods-receiving/goods-receipts/1/complete', json={})
        assert response.status_code == 200
        
        stock_resp = workflow_app.test_client().get('/api/goods-receiving/stock?warehouse_id=1')
        stock_data = stock_resp.get_json()
        assert len(stock_data['stocks']) > 0

def test_production_workflow(workflow_app):
    with workflow_app.app_context():
        workflow_app.test_client().post('/api/goods-receiving/stock/adjust', json={
            'material_id': 1,
            'warehouse_id': 1,
            'quantity': 200,
            'unit_cost': 50
        })
        
        workflow_app.test_client().post('/api/production/bom', json={
            'product_id': 1,
            'version': '1.0',
            'items': [{'component_id': 1, 'quantity': 2}]
        })
        
        response = workflow_app.test_client().post('/api/production/production-orders', json={
            'product_id': 1,
            'warehouse_id': 1,
            'quantity': 10,
            'planned_start_date': '2024-01-15',
            'planned_end_date': '2024-01-20'
        })
        assert response.status_code == 201
        
        prod_data = response.get_json()
        assert len(prod_data['production_order']['items']) == 1

def test_sales_workflow(workflow_app):
    with workflow_app.app_context():
        workflow_app.test_client().post('/api/goods-receiving/stock/adjust', json={
            'product_id': 1,
            'warehouse_id': 1,
            'quantity': 100,
            'unit_cost': 80
        })
        
        response = workflow_app.test_client().post('/api/sales/sales-orders', json={
            'customer_id': 1,
            'warehouse_id': 1,
            'order_date': '2024-01-15',
            'items': [{
                'product_id': 1,
                'quantity': 5,
                'unit_price': 100
            }]
        })
        assert response.status_code == 201
        
        so_data = response.get_json()
        assert float(so_data['sales_order']['subtotal']) == 500.00
        assert float(so_data['sales_order']['tax_amount']) == 50.00
        assert float(so_data['sales_order']['total_amount']) == 550.00

def test_financial_workflow(workflow_app):
    with workflow_app.app_context():
        customer_resp = workflow_app.test_client().post('/api/sales/customers', json={
            'code': 'CUST002',
            'name': 'Test Customer 2'
        })
        
        invoice_resp = workflow_app.test_client().post('/api/financial/invoices', json={
            'customer_id': 2,
            'subtotal': 1000,
            'tax_amount': 100,
            'total_amount': 1100,
            'due_date': '2024-02-15'
        })
        assert invoice_resp.status_code == 201
        
        payment_resp = workflow_app.test_client().post('/api/financial/payments', json={
            'invoice_id': 1,
            'amount': 500,
            'payment_method': 'bank_transfer'
        })
        assert payment_resp.status_code == 201
        
        invoice_check = workflow_app.test_client().get('/api/financial/invoices/1')
        invoice_data = invoice_check.get_json()
        assert float(invoice_data['invoice']['amount_paid']) == 500

def test_chart_of_accounts_workflow(workflow_app):
    with workflow_app.app_context():
        workflow_app.test_client().post('/api/financial/accounts', json={
            'account_code': '1001',
            'account_name': 'Cash',
            'account_type': 'asset'
        })
        
        workflow_app.test_client().post('/api/financial/accounts', json={
            'account_code': '2001',
            'account_name': 'Accounts Payable',
            'account_type': 'liability'
        })
        
        workflow_app.test_client().post('/api/financial/accounts', json={
            'account_code': '4001',
            'account_name': 'Sales Revenue',
            'account_type': 'revenue'
        })
        
        workflow_app.test_client().post('/api/financial/accounts', json={
            'account_code': '5001',
            'account_name': 'Cost of Goods Sold',
            'account_type': 'expense'
        })
        
        response = workflow_app.test_client().post('/api/financial/journal-entries', json={
            'description': 'Record sale',
            'lines': [
                {'account_id': 1, 'debit': 1000, 'credit': 0},
                {'account_id': 3, 'debit': 0, 'credit': 1000}
            ]
        })
        assert response.status_code == 201
        
        bs_resp = workflow_app.test_client().get('/api/financial/balance-sheet')
        assert bs_resp.status_code == 200
        
        is_resp = workflow_app.test_client().get('/api/financial/income-statement')
        assert is_resp.status_code == 200

def test_reporting_kpis(workflow_app):
    with workflow_app.app_context():
        workflow_app.test_client().post('/api/sales/customers', json={
            'code': 'CUST001',
            'name': 'Test Customer'
        })
        
        response = workflow_app.test_client().get('/api/reporting/dashboard/kpis')
        assert response.status_code == 200
        data = response.get_json()
        assert 'kpis' in data
        assert 'suppliers' in data['kpis']
        assert 'customers' in data['kpis']
