import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { NavLink, useLocation } from 'react-router-dom'
import { cn } from '@/utils/helpers'
import {
  LayoutDashboard,
  Package,
  Truck,
  Users,
  Factory,
  ShoppingCart,
  FileText,
  CreditCard,
  LifeBuoy,
  Settings,
  ChevronRight,
  ChevronDown,
  Building2,
  Box,
  ClipboardList,
  BarChart2,
  HelpCircle,
  Menu,
  X,
  AlertTriangle,
  Warehouse,
  MapPin,
  Car,
  User,
  Percent,
  Tag,
  Clock,
  Shield,
  Globe,
  Bell,
  Plug,
  Database,
  BookOpen,
  Keyboard,
  Info,
  Scan,
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'

interface SidebarProps {
  isOpen: boolean
  onClose: () => void
  collapsed?: boolean
  onToggleCollapse?: () => void
}

const navigation = [
  {
    id: 'dashboard',
    label: 'nav.dashboard',
    icon: LayoutDashboard,
    href: '/dashboard',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'warehouse', 'accounting', 'driver', 'viewer'],
  },
  {
    id: 'products',
    label: 'nav.products',
    icon: Package,
    href: '/products',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'warehouse', 'viewer'],
    children: [
      { label: 'nav.products_list', href: '/products', icon: Package },
      { label: 'nav.categories', href: '/products/categories', icon: Box },
      { label: 'nav.units', href: '/products/units', icon: ClipboardList },
      { label: 'nav.lots', href: '/products/lots', icon: Package },
      { label: 'nav.low_stock', href: '/products?filter=low_stock', icon: AlertTriangle },
    ],
  },
  {
    id: 'suppliers',
    label: 'nav.suppliers',
    icon: Building2,
    href: '/suppliers',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'accounting', 'viewer'],
    children: [
      { label: 'nav.suppliers_list', href: '/suppliers', icon: Building2 },
      { label: 'nav.purchase_orders', href: '/suppliers/orders', icon: ClipboardList },
      { label: 'nav.purchase_receipts', href: '/suppliers/receipts', icon: Truck },
      { label: 'nav.warehouses', href: '/suppliers/warehouses', icon: Warehouse },
    ],
  },
  {
    id: 'customers',
    label: 'nav.customers',
    icon: Users,
    href: '/customers',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'accounting', 'viewer'],
    children: [
      { label: 'nav.customers_list', href: '/customers', icon: Users },
      { label: 'nav.sales_orders', href: '/customers/orders', icon: ShoppingCart },
      { label: 'nav.invoices', href: '/customers/invoices', icon: FileText },
      { label: 'nav.payments', href: '/customers/payments', icon: CreditCard },
      { label: 'nav.price_lists', href: '/customers/price-lists', icon: BarChart2 },
    ],
  },
  {
    id: 'packaging',
    label: 'nav.packaging',
    icon: Factory,
    href: '/packaging',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'viewer'],
    children: [
      { label: 'nav.bom', href: '/packaging/bom', icon: Factory },
      { label: 'nav.production_orders', href: '/packaging/orders', icon: ClipboardList },
      { label: 'nav.work_centers', href: '/packaging/work-centers', icon: Building2 },
    ],
  },
  {
    id: 'deliveries',
    label: 'nav.deliveries',
    icon: Truck,
    href: '/deliveries',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'driver', 'viewer'],
    children: [
      { label: 'nav.deliveries_list', href: '/deliveries', icon: Truck },
      { label: 'nav.routes', href: '/deliveries/routes', icon: MapPin },
      { label: 'nav.vehicles', href: '/deliveries/vehicles', icon: Car },
      { label: 'nav.drivers', href: '/deliveries/drivers', icon: User },
    ],
  },
  {
    id: 'warehouse',
    label: 'nav.warehouse',
    icon: Warehouse,
    href: '/warehouse/picking',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'viewer'],
    children: [
      { label: 'nav.picking', href: '/warehouse/picking', icon: Scan },
      { label: 'nav.warehouses_list', href: '/suppliers/warehouses', icon: Warehouse },
    ],
  },
  {
    id: 'accounting',
    label: 'nav.accounting',
    icon: CreditCard,
    href: '/accounting',
    roles: ['super_admin', 'admin', 'manager', 'accounting', 'viewer'],
    children: [
      { label: 'nav.chart_of_accounts', href: '/accounting/accounts', icon: BarChart2 },
      { label: 'nav.journal_entries', href: '/accounting/journals', icon: FileText },
      { label: 'nav.invoices', href: '/accounting/invoices', icon: FileText },
      { label: 'nav.payments', href: '/accounting/payments', icon: CreditCard },
      { label: 'nav.reports', href: '/accounting/reports', icon: BarChart2 },
      { label: 'nav.tax', href: '/accounting/tax', icon: Percent },
    ],
  },
  {
    id: 'tickets',
    label: 'nav.tickets',
    icon: LifeBuoy,
    href: '/tickets',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'warehouse', 'accounting', 'viewer'],
    children: [
      { label: 'nav.tickets_list', href: '/tickets', icon: LifeBuoy },
      { label: 'nav.categories', href: '/tickets/categories', icon: Tag },
      { label: 'nav.sla', href: '/tickets/sla', icon: Clock },
    ],
  },
  {
    id: 'settings',
    label: 'nav.settings',
    icon: Settings,
    href: '/settings',
    roles: ['super_admin', 'admin'],
    children: [
      { label: 'nav.profile', href: '/settings/profile', icon: User },
      { label: 'nav.users', href: '/settings/users', icon: Users },
      { label: 'nav.roles', href: '/settings/roles', icon: Shield },
      { label: 'nav.company', href: '/settings/company', icon: Building2 },
      { label: 'nav.localization', href: '/settings/localization', icon: Globe },
      { label: 'nav.notifications', href: '/settings/notifications', icon: Bell },
      { label: 'nav.integrations', href: '/settings/integrations', icon: Plug },
      { label: 'nav.backup', href: '/settings/backup', icon: Database },
    ],
  },
  {
    id: 'help',
    label: 'nav.help',
    icon: HelpCircle,
    href: '/help',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'warehouse', 'accounting', 'driver', 'viewer'],
    children: [
      { label: 'nav.documentation', href: '/help/docs', icon: BookOpen },
      { label: 'nav.shortcuts', href: '/help/shortcuts', icon: Keyboard },
      { label: 'nav.about', href: '/help/about', icon: Info },
    ],
  },
]

export const Sidebar = ({ isOpen, onClose, collapsed = false, onToggleCollapse }: SidebarProps) => {
  const { t } = useTranslation()
  const location = useLocation()
  const { user } = useAuth()
  const [expandedItems, setExpandedItems] = useState<Set<string>>(new Set())

  const filteredNavigation = navigation.filter(item =>
    item.roles.includes(user?.role || '')
  )

  const toggleExpand = (id: string) => {
    setExpandedItems(prev => {
      const next = new Set(prev)
      if (next.has(id)) {
        next.delete(id)
      } else {
        next.add(id)
      }
      return next
    })
  }

  const isActive = (href: string) => {
    if (href === '/dashboard') return location.pathname === '/dashboard'
    return location.pathname.startsWith(href)
  }

  const renderNavItem = (item: typeof navigation[0], depth = 0) => {
    const isExpanded = expandedItems.has(item.id)
    const hasChildren = item.children && item.children.length > 0
    const active = isActive(item.href)

    if (collapsed && depth === 0) {
      return (
        <NavLink
          key={item.id}
          to={item.href}
          onClick={onClose}
          className={cn(
            'relative flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors',
            'text-neutral-600 dark:text-neutral-400',
            'hover:bg-neutral-100 dark:hover:bg-neutral-800 hover:text-neutral-900 dark:hover:text-neutral-100',
            active && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300',
            'group'
          )}
          title={t(item.label)}
          aria-current={active ? 'page' : undefined}
        >
          <item.icon className="w-5 h-5 flex-shrink-0" aria-hidden="true" />
          {!collapsed && <span>{t(item.label)}</span>}
          {hasChildren && !collapsed && (
            <ChevronDown className={cn('ml-auto w-4 h-4 transition-transform', isExpanded && 'rotate-180')} />
          )}
        </NavLink>
      )
    }

    return (
      <div key={item.id}>
        <button
          onClick={() => hasChildren ? toggleExpand(item.id) : onClose()}
          className={cn(
            'w-full flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors',
            'text-neutral-600 dark:text-neutral-400',
            'hover:bg-neutral-100 dark:hover:bg-neutral-800 hover:text-neutral-900 dark:hover:text-neutral-100',
            active && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300',
            depth > 0 && 'pl-8 text-sm'
          )}
          aria-expanded={hasChildren ? isExpanded : undefined}
        >
          <item.icon className="w-5 h-5 flex-shrink-0" aria-hidden="true" />
          <span className="flex-1 text-left">{t(item.label)}</span>
          {hasChildren && (
            <ChevronDown className={cn('w-4 h-4 transition-transform', isExpanded && 'rotate-180')} />
          )}
        </button>
        {hasChildren && isExpanded && (
          <div className="mt-1 space-y-1" role="group" aria-label={t(item.label)}>
            {item.children?.map((child) => (
              <NavLink
                key={child.href}
                to={child.href}
                onClick={onClose}
                className={cn(
                  'flex items-center gap-3 px-3 py-2 rounded-lg transition-colors',
                  'text-neutral-500 dark:text-neutral-400',
                  'hover:bg-neutral-100 dark:hover:bg-neutral-800 hover:text-neutral-900 dark:hover:text-neutral-100',
                  isActive(child.href) && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300',
                  depth > 0 && 'pl-8 text-sm'
                )}
                aria-current={isActive(child.href) ? 'page' : undefined}
              >
                <child.icon className="w-4 h-4 flex-shrink-0" aria-hidden="true" />
                <span>{t(child.label)}</span>
              </NavLink>
            ))}
          </div>
        )}
      </div>
    )
  }

  return (
    <>
      <button
        onClick={onClose}
        className="fixed top-4 left-4 z-50 lg:hidden p-2 rounded-lg bg-white dark:bg-neutral-900 shadow-lg border border-neutral-200 dark:border-neutral-700"
        aria-label="Close sidebar"
      >
        <X className="w-5 h-5" />
      </button>

      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-40 bg-white dark:bg-neutral-900 border-r border-neutral-200 dark:border-neutral-700 transition-all duration-300 ease-in-out flex flex-col',
          'lg:translate-x-0',
          isOpen ? 'translate-x-0 w-64' : 'translate-x-[-100%] lg:w-64',
          collapsed && 'w-16 lg:w-16'
        )}
        aria-label="Main navigation"
      >
        <div className="flex items-center justify-between h-16 px-4 border-b border-neutral-200 dark:border-neutral-700">
          {!collapsed && (
            <NavLink to="/dashboard" className="flex items-center gap-2" aria-label="FOUZANA ERP">
              <div className="w-8 h-8 rounded-xl bg-primary-600 flex items-center justify-center">
                <Package className="w-5 h-5 text-white" />
              </div>
              <span className="font-bold text-xl text-neutral-900 dark:text-neutral-100">FOUZANA</span>
            </NavLink>
          )}
          {collapsed && (
            <NavLink to="/dashboard" className="flex items-center justify-center" aria-label="FOUZANA ERP">
              <div className="w-8 h-8 rounded-xl bg-primary-600 flex items-center justify-center">
                <Package className="w-5 h-5 text-white" />
              </div>
            </NavLink>
          )}
          <button
            onClick={onToggleCollapse}
            className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
            aria-label={collapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {collapsed ? <ChevronRight className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto p-4 space-y-1" role="navigation" aria-label="Main menu">
          {filteredNavigation.map(item => renderNavItem(item))}
        </nav>

        <div className="p-4 border-t border-neutral-200 dark:border-neutral-700">
          {!collapsed && user && (
            <div className="flex items-center gap-3 px-2 py-2 rounded-xl bg-neutral-50 dark:bg-neutral-800/50">
              <div className="w-8 h-8 rounded-full bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center">
                <span className="text-sm font-medium text-primary-700 dark:text-primary-300">
                  {user.full_name?.charAt(0).toUpperCase() || 'U'}
                </span>
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium text-neutral-900 dark:text-neutral-100 truncate">
                  {user.full_name}
                </p>
                <p className="text-xs text-neutral-500 dark:text-neutral-400 capitalize">
                  {t(`roles.${user.role}`) || user.role}
                </p>
              </div>
            </div>
          )}
        </div>
      </aside>

      {isOpen && (
        <div
          className="fixed inset-0 z-30 bg-black/50 lg:hidden"
          onClick={onClose}
          aria-hidden="true"
        />
      )}
    </>
  )
}