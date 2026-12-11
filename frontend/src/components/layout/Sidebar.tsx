import { useTranslation } from 'react-i18next'
import { NavLink, useLocation } from 'react-router-dom'
import { cn } from '@/utils/helpers'
import {
  Building2,
  CreditCard,
  Factory,
  LayoutDashboard,
  Menu,
  Package,
  Settings,
  Truck,
  Users,
  Warehouse,
  ChevronRight,
  X,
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
  },
  {
    id: 'suppliers',
    label: 'nav.suppliers',
    icon: Building2,
    href: '/suppliers',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'accounting', 'viewer'],
  },
  {
    id: 'customers',
    label: 'nav.customers',
    icon: Users,
    href: '/customers',
    roles: ['super_admin', 'admin', 'manager', 'sales', 'accounting', 'viewer'],
  },
  {
    id: 'packaging',
    label: 'nav.packaging',
    icon: Factory,
    href: '/packaging',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'viewer'],
  },
  {
    id: 'deliveries',
    label: 'nav.deliveries',
    icon: Truck,
    href: '/deliveries',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'driver', 'viewer'],
  },
  {
    id: 'warehouse',
    label: 'nav.warehouse',
    icon: Warehouse,
    href: '/warehouse/picking',
    roles: ['super_admin', 'admin', 'manager', 'warehouse', 'viewer'],
  },
  {
    id: 'accounting',
    label: 'nav.accounting',
    icon: CreditCard,
    href: '/accounting',
    roles: ['super_admin', 'admin', 'manager', 'accounting', 'viewer'],
  },
  {
    id: 'settings',
    label: 'nav.settings',
    icon: Settings,
    href: '/settings',
    roles: ['super_admin', 'admin'],
  },
]

export const Sidebar = ({ isOpen, onClose, collapsed = false, onToggleCollapse }: SidebarProps) => {
  const { t } = useTranslation()
  const location = useLocation()
  const { user } = useAuth()

  const isActive = (href: string) =>
    href === '/dashboard' ? location.pathname === href : location.pathname.startsWith(href)

  const filteredNavigation = navigation.filter(item => item.roles.includes(user?.role || ''))

  return (
    <>
      {isOpen && (
        <button
          onClick={onClose}
          className="fixed top-4 left-4 z-50 lg:hidden p-2 rounded-lg bg-white dark:bg-neutral-900 shadow-lg border border-neutral-200 dark:border-neutral-700"
          aria-label={t('nav.close_menu')}
        >
          <X className="w-5 h-5" aria-hidden="true" />
        </button>
      )}

      <aside
        className={cn(
          'fixed inset-y-0 left-0 z-40 bg-white dark:bg-neutral-900 border-r border-neutral-200 dark:border-neutral-700 transition-all duration-200 ease-in-out flex flex-col',
          'lg:translate-x-0',
          isOpen ? 'translate-x-0 w-64' : 'translate-x-[-100%] lg:w-64',
          collapsed && 'w-16 lg:w-16'
        )}
        aria-label={t('nav.main_navigation')}
      >
        <div className="flex items-center justify-between h-16 px-4 border-b border-neutral-200 dark:border-neutral-700">
          <NavLink
            to="/dashboard"
            className={cn('flex items-center gap-2 min-w-0', collapsed && 'justify-center w-full')}
            aria-label="FOUZANA ERP"
          >
            <div className="w-8 h-8 rounded-xl bg-primary-600 flex items-center justify-center flex-shrink-0">
              <Package className="w-5 h-5 text-white" aria-hidden="true" />
            </div>
            {!collapsed && (
              <span className="font-bold text-xl text-neutral-900 dark:text-neutral-100">FOUZANA</span>
            )}
          </NavLink>
          <button
            onClick={onToggleCollapse}
            className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
            aria-label={t(collapsed ? 'nav.expand_menu' : 'nav.collapse_menu')}
          >
            {collapsed
              ? <ChevronRight className="w-5 h-5" aria-hidden="true" />
              : <Menu className="w-5 h-5" aria-hidden="true" />}
          </button>
        </div>

        <nav className="flex-1 overflow-y-auto p-4 space-y-1" aria-label={t('nav.main_menu')}>
          {filteredNavigation.map(item => {
            const active = isActive(item.href)
            return (
              <NavLink
                key={item.id}
                to={item.href}
                onClick={onClose}
                className={cn(
                  'relative flex items-center gap-3 px-3 py-2.5 rounded-xl transition-colors duration-150',
                  'text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800',
                  'hover:text-neutral-900 dark:hover:text-neutral-100',
                  active && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300'
                )}
                title={collapsed ? t(item.label) : undefined}
                aria-current={active ? 'page' : undefined}
              >
                <item.icon className="w-5 h-5 flex-shrink-0" aria-hidden="true" />
                {!collapsed && <span className="truncate">{t(item.label)}</span>}
              </NavLink>
            )
          })}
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
        <button
          type="button"
          className="fixed inset-0 z-30 bg-black/50 lg:hidden"
          onClick={onClose}
          aria-label={t('nav.close_menu')}
        />
      )}
    </>
  )
}
