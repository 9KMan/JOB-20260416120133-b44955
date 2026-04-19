# Decision Intelligence Platform — Specification

## Overview

Enterprise Decision Intelligence Platform combining multi-model AI with ERP modules for data-driven decision-making.

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11 + FastAPI |
| Frontend | React SPA |
| Database | PostgreSQL |
| AI | Multi-model LLM (configurable) |
| Infrastructure | Docker, AWS |
| Auth | JWT + RBAC |

## Module Architecture

### Authentication
- JWT Bearer tokens
- Role-based access control (admin, manager, user)

### Core ERP Modules
- **Financial:** Chart of accounts, double-entry bookkeeping, AP/AR, invoicing
- **Procurement:** Suppliers, purchase orders, price lists
- **Production:** BOM, work orders, scheduling, WIP tracking
- **Sales:** Customers, orders, shipping, returns
- **Reporting:** Dashboard, P&L, aging reports

### AI Decision Engine
- Configurable multi-model LLM backend
- Decision recommendations from operational data
- AWS-ready deployment

## API Structure

```
/api/auth/*
/api/financial/*    (accounts, journal, ap, ar, invoices)
/api/procurement/*  (suppliers, purchase-orders)
/api/production/*   (bom, work-orders, schedules)
/api/sales/*       (customers, orders, shipping)
/api/reporting/*   (dashboard, reports)
/api/ai/*          (decision engine, model config)
```

## Deployment

Docker + docker-compose for local dev. AWS-ready via Dockerfile.
PostgreSQL via docker-compose or AWS RDS.
