# Decision Intelligence Platform

AI-powered decision intelligence platform with multi-model AI integration, FastAPI backend, React frontend, and enterprise-grade ERP modules.

## Tech Stack

- **Backend:** Python 3.11 + FastAPI
- **Frontend:** React (SPA)
- **Database:** PostgreSQL
- **AI:** Multi-model LLM integration (OpenAI, Anthropic, local)
- **Infrastructure:** Docker, AWS-ready
- **Auth:** JWT with role-based access

## Modules

| Module | Description |
|--------|-------------|
| Financial | Chart of accounts, journal entries, AP/AR, invoicing |
| Procurement | Supplier management, purchase orders |
| Production | BOM, work orders, scheduling |
| Sales | Customer management, sales orders |
| Reporting | Dashboard, analytics, P&L, aging reports |

## Quick Start

```bash
pip install -r requirements.txt
python run.py
docker-compose up --build
```

## Structure

```
app/
  models/        SQLAlchemy models
  modules/       Feature modules (auth, financial, procurement, production, sales, reporting)
  static/        CSS, JS assets
  templates/     HTML templates
  config.py      Flask configuration
run.py           Application entry point
tests/           pytest test suite
```
