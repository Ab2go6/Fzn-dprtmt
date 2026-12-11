# FOUZANA ERP

> **Premium ERP for Food Trading Business** — Multi-language, Multi-currency, Full Traceability

A multi-language ERP application for Moroccan food-trading workflows, including inventory, purchasing, sales, accounting, deliveries, and packaging/production.

**Readiness:** This repository is a development-stage product, not a certified accounting system or a production installer. Validate workflows, permissions, reports, backup/restore, and local legal requirements before relying on it for company records.

**Product Brand:** ARRAOUA (used in packaging/production module)

---

## ✨ Features

### Implemented Areas
- **Inventory & products** — Product catalog, stock movements, lots, and expiry tracking
- **Purchasing & suppliers** — Supplier records, purchase workflows, warehouses, and receipts
- **Customers & sales** — Customer records, orders, invoices, and payments
- **Accounting** — Accounts, journals, and data-backed sales and trial-balance reports
- **Packaging & production** — Bills of materials, work centers, and production orders
- **Deliveries & logistics** — Deliveries, routes, vehicles, and drivers
- **Administration** — Users, roles, permissions, and localization

The presence of a screen or API does not mean every business workflow has been fully verified. Reconcile financial and stock outputs against known company transactions before operational use.

### Technical Overview
- French, Arabic (RTL), and English interfaces
- FastAPI, SQLAlchemy async, and PostgreSQL for shared deployments
- SQLite support for local development
- Role-based access control and audit logging
- React, TypeScript, and Vite frontend

---

## 🏗️ Architecture

```
nexora-erp/
├── backend/                 # FastAPI (Python 3.12+)
│   ├── app/
│   │   ├── api/v1/         # REST endpoints
│   │   ├── core/           # Config, DB, Security, i18n, Exceptions
│   │   ├── models/         # SQLAlchemy 2.0 async models
│   │   ├── schemas/        # Pydantic v2 validation
│   │   ├── services/       # Business logic
│   │   └── main.py         # FastAPI app
│   ├── alembic/            # Migrations
│   ├── requirements.txt
│   └── run_backend.py      # Startup script
├── frontend/               # React 18 + TypeScript + Vite
│   ├── src/
│   │   ├── components/     # UI components + Layout
│   │   ├── pages/          # Page components
│   │   ├── contexts/       # React contexts (Auth, Theme, Language)
│   │   ├── services/       # API client (TanStack Query)
│   │   ├── hooks/          # Custom hooks
│   │   ├── utils/          # Helpers, validation
│   │   ├── i18n/           # Translations (FR/AR/EN)
│   │   ├── styles/         # Tailwind + Design system
│   │   ├── App.tsx         # Routes
│   │   └── main.tsx        # Entry
│   ├── package.json
│   └── run_frontend.py     # Startup script
├── start.sh                # Linux/macOS quick start
├── start.bat               # Windows quick start
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.11+**
- **Node.js 18+**
- **pnpm** (recommended) or npm/yarn
- **Git**

### Local development (Linux/macOS)
```bash
git clone https://github.com/Ab2go6/Fzn-dprtmt.git
cd Fzn-dprtmt
chmod +x start.sh
./start.sh
```

The Windows development launcher is `start.bat`. These launchers are for development on one machine; they are not production installers.

### Local development (Windows)
```cmd
git clone https://github.com/Ab2go6/Fzn-dprtmt.git
cd Fzn-dprtmt
start.bat
```

The launchers apply database migrations and run development servers. For manual setup, install backend dependencies from `backend/requirements.txt`, run `alembic upgrade head` from `backend/`, then run the frontend with `npm install` and `npm run dev` from `frontend/`.

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # Edit if needed
alembic upgrade head
python -m uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
pnpm install              # or npm install
cp .env.example .env      # Edit if needed
pnpm dev                  # or npm run dev
```

---

## 🌐 Access Points

| Service | URL | Credentials |
|---------|-----|-------------|
| **Frontend** | http://localhost:5173 | Create the first administrator; there are no default credentials |
| **Backend API** | http://localhost:8000 | — |
| **API Docs (Swagger)** | http://localhost:8000/docs | — |
| **Health Check** | http://localhost:8000/health | — |

---

## 🗄️ Database

### Development (SQLite)
SQLite is the default for local, single-user development. It is not the recommended database for a shared company deployment.

### Production (PostgreSQL)
```bash
# .env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/nexora_erp
```
Run migrations:
```bash
alembic upgrade head
```

### Provision administrator and seed reference data
```bash
cd backend
python -m app.bootstrap_admin
python init_db.py
```
The first command interactively creates a super administrator. The second seeds units, categories, accounts, and work centers. Never share administrator credentials.

---

## 📦 Shared office deployment (Docker Compose)

Use one reliable, always-on office host with PostgreSQL; colleagues access the app in a browser. **Do not deploy the current frontend build yet:** `npm run build` presently fails TypeScript checks and the frontend must be corrected first. Once that blocker is resolved, copy `.env.example` to `.env`, set a long random `SECRET_KEY` and a URL-safe `POSTGRES_PASSWORD`, then start the services:

```bash
cp .env.example .env
# Edit .env and set POSTGRES_PASSWORD and SECRET_KEY
docker compose up -d --build
docker compose exec backend python -m app.bootstrap_admin
docker compose exec backend python init_db.py
```

Open `http://<office-host>:8080` (or the configured `FOUZANA_HTTP_PORT`). The Compose setup exposes the web frontend only; backend and database remain on an internal Docker network. **Do not expose the HTTP port directly to the public internet.** Configure HTTPS through a trusted reverse proxy before remote access. Take regular database backups and test restores before storing live company data.

This Compose configuration is a deployment foundation, not a managed installer or backup solution. Confirm the host's power, network, update, access-control, and recovery arrangements with your IT administrator.

---

## 🔧 Configuration

### Backend (.env)
```env
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=<at-least-32-random-characters>
CORS_ORIGINS=["https://erp.yourdomain.com"]
DEFAULT_LANGUAGE=fr
DEFAULT_TIMEZONE=Africa/Casablanca
DEFAULT_CURRENCY=MAD
```
Password-reset email delivery is not configured; the endpoint returns `503` rather than claiming that a reset email was sent. Configure and test a real mail provider before enabling that workflow.

### Frontend (.env)
```env
VITE_API_URL=https://erp.yourdomain.com/api/v1
VITE_APP_TITLE=FOUZANA ERP
VITE_DEFAULT_LANGUAGE=fr
VITE_DEFAULT_CURRENCY=MAD
```

---

## 👥 Roles & Permissions

| Role | Description | Key Permissions |
|------|-------------|-----------------|
| `super_admin` | Full system access | All permissions |
| `admin` | Company administration | Users, settings, all modules |
| `manager` | Department management | Read/write assigned modules |
| `sales` | Sales operations | Customers, orders, invoices |
| `warehouse` | Inventory & logistics | Products, stock, deliveries |
| `accounting` | Financial operations | Accounting, invoices, payments |
| `driver` | Delivery execution | Assigned deliveries, routes |
| `viewer` | Read-only access | Dashboard, reports |

---

## 🌍 Localization

### Supported Languages
- **French (fr)** — Default, complete
- **Arabic (ar)** — RTL support, complete
- **English (en)** — Complete

### Adding a Language
1. Copy `frontend/src/i18n/fr.ts` to `frontend/src/i18n/{lang}.ts`
2. Translate all keys
3. Add to `frontend/src/i18n/index.ts`
4. Add to `LanguageContext.tsx` language list

### RTL Support
Automatic for Arabic:
- Layout direction flips
- Icons mirror where appropriate
- Form inputs align right
- Navigation adapts

---

## 🧪 Development

### Backend Commands
```bash
cd backend
# Run tests
pytest
# Create migration
alembic revision --autogenerate -m "description"
# Apply migrations
alembic upgrade head
# Seed database
python init_db.py
```

### Frontend Commands
```bash
cd frontend
# Dev server
pnpm dev
# Type check and production build
npm run build
# Lint
npm run lint
# Preview build
npm run preview
```

### Code Style
- **Backend**: Ruff, Black, MyPy
- **Frontend**: ESLint, Prettier, TypeScript strict

---

## 📁 Project Structure Details

### Backend Models
```
app/models/
├── base.py              # Base classes, mixins
├── user.py              # User, Role, Permission, RefreshToken
├── product.py           # Product, Category, Unit, Variant, BOM
├── supplier.py          # Supplier, PO, Receipt, Warehouse
├── customer.py          # Customer, SO, Invoice, Payment, Delivery
├── accounting.py        # Account, Journal, Invoice, Payment
├── packaging.py         # BOM, ProductionOrder, WorkCenter
├── deliveries.py        # Delivery, Route, Vehicle, Driver
└── audit.py             # AuditLog, SystemLog, Notification
```

### Frontend Pages
```
src/pages/
├── Login.tsx            # Authentication
├── Dashboard.tsx        # KPIs, charts, activity
├── Products.tsx         # Product catalog
├── Suppliers.tsx        # Suppliers, POs, Receipts
├── Customers.tsx        # Customers, Orders, Invoices
├── Accounting.tsx       # Accounts, Journals, Reports
├── Packaging.tsx        # BOMs, Production, Work Centers
├── Deliveries.tsx       # Deliveries, Routes, Vehicles, Drivers
└── Settings.tsx         # 10-tab settings panel
```

---

## 🐛 Troubleshooting

### Backend won't start
- Check Python version: `python --version` (needs 3.11+)
- Check port 8000 free: `lsof -i :8000`
- Verify .env exists and DATABASE_URL is valid

### Frontend won't start
- Check Node version: `node --version` (needs 18+)
- Clear cache: `pnpm store prune && rm -rf node_modules && pnpm install`
- Check port 5173 free

### Database errors
- Run migrations: `alembic upgrade head`
- Check SQLite file permissions
- For PostgreSQL: verify connection string and database exists

### CORS errors
- Verify `CORS_ORIGINS` in backend .env includes frontend URL
- Check no trailing slashes in origins

### Arabic/RTL issues
- Ensure `dir="rtl"` on html element (handled by LanguageContext)
- Check font supports Arabic (Noto Sans Arabic loaded)

---

## 📄 License

MIT License — Free for commercial use

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

---

## 📞 Support

- **Issues**: GitHub Issues
- **Documentation**: This README + `/docs` endpoint
- **API Reference**: http://localhost:8000/docs

---

## 🎯 Roadmap

- [ ] PDF generation for invoices/delivery notes
- [ ] Email/SMS notifications
- [ ] Mobile app (React Native)
- [ ] Advanced reporting & BI
- [ ] Multi-company support
- [ ] EDI integration
- [ ] AI-powered demand forecasting

---

**Built with ❤️ for Moroccan food trading businesses**

*FOUZANA ERP — Connecting every department, one platform*