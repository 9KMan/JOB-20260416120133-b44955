from flask import Blueprint, request, jsonify
from flask_login import login_required
from app.models import db
from app.models.models import Invoice, Payment, Account, JournalEntry, JournalEntryLine, Customer, SalesOrder
from datetime import datetime, date
from sqlalchemy import func
import uuid

financial_bp = Blueprint('financial', __name__)

def generate_invoice_number():
    return f"INV-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

def generate_payment_number():
    return f"PAY-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

def generate_journal_number():
    return f"JE-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:4].upper()}"

# Invoice Management
@financial_bp.route('/invoices', methods=['GET'])
@login_required
def list_invoices():
    status = request.args.get('status')
    customer_id = request.args.get('customer_id')
    
    query = Invoice.query
    if status:
        query = query.filter_by(status=status)
    if customer_id:
        query = query.filter_by(customer_id=customer_id)
    
    invoices = query.order_by(Invoice.created_at.desc()).all()
    return jsonify({'invoices': [inv.to_dict() for inv in invoices]})

@financial_bp.route('/invoices/<int:invoice_id>', methods=['GET'])
@login_required
def get_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    return jsonify({'invoice': invoice.to_dict()})

@financial_bp.route('/invoices', methods=['POST'])
@login_required
def create_invoice():
    data = request.get_json()
    
    invoice = Invoice(
        invoice_number=generate_invoice_number(),
        sales_order_id=data.get('sales_order_id'),
        customer_id=data.get('customer_id'),
        invoice_date=data.get('invoice_date', date.today()),
        due_date=data.get('due_date'),
        subtotal=data.get('subtotal', 0),
        tax_amount=data.get('tax_amount', 0),
        total_amount=data.get('total_amount', 0),
        notes=data.get('notes'),
        status='draft'
    )
    
    db.session.add(invoice)
    db.session.commit()
    
    return jsonify({'message': 'Invoice created', 'invoice': invoice.to_dict()}), 201

@financial_bp.route('/invoices/<int:invoice_id>', methods=['PUT'])
@login_required
def update_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    data = request.get_json()
    
    if invoice.status not in ['draft']:
        return jsonify({'error': 'Cannot update invoice in current status'}), 400
    
    invoice.customer_id = data.get('customer_id', invoice.customer_id)
    invoice.invoice_date = data.get('invoice_date', invoice.invoice_date)
    invoice.due_date = data.get('due_date', invoice.due_date)
    invoice.subtotal = data.get('subtotal', invoice.subtotal)
    invoice.tax_amount = data.get('tax_amount', invoice.tax_amount)
    invoice.total_amount = data.get('total_amount', invoice.total_amount)
    invoice.notes = data.get('notes', invoice.notes)
    
    db.session.commit()
    return jsonify({'message': 'Invoice updated', 'invoice': invoice.to_dict()})

@financial_bp.route('/invoices/<int:invoice_id>/status', methods=['PUT'])
@login_required
def update_invoice_status(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    data = request.get_json()
    new_status = data.get('status')
    
    valid_transitions = {
        'draft': ['issued', 'cancelled'],
        'issued': ['paid', 'overdue'],
        'overdue': ['paid'],
        'paid': [],
        'cancelled': []
    }
    
    if new_status not in valid_transitions.get(invoice.status, []):
        return jsonify({'error': f'Cannot transition from {invoice.status} to {new_status}'}), 400
    
    invoice.status = new_status
    db.session.commit()
    
    return jsonify({'message': f'Status updated to {new_status}', 'invoice': invoice.to_dict()})

@financial_bp.route('/invoices/<int:invoice_id>', methods=['DELETE'])
@login_required
def delete_invoice(invoice_id):
    invoice = Invoice.query.get_or_404(invoice_id)
    if invoice.status not in ['draft']:
        return jsonify({'error': 'Only draft invoices can be deleted'}), 400
    db.session.delete(invoice)
    db.session.commit()
    return jsonify({'message': 'Invoice deleted'})

# Payment Recording
@financial_bp.route('/payments', methods=['GET'])
@login_required
def list_payments():
    invoice_id = request.args.get('invoice_id')
    
    query = Payment.query
    if invoice_id:
        query = query.filter_by(invoice_id=invoice_id)
    
    payments = query.order_by(Payment.created_at.desc()).all()
    return jsonify({'payments': [p.to_dict() for p in payments]})

@financial_bp.route('/payments/<int:payment_id>', methods=['GET'])
@login_required
def get_payment(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    return jsonify({'payment': payment.to_dict()})

@financial_bp.route('/payments', methods=['POST'])
@login_required
def create_payment():
    data = request.get_json()
    
    invoice = Invoice.query.get(data.get('invoice_id'))
    if not invoice:
        return jsonify({'error': 'Invoice not found'}), 400
    
    amount = data.get('amount', 0)
    
    payment = Payment(
        payment_number=generate_payment_number(),
        invoice_id=data.get('invoice_id'),
        payment_date=data.get('payment_date', date.today()),
        amount=amount,
        payment_method=data.get('payment_method'),
        reference_number=data.get('reference_number'),
        notes=data.get('notes')
    )
    
    db.session.add(payment)
    
    invoice.amount_paid = invoice.amount_paid + amount
    
    if invoice.amount_paid >= invoice.total_amount:
        invoice.status = 'paid'
    
    customer = Customer.query.get(invoice.customer_id)
    customer.current_credit = customer.current_credit - amount
    if customer.current_credit < 0:
        customer.current_credit = 0
    
    db.session.commit()
    
    return jsonify({'message': 'Payment recorded', 'payment': payment.to_dict()}), 201

@financial_bp.route('/payments/<int:payment_id>', methods=['DELETE'])
@login_required
def delete_payment(payment_id):
    payment = Payment.query.get_or_404(payment_id)
    
    invoice = Invoice.query.get(payment.invoice_id)
    invoice.amount_paid = invoice.amount_paid - payment.amount
    
    if invoice.amount_paid < invoice.total_amount and invoice.status == 'paid':
        invoice.status = 'issued'
    
    customer = Customer.query.get(invoice.customer_id)
    customer.current_credit = customer.current_credit + payment.amount
    
    db.session.delete(payment)
    db.session.commit()
    
    return jsonify({'message': 'Payment deleted'})

# AR Aging
@financial_bp.route('/ar-aging', methods=['GET'])
@login_required
def ar_aging():
    customer_id = request.args.get('customer_id')
    
    query = db.session.query(
        Customer.id,
        Customer.code,
        Customer.name,
        func.sum(Invoice.total_amount).label('total_invoiced'),
        func.sum(Invoice.amount_paid).label('total_paid'),
        func.sum(Invoice.total_amount - Invoice.amount_paid).label('balance_due')
    ).join(Invoice, Customer.id == Invoice.customer_id)
    
    if customer_id:
        query = query.filter(Customer.id == customer_id)
    
    query = query.filter(Invoice.status.in_(['issued', 'overdue']))
    query = query.group_by(Customer.id, Customer.code, Customer.name)
    
    results = query.all()
    
    aging = []
    for r in results:
        aging.append({
            'customer_id': r.id,
            'customer_code': r.code,
            'customer_name': r.name,
            'total_invoiced': float(r.total_invoiced or 0),
            'total_paid': float(r.total_paid or 0),
            'balance_due': float(r.balance_due or 0)
        })
    
    return jsonify({'ar_aging': aging})

# Chart of Accounts
@financial_bp.route('/accounts', methods=['GET'])
@login_required
def list_accounts():
    account_type = request.args.get('account_type')
    
    query = Account.query
    if account_type:
        query = query.filter_by(account_type=account_type)
    
    accounts = query.order_by(Account.account_code).all()
    return jsonify({'accounts': [a.to_dict() for a in accounts]})

@financial_bp.route('/accounts/<int:account_id>', methods=['GET'])
@login_required
def get_account(account_id):
    account = Account.query.get_or_404(account_id)
    return jsonify({'account': account.to_dict()})

@financial_bp.route('/accounts', methods=['POST'])
@login_required
def create_account():
    data = request.get_json()
    
    account = Account(
        account_code=data.get('account_code'),
        account_name=data.get('account_name'),
        account_type=data.get('account_type'),
        parent_id=data.get('parent_id'),
        description=data.get('description')
    )
    
    db.session.add(account)
    db.session.commit()
    
    return jsonify({'message': 'Account created', 'account': account.to_dict()}), 201

@financial_bp.route('/accounts/<int:account_id>', methods=['PUT'])
@login_required
def update_account(account_id):
    account = Account.query.get_or_404(account_id)
    data = request.get_json()
    
    account.account_code = data.get('account_code', account.account_code)
    account.account_name = data.get('account_name', account.account_name)
    account.account_type = data.get('account_type', account.account_type)
    account.parent_id = data.get('parent_id', account.parent_id)
    account.description = data.get('description', account.description)
    account.is_active = data.get('is_active', account.is_active)
    
    db.session.commit()
    return jsonify({'message': 'Account updated', 'account': account.to_dict()})

@financial_bp.route('/accounts/<int:account_id>', methods=['DELETE'])
@login_required
def delete_account(account_id):
    account = Account.query.get_or_404(account_id)
    has_entries = JournalEntryLine.query.filter_by(account_id=account_id).first()
    if has_entries:
        return jsonify({'error': 'Cannot delete account with journal entries'}), 400
    db.session.delete(account)
    db.session.commit()
    return jsonify({'message': 'Account deleted'})

# Journal Entries
@financial_bp.route('/journal-entries', methods=['GET'])
@login_required
def list_journal_entries():
    entries = JournalEntry.query.order_by(JournalEntry.entry_date.desc()).all()
    return jsonify({'journal_entries': [je.to_dict() for je in entries]})

@financial_bp.route('/journal-entries/<int:je_id>', methods=['GET'])
@login_required
def get_journal_entry(je_id):
    je = JournalEntry.query.get_or_404(je_id)
    return jsonify({'journal_entry': je.to_dict()})

@financial_bp.route('/journal-entries', methods=['POST'])
@login_required
def create_journal_entry():
    data = request.get_json()
    
    je = JournalEntry(
        entry_number=generate_journal_number(),
        entry_date=data.get('entry_date', date.today()),
        description=data.get('description'),
        reference=data.get('reference')
    )
    
    db.session.add(je)
    db.session.flush()
    
    lines = data.get('lines', [])
    for line_data in lines:
        line = JournalEntryLine(
            journal_entry_id=je.id,
            account_id=line_data.get('account_id'),
            debit=line_data.get('debit', 0),
            credit=line_data.get('credit', 0)
        )
        db.session.add(line)
    
    db.session.commit()
    
    if not je.is_balanced():
        db.session.delete(je)
        db.session.commit()
        return jsonify({'error': 'Journal entry is not balanced'}), 400
    
    return jsonify({'message': 'Journal entry created', 'journal_entry': je.to_dict()}), 201

@financial_bp.route('/journal-entries/<int:je_id>', methods=['DELETE'])
@login_required
def delete_journal_entry(je_id):
    je = JournalEntry.query.get_or_404(je_id)
    db.session.delete(je)
    db.session.commit()
    return jsonify({'message': 'Journal entry deleted'})

# Balance Sheet
@financial_bp.route('/balance-sheet', methods=['GET'])
@login_required
def balance_sheet():
    as_of_date = request.args.get('as_of_date', date.today())
    
    if isinstance(as_of_date, str):
        as_of_date = datetime.strptime(as_of_date, '%Y-%m-%d').date()
    
    assets = db.session.query(
        Account.account_code,
        Account.account_name,
        func.coalesce(func.sum(JournalEntryLine.debit - JournalEntryLine.credit), 0).label('balance')
    ).join(JournalEntryLine, Account.id == JournalEntryLine.account_id
    ).join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id
    ).filter(
        Account.account_type == 'asset',
        JournalEntry.entry_date <= as_of_date
    ).group_by(Account.id, Account.account_code, Account.account_name).all()
    
    liabilities = db.session.query(
        Account.account_code,
        Account.account_name,
        func.coalesce(func.sum(JournalEntryLine.credit - JournalEntryLine.debit), 0).label('balance')
    ).join(JournalEntryLine, Account.id == JournalEntryLine.account_id
    ).join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id
    ).filter(
        Account.account_type == 'liability',
        JournalEntry.entry_date <= as_of_date
    ).group_by(Account.id, Account.account_code, Account.account_name).all()
    
    equity = db.session.query(
        Account.account_code,
        Account.account_name,
        func.coalesce(func.sum(JournalEntryLine.credit - JournalEntryLine.debit), 0).label('balance')
    ).join(JournalEntryLine, Account.id == JournalEntryLine.account_id
    ).join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id
    ).filter(
        Account.account_type == 'equity',
        JournalEntry.entry_date <= as_of_date
    ).group_by(Account.id, Account.account_code, Account.account_name).all()
    
    return jsonify({
        'balance_sheet': {
            'as_of_date': as_of_date.isoformat(),
            'assets': [{'code': a.account_code, 'name': a.account_name, 'balance': float(a.balance)} for a in assets],
            'liabilities': [{'code': l.account_code, 'name': l.account_name, 'balance': float(l.balance)} for l in liabilities],
            'equity': [{'code': e.account_code, 'name': e.account_name, 'balance': float(e.balance)} for e in equity],
            'total_assets': sum(float(a.balance) for a in assets),
            'total_liabilities': sum(float(l.balance) for l in liabilities),
            'total_equity': sum(float(e.balance) for e in equity)
        }
    })

# Income Statement
@financial_bp.route('/income-statement', methods=['GET'])
@login_required
def income_statement():
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date', date.today())
    
    if isinstance(end_date, str):
        end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
    if isinstance(start_date, str):
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    
    revenues = db.session.query(
        Account.account_code,
        Account.account_name,
        func.coalesce(func.sum(JournalEntryLine.credit - JournalEntryLine.debit), 0).label('balance')
    ).join(JournalEntryLine, Account.id == JournalEntryLine.account_id
    ).join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id
    ).filter(
        Account.account_type == 'revenue',
        JournalEntry.entry_date <= end_date
    )
    if start_date:
        revenues = revenues.filter(JournalEntry.entry_date >= start_date)
    revenues = revenues.group_by(Account.id, Account.account_code, Account.account_name).all()
    
    expenses = db.session.query(
        Account.account_code,
        Account.account_name,
        func.coalesce(func.sum(JournalEntryLine.debit - JournalEntryLine.credit), 0).label('balance')
    ).join(JournalEntryLine, Account.id == JournalEntryLine.account_id
    ).join(JournalEntry, JournalEntryLine.journal_entry_id == JournalEntry.id
    ).filter(
        Account.account_type == 'expense',
        JournalEntry.entry_date <= end_date
    )
    if start_date:
        expenses = expenses.filter(JournalEntry.entry_date >= start_date)
    expenses = expenses.group_by(Account.id, Account.account_code, Account.account_name).all()
    
    total_revenue = sum(float(r.balance) for r in revenues)
    total_expense = sum(float(e.balance) for e in expenses)
    
    return jsonify({
        'income_statement': {
            'start_date': start_date.isoformat() if start_date else None,
            'end_date': end_date.isoformat(),
            'revenues': [{'code': r.account_code, 'name': r.account_name, 'amount': float(r.balance)} for r in revenues],
            'expenses': [{'code': e.account_code, 'name': e.account_name, 'amount': float(e.balance)} for e in expenses],
            'total_revenue': total_revenue,
            'total_expense': total_expense,
            'net_income': total_revenue - total_expense
        }
    })
