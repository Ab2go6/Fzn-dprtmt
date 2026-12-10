#!/usr/bin/env python3
"""
FOUZANA ERP - Database Initialization Script
Run with: python init_db.py
Populates database with seed data: units, categories, default admin, etc.
"""

import asyncio
import sys
from pathlib import Path
from decimal import Decimal

# Add backend to path
BACKEND_DIR = Path(__file__).parent
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import AsyncSessionLocal, init_db
from app.core.security import get_password_hash
from app.models.user import User, UserRole, UserStatus, Permission
from app.models.product import Category, Unit, ProductType, ProductStatus
from app.models.supplier import Supplier, SupplierStatus, SupplierType, PaymentTerms as SupplierPaymentTerms, Warehouse
from app.models.customer import Customer, CustomerStatus, CustomerType, PaymentTerms as CustomerPaymentTerms
from app.models.accounting import Account, AccountType, JournalStatus
from app.models.packaging import WorkCenter, BOMStatus


async def seed_admin(db: AsyncSession) -> str:
    """Create default admin user and return their ID"""
    existing = await db.execute(select(User).where(User.username == "admin"))
    admin = existing.scalar_one_or_none()
    if not admin:
        admin = User(
            username="admin",
            email="admin@fouzana.com",
            full_name="Administrateur FOUZANA",
            hashed_password=get_password_hash("Admin123!"),
            role=UserRole.ADMIN,
            status=UserStatus.ACTIVE,
            is_superuser=True,
            language="fr",
            timezone="Africa/Casablanca",
        )
        db.add(admin)
        await db.flush()
    await db.commit()
    print("✅ Admin user seeded")
    return str(admin.id)


async def seed_units(db: AsyncSession):
    """Create default units of measure"""
    units = [
        {"code": "KG", "name_fr": "Kilogramme", "name_ar": "كيلوغرام", "name_en": "Kilogram", "symbol_fr": "kg", "symbol_ar": "كغ", "symbol_en": "kg", "is_base_unit": True, "precision": 3},
        {"code": "G", "name_fr": "Gramme", "name_ar": "غرام", "name_en": "Gram", "symbol_fr": "g", "symbol_ar": "غ", "symbol_en": "g", "is_base_unit": False, "precision": 2},
        {"code": "TON", "name_fr": "Tonne", "name_ar": "طن", "name_en": "Tonne", "symbol_fr": "t", "symbol_ar": "ط", "symbol_en": "t", "is_base_unit": False, "precision": 3},
        {"code": "L", "name_fr": "Litre", "name_ar": "لتر", "name_en": "Liter", "symbol_fr": "L", "symbol_ar": "ل", "symbol_en": "L", "is_base_unit": True, "precision": 2},
        {"code": "ML", "name_fr": "Millilitre", "name_ar": "مليلتر", "name_en": "Milliliter", "symbol_fr": "ml", "symbol_ar": "مل", "symbol_en": "ml", "is_base_unit": False, "precision": 1},
        {"code": "M3", "name_fr": "Mètre cube", "name_ar": "متر مكعب", "name_en": "Cubic meter", "symbol_fr": "m³", "symbol_ar": "م³", "symbol_en": "m³", "is_base_unit": False, "precision": 3},
        {"code": "PCS", "name_fr": "Pièce(s)", "name_ar": "قطعة", "name_en": "Piece(s)", "symbol_fr": "pcs", "symbol_ar": "ق", "symbol_en": "pcs", "is_base_unit": True, "precision": 0},
        {"code": "BOX", "name_fr": "Boîte", "name_ar": "صندوق", "name_en": "Box", "symbol_fr": "box", "symbol_ar": "ص", "symbol_en": "box", "is_base_unit": False, "precision": 0},
        {"code": "CTN", "name_fr": "Carton", "name_ar": "كرتون", "name_en": "Carton", "symbol_fr": "ctn", "symbol_ar": "كر", "symbol_en": "ctn", "is_base_unit": False, "precision": 0},
        {"code": "BAG", "name_fr": "Sac", "name_ar": "كيس", "name_en": "Bag", "symbol_fr": "bag", "symbol_ar": "ك", "symbol_en": "bag", "is_base_unit": False, "precision": 0},
        {"code": "BTL", "name_fr": "Bouteille", "name_ar": "زجاجة", "name_en": "Bottle", "symbol_fr": "btl", "symbol_ar": "ز", "symbol_en": "btl", "is_base_unit": False, "precision": 0},
        {"code": "JAR", "name_fr": "Bocal", "name_ar": "مرطبان", "name_en": "Jar", "symbol_fr": "jar", "symbol_ar": "م", "symbol_en": "jar", "is_base_unit": False, "precision": 0},
        {"code": "M", "name_fr": "Mètre", "name_ar": "متر", "name_en": "Meter", "symbol_fr": "m", "symbol_ar": "م", "symbol_en": "m", "is_base_unit": True, "precision": 2},
        {"code": "CM", "name_fr": "Centimètre", "name_ar": "سنتيمتر", "name_en": "Centimeter", "symbol_fr": "cm", "symbol_ar": "سم", "symbol_en": "cm", "is_base_unit": False, "precision": 1},
    ]

    for unit_data in units:
        existing = await db.execute(select(Unit).where(Unit.code == unit_data["code"]))
        if not existing.scalar_one_or_none():
            unit = Unit(**unit_data)
            db.add(unit)

    await db.commit()
    print("✅ Units seeded")


async def seed_categories(db: AsyncSession):
    """Create default product categories"""
    categories = [
        {"code": "COF", "name_fr": "Café", "name_ar": "قهوة", "name_en": "Coffee", "description_fr": "Grains de café, café moulu, café soluble", "parent_id": None, "sort_order": 1},
        {"code": "BEA", "name_fr": "Légumineuses", "name_ar": "بقوليات", "name_en": "Beans & Legumes", "description_fr": "Haricots, lentilles, pois chiches, fèves", "parent_id": None, "sort_order": 2},
        {"code": "SPI", "name_fr": "Épices", "name_ar": "توابل", "name_en": "Spices", "description_fr": "Épices pures, mélanges d'épices, herbes aromatiques", "parent_id": None, "sort_order": 3},
        {"code": "DFR", "name_fr": "Fruits secs", "name_ar": "فواكه مجففة", "name_en": "Dried Fruits", "description_fr": "Dattes, figues, abricots, raisins, pruneaux", "parent_id": None, "sort_order": 4},
        {"code": "OIL", "name_fr": "Huile d'olive", "name_ar": "زيت الزيتون", "name_en": "Olive Oil", "description_fr": "Huile d'olive vierge extra, vierge, raffinée", "parent_id": None, "sort_order": 5},
        {"code": "HON", "name_fr": "Miel", "name_ar": "عسل", "name_en": "Honey", "description_fr": "Miel naturel, miel de fleurs, miel de thym", "parent_id": None, "sort_order": 6},
        {"code": "NUT", "name_fr": "Fruits à coque", "name_ar": "مكسرات", "name_en": "Nuts", "description_fr": "Amandes, noix, noisettes, pistaches, noix de cajou", "parent_id": None, "sort_order": 7},
        {"code": "TEA", "name_fr": "Thé et infusions", "name_ar": "شاي وأعشاب", "name_en": "Tea & Herbal", "description_fr": "Thé vert, thé noir, infusions, tisanes", "parent_id": None, "sort_order": 8},
        {"code": "PAC", "name_fr": "Emballages", "name_ar": "تغليف", "name_en": "Packaging", "description_fr": "Bocaux, bouteilles, sacs, boîtes, étiquettes", "parent_id": None, "sort_order": 9},
        {"code": "OTH", "name_fr": "Autres", "name_ar": "أخرى", "name_en": "Others", "description_fr": "Produits divers", "parent_id": None, "sort_order": 10},
    ]

    # First pass - create parent categories
    cat_map = {}
    for cat_data in categories:
        existing = await db.execute(select(Category).where(Category.code == cat_data["code"]))
        existing_cat = existing.scalar_one_or_none()
        if not existing_cat:
            cat = Category(**cat_data)
            db.add(cat)
            await db.flush()
            cat_map[cat_data["code"]] = cat.id
        else:
            cat_map[cat_data["code"]] = existing_cat.id

    # Sub-categories for Coffee
    coffee_subs = [
        {"code": "COF-BEA", "name_fr": "Café en grains", "name_ar": "قهوة حبوب", "name_en": "Whole Bean Coffee", "parent_id": cat_map.get("COF")},
        {"code": "COF-GRO", "name_fr": "Café moulu", "name_ar": "قهوة مطحونة", "name_en": "Ground Coffee", "parent_id": cat_map.get("COF")},
        {"code": "COF-INS", "name_fr": "Café instantané", "name_ar": "قهوة فورية", "name_en": "Instant Coffee", "parent_id": cat_map.get("COF")},
        {"code": "COF-CAP", "name_fr": "Capsules/Dosettes", "name_ar": "كبسولات", "name_en": "Capsules/Pods", "parent_id": cat_map.get("COF")},
    ]

    # Sub-categories for Spices
    spice_subs = [
        {"code": "SPI-WHO", "name_fr": "Épices entières", "name_ar": "توابل صحيحة", "name_en": "Whole Spices", "parent_id": cat_map.get("SPI")},
        {"code": "SPI-GRO", "name_fr": "Épices moulues", "name_ar": "توابل مطحونة", "name_en": "Ground Spices", "parent_id": cat_map.get("SPI")},
        {"code": "SPI-MIX", "name_fr": "Mélanges d'épices", "name_ar": "خلطات توابل", "name_en": "Spice Blends", "parent_id": cat_map.get("SPI")},
        {"code": "SPI-HER", "name_fr": "Herbes aromatiques", "name_ar": "أعشاب عطرية", "name_en": "Herbs", "parent_id": cat_map.get("SPI")},
    ]

    # Sub-categories for Dried Fruits
    df_subs = [
        {"code": "DFR-DAT", "name_fr": "Dattes", "name_ar": "تمر", "name_en": "Dates", "parent_id": cat_map.get("DFR")},
        {"code": "DFR-FIG", "name_fr": "Figues", "name_ar": "تين", "name_en": "Figs", "parent_id": cat_map.get("DFR")},
        {"code": "DFR-APR", "name_fr": "Abricots", "name_ar": "مشمش", "name_en": "Apricots", "parent_id": cat_map.get("DFR")},
        {"code": "DFR-RAI", "name_fr": "Raisins secs", "name_ar": "زبيب", "name_en": "Raisins", "parent_id": cat_map.get("DFR")},
    ]

    # Sub-categories for Olive Oil
    oil_subs = [
        {"code": "OIL-EVO", "name_fr": "Vierge extra", "name_ar": "بكر ممتاز", "name_en": "Extra Virgin", "parent_id": cat_map.get("OIL")},
        {"code": "OIL-VIR", "name_fr": "Vierge", "name_ar": "بكر", "name_en": "Virgin", "parent_id": cat_map.get("OIL")},
        {"code": "OIL-REF", "name_fr": "Raffinée", "name_ar": "مكرر", "name_en": "Refined", "parent_id": cat_map.get("OIL")},
    ]

    all_subs = coffee_subs + spice_subs + df_subs + oil_subs
    for cat_data in all_subs:
        if cat_data["parent_id"]:
            existing = await db.execute(select(Category).where(Category.code == cat_data["code"]))
            if not existing.scalar_one_or_none():
                cat = Category(**cat_data, sort_order=1)
                db.add(cat)

    await db.commit()
    print("✅ Categories seeded")


async def seed_accounting(db: AsyncSession):
    """Create default chart of accounts (Moroccan standard)"""
    accounts = [
        # Assets
        {"code": "10", "name_fr": "Capitaux propres", "name_ar": "رؤوس الأموال", "name_en": "Equity", "account_type": "equity", "currency": "MAD"},
        {"code": "101", "name_fr": "Capital", "name_ar": "رأس المال", "name_en": "Capital", "account_type": "equity", "parent_id": None, "currency": "MAD"},
        {"code": "1011", "name_fr": "Capital souscrit", "name_ar": "رأس المال المساهم", "name_en": "Subscribed Capital", "account_type": "equity", "parent_id": None, "currency": "MAD"},
        {"code": "104", "name_fr": "Réserves", "name_ar": "احتياطيات", "name_en": "Reserves", "account_type": "equity", "currency": "MAD"},
        {"code": "108", "name_fr": "Report à nouveau", "name_ar": "ترحيل", "name_en": "Retained Earnings", "account_type": "equity", "currency": "MAD"},
        {"code": "12", "name_fr": "Résultat de l'exercice", "name_ar": "نتيجة التمرين", "name_en": "Current Year Result", "account_type": "equity", "currency": "MAD"},

        # Fixed Assets
        {"code": "21", "name_fr": "Immobilisations incorporelles", "name_ar": "أصول غير مادية", "name_en": "Intangible Assets", "account_type": "asset", "currency": "MAD"},
        {"code": "211", "name_fr": "Frais d'établissement", "name_ar": "مصاريف التأسيس", "name_en": "Setup Costs", "account_type": "asset", "currency": "MAD"},
        {"code": "213", "name_fr": "Logiciels", "name_ar": "برمجيات", "name_en": "Software", "account_type": "asset", "currency": "MAD"},
        {"code": "22", "name_fr": "Immobilisations corporelles", "name_ar": "أصول مادية", "name_en": "Tangible Assets", "account_type": "asset", "currency": "MAD"},
        {"code": "221", "name_fr": "Terrains", "name_ar": "أراضي", "name_en": "Land", "account_type": "asset", "currency": "MAD"},
        {"code": "222", "name_fr": "Constructions", "name_ar": "مباني", "name_en": "Buildings", "account_type": "asset", "currency": "MAD"},
        {"code": "223", "name_fr": "Installations techniques", "name_ar": "تركيبات تقنية", "name_en": "Technical Installations", "account_type": "asset", "currency": "MAD"},
        {"code": "224", "name_fr": "Matériel de transport", "name_ar": "معدات نقل", "name_en": "Transport Equipment", "account_type": "asset", "currency": "MAD"},
        {"code": "225", "name_fr": "Mobilier et matériel de bureau", "name_ar": "أثاث ومعدات مكتبية", "name_en": "Office Furniture & Equipment", "account_type": "asset", "currency": "MAD"},

        # Current Assets
        {"code": "3", "name_fr": "Stocks", "name_ar": "مخزونات", "name_en": "Inventory", "account_type": "asset", "currency": "MAD"},
        {"code": "31", "name_fr": "Matières premières", "name_ar": "مواد أولية", "name_en": "Raw Materials", "account_type": "asset", "currency": "MAD"},
        {"code": "32", "name_fr": "Matières consommables", "name_ar": "مواد مستهلكة", "name_en": "Consumables", "account_type": "asset", "currency": "MAD"},
        {"code": "33", "name_fr": "Produits en cours", "name_ar": "منتجات قيد التنفيذ", "name_en": "Work in Progress", "account_type": "asset", "currency": "MAD"},
        {"code": "34", "name_fr": "Produits finis", "name_ar": "منتجات تامة", "name_en": "Finished Goods", "account_type": "asset", "currency": "MAD"},
        {"code": "35", "name_fr": "Marchandises", "name_ar": "بضائع", "name_en": "Merchandise", "account_type": "asset", "currency": "MAD"},
        {"code": "37", "name_fr": "Emballages", "name_ar": "تغليف", "name_en": "Packaging", "account_type": "asset", "currency": "MAD"},

        {"code": "4", "name_fr": "Créances", "name_ar": "ديون", "name_en": "Receivables", "account_type": "asset", "currency": "MAD"},
        {"code": "411", "name_fr": "Clients", "name_ar": "عملاء", "name_en": "Customers", "account_type": "asset", "currency": "MAD"},
        {"code": "4111", "name_fr": "Clients - Marchandises", "name_ar": "عملاء - بضائع", "name_en": "Customers - Goods", "account_type": "asset", "currency": "MAD"},
        {"code": "4112", "name_fr": "Clients - Services", "name_ar": "عملاء - خدمات", "name_en": "Customers - Services", "account_type": "asset", "currency": "MAD"},
        {"code": "4118", "name_fr": "Clients douteux", "name_ar": "عملاء مشكوك فيهم", "name_en": "Doubtful Customers", "account_type": "asset", "currency": "MAD"},
        {"code": "412", "name_fr": "Fournisseurs - Avances", "name_ar": "موردين - سلفيات", "name_en": "Suppliers - Advances", "account_type": "asset", "currency": "MAD"},
        {"code": "413", "name_fr": "Personnel - Créances", "name_ar": "أفراد - ديون", "name_en": "Staff Receivables", "account_type": "asset", "currency": "MAD"},
        {"code": "416", "name_fr": "État - TVA déductible", "name_ar": "الدولة - ضريبة قابلة للخصم", "name_en": "State - VAT Deductible", "account_type": "asset", "currency": "MAD"},
        {"code": "418", "name_fr": "Autres créances", "name_ar": "ديون أخرى", "name_en": "Other Receivables", "account_type": "asset", "currency": "MAD"},

        {"code": "5", "name_fr": "Valeurs de placement et disponibilités", "name_ar": "قيم موضوعة وتوفر", "name_en": "Investments & Cash", "account_type": "asset", "currency": "MAD"},
        {"code": "512", "name_fr": "Banque", "name_ar": "بنك", "name_en": "Bank", "account_type": "asset", "currency": "MAD"},
        {"code": "513", "name_fr": "Caisse", "name_ar": "صندوق", "name_en": "Cash", "account_type": "asset", "currency": "MAD"},
        {"code": "514", "name_fr": "Virements en cours", "name_ar": "تحويلات جارية", "name_en": "Transfers in Progress", "account_type": "asset", "currency": "MAD"},
        {"code": "515", "name_fr": "Chèques à encaisser", "name_ar": "شيكات للتحصيل", "name_en": "Checks to Collect", "account_type": "asset", "currency": "MAD"},

        # Liabilities
        {"code": "16", "name_fr": "Emprunts et dettes assimilées", "name_ar": "قروض وديون مشابهة", "name_en": "Loans", "account_type": "liability", "currency": "MAD"},
        {"code": "161", "name_fr": "Emprunts", "name_ar": "قروض", "name_en": "Loans", "account_type": "liability", "currency": "MAD"},
        {"code": "162", "name_fr": "Dettes de crédit-bail", "name_ar": "ديون تأجير", "name_en": "Lease Debts", "account_type": "liability", "currency": "MAD"},

        {"code": "40", "name_fr": "Fournisseurs", "name_ar": "موردين", "name_en": "Suppliers", "account_type": "liability", "currency": "MAD"},
        {"code": "401", "name_fr": "Fournisseurs - Marchandises", "name_ar": "موردين - بضائع", "name_en": "Suppliers - Goods", "account_type": "liability", "currency": "MAD"},
        {"code": "402", "name_fr": "Fournisseurs - Services", "name_ar": "موردين - خدمات", "name_en": "Suppliers - Services", "account_type": "liability", "currency": "MAD"},
        {"code": "408", "name_fr": "Fournisseurs - Factures non parvenues", "name_ar": "موردين - فواتير غير واردة", "name_en": "Suppliers - Unreceived Invoices", "account_type": "liability", "currency": "MAD"},

        {"code": "42", "name_fr": "Personnel - Dettes", "name_ar": "أفراد - ديون", "name_en": "Staff Payables", "account_type": "liability", "currency": "MAD"},
        {"code": "421", "name_fr": "Personnel - Salaires", "name_ar": "أفراد - رواتب", "name_en": "Staff - Salaries", "account_type": "liability", "currency": "MAD"},
        {"code": "422", "name_fr": "Personnel - Charges sociales", "name_ar": "أفراد - أعباء اجتماعية", "name_en": "Staff - Social Charges", "account_type": "liability", "currency": "MAD"},

        {"code": "43", "name_fr": "État - Impôts et taxes", "name_ar": "الدولة - ضرائب", "name_en": "State - Taxes", "account_type": "liability", "currency": "MAD"},
        {"code": "431", "name_fr": "TVA collectée", "name_ar": "ضريبة محصلة", "name_en": "VAT Collected", "account_type": "liability", "currency": "MAD"},
        {"code": "432", "name_fr": "IR - Prélèvement à la source", "name_ar": "ضريبة دخل - خصم من المنبع", "name_en": "Income Tax - Withholding", "account_type": "liability", "currency": "MAD"},
        {"code": "437", "name_fr": "Autres impôts et taxes", "name_ar": "ضرائب أخرى", "name_en": "Other Taxes", "account_type": "liability", "currency": "MAD"},
        {"code": "438", "name_fr": "CNSS", "name_ar": "الصندوق الوطني للضمان الاجتماعي", "name_en": "CNSS", "account_type": "liability", "currency": "MAD"},

        {"code": "44", "name_fr": "Autres dettes", "name_ar": "ديون أخرى", "name_en": "Other Payables", "account_type": "liability", "currency": "MAD"},
        {"code": "441", "name_fr": "Associés - Comptes courants", "name_ar": "شركاء - حسابات جارية", "name_en": "Partners - Current Accounts", "account_type": "liability", "currency": "MAD"},
        {"code": "445", "name_fr": "État - Subventions", "name_ar": "الدولة - إعانات", "name_en": "State - Grants", "account_type": "liability", "currency": "MAD"},

        # Revenue
        {"code": "70", "name_fr": "Ventes de marchandises", "name_ar": "مبيعات بضائع", "name_en": "Merchandise Sales", "account_type": "revenue", "currency": "MAD"},
        {"code": "701", "name_fr": "Ventes produits finis", "name_ar": "مبيعات منتجات تامة", "name_en": "Finished Goods Sales", "account_type": "revenue", "currency": "MAD"},
        {"code": "702", "name_fr": "Ventes services", "name_ar": "مبيعات خدمات", "name_en": "Service Sales", "account_type": "revenue", "currency": "MAD"},
        {"code": "706", "name_fr": "Ventes emballages", "name_ar": "مبيعات تغليف", "name_en": "Packaging Sales", "account_type": "revenue", "currency": "MAD"},
        {"code": "709", "name_fr": "Rabais, remises, ristournes", "name_ar": "خصومات", "name_en": "Discounts", "account_type": "revenue", "currency": "MAD"},

        {"code": "71", "name_fr": "Production stockée", "name_ar": "إنتاج مخزن", "name_en": "Stored Production", "account_type": "revenue", "currency": "MAD"},
        {"code": "713", "name_fr": "Variation stocks produits finis", "name_ar": "تغير مخزون منتجات تامة", "name_en": "FG Stock Variation", "account_type": "revenue", "currency": "MAD"},
        {"code": "714", "name_fr": "Variation stocks en cours", "name_ar": "تغير مخزون قيد التنفيذ", "name_en": "WIP Stock Variation", "account_type": "revenue", "currency": "MAD"},

        {"code": "75", "name_fr": "Autres produits de gestion", "name_ar": "منتجات إدارة أخرى", "name_en": "Other Operating Revenue", "account_type": "revenue", "currency": "MAD"},
        {"code": "751", "name_fr": "Produits accessoires", "name_ar": "منتجات ثانوية", "name_en": "Ancillary Revenue", "account_type": "revenue", "currency": "MAD"},
        {"code": "758", "name_fr": "Reprises sur amortissements", "name_ar": "استرجاع إهلاكات", "name_en": "Depreciation Reversals", "account_type": "revenue", "currency": "MAD"},

        {"code": "76", "name_fr": "Produits financiers", "name_ar": "منتجات مالية", "name_en": "Financial Revenue", "account_type": "revenue", "currency": "MAD"},
        {"code": "761", "name_fr": "Intérêts perçus", "name_ar": "فوائد مستلمة", "name_en": "Interest Received", "account_type": "revenue", "currency": "MAD"},
        {"code": "764", "name_fr": "Produits cessions VMP", "name_ar": "منتجات تفويت قيم موضوعة", "name_en": "Investment Disposal Gains", "account_type": "revenue", "currency": "MAD"},

        {"code": "77", "name_fr": "Produits exceptionnels", "name_ar": "منتجات استثنائية", "name_en": "Exceptional Revenue", "account_type": "revenue", "currency": "MAD"},
        {"code": "771", "name_fr": "Produits cessions immobilisations", "name_ar": "منتجات تفويت أصول", "name_en": "Asset Disposal Gains", "account_type": "revenue", "currency": "MAD"},

        # Expenses
        {"code": "60", "name_fr": "Achats de marchandises", "name_ar": "مشتريات بضائع", "name_en": "Merchandise Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "601", "name_fr": "Achats matières premières", "name_ar": "مشتريات مواد أولية", "name_en": "Raw Material Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "602", "name_fr": "Achats fournitures", "name_ar": "مشتريات لوازم", "name_en": "Supply Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "603", "name_fr": "Variation stocks marchandises", "name_ar": "تغير مخزون بضائع", "name_en": "Merchandise Stock Variation", "account_type": "expense", "currency": "MAD"},
        {"code": "604", "name_fr": "Achats emballages", "name_ar": "مشتريات تغليف", "name_en": "Packaging Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "605", "name_fr": "Achats études et prestations", "name_ar": "مشتريات دراسات", "name_en": "Study/Service Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "606", "name_fr": "Achats non stockés", "name_ar": "مشتريات غير مخزنة", "name_en": "Non-stocked Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "607", "name_fr": "Achats marchandises revendues", "name_ar": "مشتريات بضائع معادة", "name_en": "Resale Merchandise", "account_type": "expense", "currency": "MAD"},
        {"code": "608", "name_fr": "Rabais obtenus", "name_ar": "خصومات محصل عليها", "name_en": "Discounts Received", "account_type": "expense", "currency": "MAD"},
        {"code": "609", "name_fr": "Frais accessoires achats", "name_ar": "مصاريف إضافية مشتريات", "name_en": "Purchase Incidental Costs", "account_type": "expense", "currency": "MAD"},

        {"code": "61", "name_fr": "Services extérieurs", "name_ar": "خدمات خارجية", "name_en": "External Services", "account_type": "expense", "currency": "MAD"},
        {"code": "611", "name_fr": "Sous-traitance", "name_ar": "مقاولات فرعية", "name_en": "Subcontracting", "account_type": "expense", "currency": "MAD"},
        {"code": "612", "name_fr": "Loyer", "name_ar": "إيجار", "name_en": "Rent", "account_type": "expense", "currency": "MAD"},
        {"code": "613", "name_fr": "Maintenance et réparations", "name_ar": "صيانة وإصلاح", "name_en": "Maintenance & Repairs", "account_type": "expense", "currency": "MAD"},
        {"code": "614", "name_fr": "Assurances", "name_ar": "تأمين", "name_en": "Insurance", "account_type": "expense", "currency": "MAD"},
        {"code": "615", "name_fr": "Documentation", "name_ar": "توثيق", "name_en": "Documentation", "account_type": "expense", "currency": "MAD"},
        {"code": "616", "name_fr": "Frais de personnel ext.", "name_ar": "مصاريف أفراد خارجيين", "name_en": "External Staff Costs", "account_type": "expense", "currency": "MAD"},
        {"code": "617", "name_fr": "Publicité, publications", "name_ar": "إعلان ونشر", "name_en": "Advertising", "account_type": "expense", "currency": "MAD"},
        {"code": "618", "name_fr": "Transports", "name_ar": "نقل", "name_en": "Transport", "account_type": "expense", "currency": "MAD"},
        {"code": "619", "name_fr": "Frais divers", "name_ar": "مصاريف متنوعة", "name_en": "Miscellaneous", "account_type": "expense", "currency": "MAD"},

        {"code": "62", "name_fr": "Autres services extérieurs", "name_ar": "خدمات خارجية أخرى", "name_en": "Other External Services", "account_type": "expense", "currency": "MAD"},
        {"code": "621", "name_fr": "Rémunérations intermédiaires", "name_ar": "تعويضات وسطاء", "name_en": "Intermediary Fees", "account_type": "expense", "currency": "MAD"},
        {"code": "622", "name_fr": "Honoraires", "name_ar": "أتعاب", "name_en": "Professional Fees", "account_type": "expense", "currency": "MAD"},
        {"code": "623", "name_fr": "Publicité", "name_ar": "إعلان", "name_en": "Advertising", "account_type": "expense", "currency": "MAD"},
        {"code": "624", "name_fr": "Transports sur achats", "name_ar": "نقل على المشتريات", "name_en": "Transport on Purchases", "account_type": "expense", "currency": "MAD"},
        {"code": "625", "name_fr": "Déplacements, missions", "name_ar": "تنقلات ومهام", "name_en": "Travel", "account_type": "expense", "currency": "MAD"},
        {"code": "626", "name_fr": "Frais postaux et télécom", "name_ar": "بريد واتصالات", "name_en": "Post & Telecom", "account_type": "expense", "currency": "MAD"},
        {"code": "627", "name_fr": "Services bancaires", "name_ar": "خدمات بنكية", "name_en": "Banking Services", "account_type": "expense", "currency": "MAD"},
        {"code": "628", "name_fr": "Frais divers", "name_ar": "مصاريف متنوعة", "name_en": "Miscellaneous", "account_type": "expense", "currency": "MAD"},

        {"code": "63", "name_fr": "Impôts et taxes", "name_ar": "ضرائب", "name_en": "Taxes", "account_type": "expense", "currency": "MAD"},
        {"code": "631", "name_fr": "Impôts directs", "name_ar": "ضرائب مباشرة", "name_en": "Direct Taxes", "account_type": "expense", "currency": "MAD"},
        {"code": "633", "name_fr": "Taxes indirectes", "name_ar": "ضرائب غير مباشرة", "name_en": "Indirect Taxes", "account_type": "expense", "currency": "MAD"},
        {"code": "635", "name_fr": "Taxes sur salaires", "name_ar": "ضرائب على الرواتب", "name_en": "Payroll Taxes", "account_type": "expense", "currency": "MAD"},
        {"code": "637", "name_fr": "Pénalités fiscales", "name_ar": "غرامات ضريبية", "name_en": "Tax Penalties", "account_type": "expense", "currency": "MAD"},

        {"code": "64", "name_fr": "Charges de personnel", "name_ar": "أعباء أفراد", "name_en": "Personnel Costs", "account_type": "expense", "currency": "MAD"},
        {"code": "641", "name_fr": "Salaires", "name_ar": "رواتب", "name_en": "Salaries", "account_type": "expense", "currency": "MAD"},
        {"code": "642", "name_fr": "Charges sociales", "name_ar": "أعباء اجتماعية", "name_en": "Social Charges", "account_type": "expense", "currency": "MAD"},
        {"code": "643", "name_fr": "Autres charges personnel", "name_ar": "أعباء أفراد أخرى", "name_en": "Other Staff Costs", "account_type": "expense", "currency": "MAD"},

        {"code": "65", "name_fr": "Autres charges de gestion", "name_ar": "أعباء إدارة أخرى", "name_en": "Other Operating Expenses", "account_type": "expense", "currency": "MAD"},
        {"code": "651", "name_fr": "Frais direction", "name_ar": "مصاريف إدارة", "name_en": "Management Fees", "account_type": "expense", "currency": "MAD"},
        {"code": "653", "name_fr": "Dotations aux amortissements", "name_ar": "مخصصات إهلاك", "name_en": "Depreciation", "account_type": "expense", "currency": "MAD"},
        {"code": "654", "name_fr": "Dotations aux provisions", "name_ar": "مخصصات احتياطيات", "name_en": "Provisions", "account_type": "expense", "currency": "MAD"},

        {"code": "66", "name_fr": "Charges financières", "name_ar": "أعباء مالية", "name_en": "Financial Expenses", "account_type": "expense", "currency": "MAD"},
        {"code": "661", "name_fr": "Intérêts payés", "name_ar": "فوائد مدفوعة", "name_en": "Interest Paid", "account_type": "expense", "currency": "MAD"},
        {"code": "664", "name_fr": "Pertes cessions VMP", "name_ar": "خسائر تفويت قيم موضوعة", "name_en": "Investment Disposal Losses", "account_type": "expense", "currency": "MAD"},
        {"code": "665", "name_fr": "Escomptes accordés", "name_ar": "خصومات ممنوحة", "name_en": "Discounts Granted", "account_type": "expense", "currency": "MAD"},
        {"code": "666", "name_fr": "Différences de change", "name_ar": "فروقات صرف", "name_en": "Exchange Differences", "account_type": "expense", "currency": "MAD"},

        {"code": "67", "name_fr": "Charges exceptionnelles", "name_ar": "أعباء استثنائية", "name_en": "Exceptional Expenses", "account_type": "expense", "currency": "MAD"},
        {"code": "671", "name_fr": "Charges cessions immobilisations", "name_ar": "أعباء تفويت أصول", "name_en": "Asset Disposal Losses", "account_type": "expense", "currency": "MAD"},
        {"code": "675", "name_fr": "Pénalités", "name_ar": "غرامات", "name_en": "Penalties", "account_type": "expense", "currency": "MAD"},

        {"code": "68", "name_fr": "Dotations aux amortissements", "name_ar": "مخصصات إهلاك", "name_en": "Depreciation", "account_type": "expense", "currency": "MAD"},
        {"code": "681", "name_fr": "Dotations aux amortissements", "name_ar": "مخصصات إهلاك", "name_en": "Depreciation", "account_type": "expense", "currency": "MAD"},
    ]

    # Build parent map first
    code_to_id = {}
    for acc_data in accounts:
        existing = await db.execute(select(Account).where(Account.code == acc_data["code"]))
        existing_acc = existing.scalar_one_or_none()
        if not existing_acc:
            # Find parent
            parent_code = None
            if len(acc_data["code"]) > 2:
                # Try to find parent by removing last digit
                for i in range(len(acc_data["code"]) - 1, 1, -1):
                    potential = acc_data["code"][:i]
                    if potential in code_to_id:
                        parent_code = potential
                        break

            parent_id = code_to_id.get(parent_code) if parent_code else None
            # parent_id is a UUID object, but column expects string (UUID(as_uuid=False))
            if parent_id is not None:
                parent_id = str(parent_id)

            acc = Account(
                code=acc_data["code"],
                name_fr=acc_data["name_fr"],
                name_ar=acc_data["name_ar"],
                name_en=acc_data["name_en"],
                account_type=acc_data["account_type"],
                currency=acc_data["currency"],
                parent_id=parent_id,
            )
            db.add(acc)
            await db.flush()
            code_to_id[acc_data["code"]] = acc.id
        else:
            code_to_id[acc_data["code"]] = existing_acc.id

    await db.commit()
    print("✅ Chart of Accounts seeded")


async def seed_work_centers(db: AsyncSession, admin_id: str):
    """Create default work centers"""
    work_centers = [
        {"code": "WC-01", "name_fr": "Ligne de conditionnement café", "name_ar": "خط تعبئة القهوة", "name_en": "Coffee Packaging Line", "description_fr": "Ligne automatisée pour café grains et moulu", "description_ar": "", "description_en": "", "capacity_per_hour": 500, "cost_per_hour": 150.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-02", "name_fr": "Ligne de conditionnement épices", "name_ar": "خط تعبئة التوابل", "name_en": "Spice Packaging Line", "description_fr": "Ligne pour épices en bocaux et sachets", "description_ar": "", "description_en": "", "capacity_per_hour": 300, "cost_per_hour": 120.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-03", "name_fr": "Ligne huile d'olive", "name_ar": "خط زيت الزيتون", "name_en": "Olive Oil Line", "description_fr": "Remplissage bouteilles et bidons huile", "description_ar": "", "description_en": "", "capacity_per_hour": 200, "cost_per_hour": 180.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-04", "name_fr": "Atelier miel", "name_ar": "ورشة العسل", "name_en": "Honey Workshop", "description_fr": "Mise en pots manuelle et semi-auto", "description_ar": "", "description_en": "", "capacity_per_hour": 100, "cost_per_hour": 80.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-05", "name_fr": "Ligne fruits secs", "name_ar": "خط الفواكه المجففة", "name_en": "Dried Fruit Line", "description_fr": "Conditionnement dattes, figues, etc.", "description_ar": "", "description_en": "", "capacity_per_hour": 250, "cost_per_hour": 100.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-06", "name_fr": "Contrôle qualité", "name_ar": "مراقبة الجودة", "name_en": "Quality Control", "description_fr": "Laboratoire analyses et contrôles", "description_ar": "", "description_en": "", "capacity_per_hour": 50, "cost_per_hour": 200.0, "is_active": True, "created_by": admin_id},
        {"code": "WC-07", "name_fr": "Entrepôt expédition", "name_ar": "مستودع الشحن", "name_en": "Shipping Warehouse", "description_fr": "Préparation commandes et chargement", "description_ar": "", "description_en": "", "capacity_per_hour": 1000, "cost_per_hour": 50.0, "is_active": True, "created_by": admin_id},
    ]

    for wc_data in work_centers:
        existing = await db.execute(select(WorkCenter).where(WorkCenter.code == wc_data["code"]))
        if not existing.scalar_one_or_none():
            wc = WorkCenter(**wc_data)
            db.add(wc)

    await db.commit()
    print("✅ Work centers seeded")


async def seed_sample_data(db: AsyncSession):
    """Create sample suppliers, customers, and products"""
    # This would be more extensive in a real scenario
    print("✅ Sample data structure ready (extend as needed)")


async def main():
    print("=" * 50)
    print("   FOUZANA ERP - Database Initialization")
    print("=" * 50)

    await init_db()
    print("✅ Database initialized")

    async with AsyncSessionLocal() as db:
        print("\n🌱 Seeding reference data...")

        await seed_units(db)
        await seed_categories(db)
        await seed_accounting(db)
        admin_id = await seed_admin(db)
        await seed_work_centers(db, admin_id)
        await seed_sample_data(db)

    print("\n" + "=" * 50)
    print("✅ Database seeding complete!")
    print("=" * 50)
    print("\nDefault admin: admin / Admin123!")


if __name__ == "__main__":
    asyncio.run(main())