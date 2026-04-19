# Flask ERP System

A complete, production-ready Enterprise Resource Planning (ERP) system built with Flask, SQLAlchemy, and PostgreSQL.

## Features

### 1. Procurement Module
- Supplier CRUD operations
- Material master management
- Purchase orders with status workflow (draft → submitted → approved → received)
- Automatic PO total calculation with 10% tax

### 2. Goods Receiving Module
- Goods receipt creation
- Quality check status tracking
- Receipt completion with automatic stock update
- Warehouse management

### 3. Production Module
- Product master management
- Bill of Materials (BOM) with BOM explosion
- Production orders with material tracking
- Production completion with finished goods stock update

### 4. Packaging Module
- Packaging order management
- Packaging material tracking
- Material consumption tracking
- Packaging completion

### 5. Sales Module
- Customer CRUD with credit limits
- Sales orders with inventory checks
- Shipment processing
- Invoice generation from orders

### 6. Financial Module
- Invoice management
- Payment recording
- AR aging reports
- Double-entry journal system
- Chart of accounts
- Balance sheet
- Income statement

### 7. Reporting Module
- Executive dashboard with KPIs
- Inventory valuation reports
- Sales analytics
- Production efficiency reports
- AR aging reports
- Purchase analysis

## Technical Stack

- **Backend**: Flask 2.3 with Blueprints
- **ORM**: SQLAlchemy 2.0
- **Database**: PostgreSQL 15
- **Authentication**: Flask-Login with Bcrypt
- **API**: RESTful JSON endpoints
- **Testing**: pytest with 70%+ coverage
- **Containerization**: Docker & Docker Compose

## Project Structure

```
erp-system/
├── app/
│   ├── __init__.py          # Application factory
│   ├── config.py            # Configuration settings
│   ├── models/
│   │   ├── __init__.py      # Database extensions
│   │   └── models.py         # All SQLAlchemy models
│   ├── modules/
│   │   ├── auth/            # Authentication
│   │   ├── procurement/      # Procurement module
│   │   ├── goods_receiving/  # Warehouse module
│   │   ├── production/       # Production module
│   │   ├── packaging/        # Packaging module
│   │   ├── sales/            # Sales module
│   │   ├── financial/        # Financial module
│   │   ├── reporting/         # Reporting module
│   │   └── main.py           # Main routes
│   ├── templates/            # HTML templates
│   └── static/
│       ├── css/             # Stylesheets
│       └── js/              # JavaScript files
├── tests/                   # Test files
├── docker-compose.yml      # Docker Compose configuration
├── Dockerfile              # Docker image
├── requirements.txt        # Python dependencies
├── run.py                  # Application entry point
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Docker & Docker Compose (optional)

### Local Development Setup

1. **Clone the repository**
```bash
git clone https://github.com/9KMan/JOB-20260416120133-b44955.git
cd JOB-20260416120133-b44955
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up PostgreSQL database**
```bash
psql -U postgres
CREATE USER erp_user WITH PASSWORD 'erp_password';
CREATE DATABASE erp_db OWNER erp_user;
```

5. **Set environment variables**
```bash
export DATABASE_URL="postgresql://erp_user:erp_password@localhost:5432/erp_db"
export SECRET_KEY="your-secret-key-change-in-production"
```

6. **Run the application**
```bash
python run.py
```

The application will be available at `http://localhost:5000`

Default login credentials:
- Username: `admin`
- Password: `admin123`

### Docker Setup

1. **Start with Docker Compose**
```bash
docker-compose up -d
```

2. **View logs**
```bash
docker-compose logs -f app
```

3. **Stop services**
```bash
docker-compose down
```

## API Documentation

### Authentication

#### Register User
```
POST /api/auth/register
{
    "username": "string",
    "email": "string",
    "password": "string",
    "full_name": "string"
}
```

#### Login
```
POST /api/auth/login
{
    "username": "string",
    "password": "string"
}
```

### Procurement

#### List Suppliers
```
GET /api/procurement/suppliers
```

#### Create Supplier
```
POST /api/procurement/suppliers
{
    "code": "string",
    "name": "string",
    "contact_person": "string",
    "email": "string",
    "phone": "string",
    "address": "string",
    "city": "string",
    "country": "string"
}
```

#### List Materials
```
GET /api/procurement/materials
```

#### Create Material
```
POST /api/procurement/materials
{
    "code": "string",
    "name": "string",
    "description": "string",
    "unit": "string",
    "unit_price": number,
    "material_type": "raw_material|component|packaging",
    "preferred_supplier_id": number
}
```

#### List Purchase Orders
```
GET /api/procurement/purchase-orders?status=draft|submitted|approved|received
```

#### Create Purchase Order
```
POST /api/procurement/purchase-orders
{
    "supplier_id": number,
    "order_date": "YYYY-MM-DD",
    "delivery_date": "YYYY-MM-DD",
    "notes": "string",
    "items": [
        {
            "material_id": number,
            "quantity": number,
            "unit_price": number
        }
    ]
}
```

#### Update PO Status
```
PUT /api/procurement/purchase-orders/{id}/status
{
    "status": "submitted|approved|received"
}
```

### Goods Receiving

#### List Warehouses
```
GET /api/goods-receiving/warehouses
```

#### Create Goods Receipt
```
POST /api/goods-receiving/goods-receipts
{
    "purchase_order_id": number,
    "supplier_id": number,
    "warehouse_id": number,
    "notes": "string",
    "items": [
        {
            "material_id": number,
            "quantity": number,
            "unit_cost": number
        }
    ]
}
```

#### Complete Goods Receipt
```
PUT /api/goods-receiving/goods-receipts/{id}/complete
```

#### List Stock
```
GET /api/goods-receiving/stock?warehouse_id=number
```

### Production

#### List Products
```
GET /api/production/products
```

#### Create BOM
```
POST /api/production/bom
{
    "product_id": number,
    "version": "string",
    "items": [
        {
            "component_id": number,
            "quantity": number
        }
    ]
}
```

#### Create Production Order
```
POST /api/production/production-orders
{
    "product_id": number,
    "warehouse_id": number,
    "quantity": number,
    "planned_start_date": "YYYY-MM-DD",
    "planned_end_date": "YYYY-MM-DD",
    "notes": "string"
}
```

#### Update Production Status
```
PUT /api/production/production-orders/{id}/status
{
    "status": "in_progress|completed"
}
```

### Sales

#### List Customers
```
GET /api/sales/customers
```

#### Create Sales Order
```
POST /api/sales/sales-orders
{
    "customer_id": number,
    "warehouse_id": number,
    "order_date": "YYYY-MM-DD",
    "delivery_date": "YYYY-MM-DD",
    "items": [
        {
            "product_id": number,
            "quantity": number,
            "unit_price": number
        }
    ]
}
```

#### Confirm Sales Order
```
PUT /api/sales/sales-orders/{id}/status
{
    "status": "confirmed"
}
```

#### Ship Order
```
POST /api/sales/sales-orders/{id}/ship
```

### Financial

#### List Invoices
```
GET /api/financial/invoices?status=issued|paid
```

#### Record Payment
```
POST /api/financial/payments
{
    "invoice_id": number,
    "amount": number,
    "payment_date": "YYYY-MM-DD",
    "payment_method": "cash|bank_transfer|check",
    "reference_number": "string"
}
```

#### List Accounts
```
GET /api/financial/accounts?account_type=asset|liability|equity|revenue|expense
```

#### Create Journal Entry
```
POST /api/financial/journal-entries
{
    "entry_date": "YYYY-MM-DD",
    "description": "string",
    "reference": "string",
    "lines": [
        {"account_id": number, "debit": number, "credit": number}
    ]
}
```

#### Get Balance Sheet
```
GET /api/financial/balance-sheet?as_of_date=YYYY-MM-DD
```

#### Get Income Statement
```
GET /api/financial/income-statement?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
```

### Reporting

#### Dashboard KPIs
```
GET /api/reporting/dashboard/kpis
```

#### Inventory Valuation
```
GET /api/reporting/reports/inventory-valuation?warehouse_id=number
```

#### Sales Analytics
```
GET /api/reporting/reports/sales-analytics?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
```

#### Production Efficiency
```
GET /api/reporting/reports/production-efficiency?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD
```

#### AR Aging
```
GET /api/reporting/reports/ar-aging?customer_id=number
```

## Database Schema

### Core Entities

| Entity | Description |
|--------|-------------|
| User | System users with authentication |
| Supplier | External suppliers/vendors |
| Customer | External customers |
| Material | Raw materials and components |
| Product | Finished goods |
| Warehouse | Storage locations |

### Transaction Entities

| Entity | Description |
|--------|-------------|
| PurchaseOrder | Supplier purchase orders |
| PurchaseOrderItem | Line items for POs |
| GoodsReceipt | Inbound receipts from suppliers |
| GoodsReceiptItem | Line items for GRs |
| ProductionOrder | Manufacturing orders |
| ProductionOrderItem | Material requirements |
| PackagingOrder | Packaging instructions |
| PackagingOrderItem | Packaging materials |
| SalesOrder | Customer orders |
| SalesOrderItem | Line items for SOs |
| Invoice | Customer invoices |
| Payment | Customer payments |
| JournalEntry | Double-entry journal |
| JournalEntryLine | Journal entry lines |

### Stock Management

| Entity | Description |
|--------|-------------|
| Stock | Current inventory levels |
| BillOfMaterials | Product recipes |
| BOMItem | BOM components |

## Deployment Guide

### Docker Deployment

1. Build the image:
```bash
docker build -t erp-app .
```

2. Run with Docker Compose:
```bash
docker-compose up -d
```

### Production Considerations

1. **Database**: Use a managed PostgreSQL service or ensure regular backups
2. **Environment Variables**: Set production secret keys
3. **SSL**: Deploy behind a reverse proxy with HTTPS
4. **Gunicorn**: Configure worker count based on CPU cores

### Example Production Docker Compose

```yaml
version: '3.8'
services:
  app:
    image: erp-app
    environment:
      DATABASE_URL: ${DATABASE_URL}
      SECRET_KEY: ${SECRET_KEY}
    restart: unless-stopped
  db:
    image: postgres:15
    volumes:
      - postgres_prod:/var/lib/postgresql/data
    environment:
      POSTGRES_DB: erp_db
      POSTGRES_USER: erp_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
volumes:
  postgres_prod:
```

## Testing

Run the test suite:
```bash
pytest tests/ -v
```

Generate coverage report:
```bash
pytest tests/ --cov=app --cov-report=html
```

## License

MIT License
