# FOUZANA ERP

> **Premium ERP for Food Trading Business** — Multi-language, Multi-currency, Full Traceability

A comprehensive ERP system designed for Moroccan food trading companies dealing in coffee, beans, spices, dried fruits, olive oil, honey, and similar products. Connects all departments: inventory/stock with lot/expiry tracking, purchasing/supplier management, sales/customer orders, accounting/financials, deliveries/logistics, packaging/production (BOM), and ticketing.

**Product Brand:** ARRAOUA (used in packaging/production module)

---

## ✨ Features

### Core Modules
- **📦 Inventory & Products** — Categories, variants, units, lot/expiry tracking, multi-unit conversions, stock movements
- **🏭 Purchasing & Suppliers** — Supplier management, purchase orders, receipts, warehouses, supplier prices
- **👥 Customers & Sales** — Customer management, addresses, contacts, price lists, sales orders, invoices, payments
- **💰 Accounting & Finance** — Chart of accounts (Moroccan standard), journal entries, invoices, payments, financial reports
- **📦 Packaging & Production** — Bill of Materials (BOM), production orders, work centers, cost tracking
- **🚚 Deliveries & Logistics** — Delivery management, routes, vehicles, drivers, proof of delivery
- **⚙️ Settings & Administration** — Users, roles, permissions, localization, company settings

### Technical Highlights
- **🌍 Multi-language** — French, Arabic (RTL), English with react-i18next
- **💱 Multi-currency** — Native MAD support with exchange rates
- **🎨 Premium UX** — Dark/light/system themes, command palette (⌘K), keyboard shortcuts, animations
- **🔐 RBAC** — 8 roles, 30+ permissions (super_admin, admin, manager, sales, warehouse, accounting, driver, viewer)
- **📊 Audit Trail** — Full audit logging on all entities
- **🗑️ Soft Deletes** — Recoverable deletions everywhere
- **📱 Responsive** — Works on desktop, tablet, mobile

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

### Option 1: One-Command Start (Linux/macOS)
```bash
git clone <your-repo>
cd nexora-erp
chmod +x start.sh
./start.sh
```

### Option 2: One-Command Start (Windows)
```cmd
git clone <your-repo>
cd nexora-erp
start.bat
```

### Option 3: Manual Start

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
| **Frontend** | http://localhost:5173 | admin / Admin123! |
| **Backend API** | http://localhost:8000 | — |
| **API Docs (Swagger)** | http://localhost:8000/docs | — |
| **Health Check** | http://localhost:8000/health | — |

---

## 🗄️ Database

### Development (SQLite - Default)
Zero-configuration, file-based at `backend/nexora.db`

### Production (PostgreSQL)
```bash
# .env
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/nexora_erp
```
Run migrations:
```bash
alembic upgrade head
```

### Seed Reference Data
```bash
cd backend
python init_db.py
```
Creates: Units, Categories, Chart of Accounts (Moroccan standard), Work Centers, Default Admin

---

## 📦 Deployment (On-Premise)

### Using Native Processes (No Docker)

**Backend Service** (systemd example):
```ini
# /etc/systemd/system/fouzana-backend.service
[Unit]
Description=FOUZANA ERP Backend
After=network.target postgresql.service

[Service]
Type=exec
User=fouzana
WorkingDirectory=/opt/fouzana-erp/backend
Environment=PATH=/opt/fouzana-erp/backend/venv/bin
ExecStart=/opt/fouzana-erp/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always

[Install]
WantedBy=multi-user.target
```

**Frontend** (Nginx + Static Files):
```bash
cd frontend
pnpm build
# Copy dist/ to /var/www/nexora
```

```nginx
# /etc/nginx/sites-available/nexora
server {
    listen 80;
    server_name erp.yourdomain.com;
    root /var/www/nexora;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🔧 Configuration

### Backend (.env)
```env
ENVIRONMENT=production
DEBUG=false
DATABASE_URL=postgresql+asyncpg://...
SECRET_KEY=your-32-char-min-secret-key
CORS_ORIGINS=["https://erp.yourdomain.com"]
DEFAULT_LANGUAGE=fr
DEFAULT_TIMEZONE=Africa/Casablanca
DEFAULT_CURRENCY=MAD
SMTP_HOST=smtp.yourprovider.com
SMTP_PORT=587
SMTP_USER=...
SMTP_PASSWORD=...
REDIS_URL=redis://localhost:6379/0
```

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
# Type check
pnpm typecheck
# Lint
pnpm lint
# Build
pnpm build
# Preview build
pnpm preview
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