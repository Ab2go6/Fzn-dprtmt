import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { cn, formatCurrency, formatNumber, formatRelativeTime } from '@/utils/helpers'
import { api } from '@/services/api'
import { Card, CardHeader, CardTitle, CardContent, Badge, Avatar } from '@/components/ui'
import {
  Package,
  Users,
  ShoppingCart,
  CreditCard,
  Truck,
  AlertTriangle,
  Clock,
  TrendingUp,
  TrendingDown,
  Minus,
  MoreHorizontal,
} from 'lucide-react'

interface StatsData {
  total_products: number
  low_stock_products: number
  total_suppliers: number
  total_customers: number
  pending_orders: number
  pending_deliveries: number
  overdue_invoices: number
  total_revenue_mtd: number
  total_purchases_mtd: number
  cash_flow: number
}

interface RecentActivity {
  id: string
  type: 'sale' | 'purchase' | 'delivery' | 'payment' | 'ticket' | 'stock'
  title: string
  description: string
  amount?: number
  currency?: string
  created_at: string
  user: { full_name: string; avatar?: string }
  metadata?: Record<string, any>
}

interface TopProduct {
  id: string
  name_fr: string
  name_ar: string
  name_en: string
  sku: string
  total_sold: number
  revenue: number
}

interface ChartDataPoint {
  date: string
  revenue: number
  purchases: number
  orders: number
}

export const Dashboard = () => {
  const { t, i18n } = useTranslation()
  const isRTL = i18n.language === 'ar'

  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => api.get<StatsData>('/dashboard/stats'),
  })

  const { data: activities, isLoading: activitiesLoading } = useQuery({
    queryKey: ['dashboard-activities'],
    queryFn: () => api.get<RecentActivity[]>('/dashboard/recent-activity', { params: { limit: 10 } }),
  })

  const { data: topProducts, isLoading: topProductsLoading } = useQuery({
    queryKey: ['dashboard-top-products'],
    queryFn: () => api.get<TopProduct[]>('/dashboard/top-products', { params: { limit: 5 } }),
  })

  const { data: chartData, isLoading: chartLoading } = useQuery({
    queryKey: ['dashboard-chart'],
    queryFn: () => api.get<ChartDataPoint[]>('/dashboard/chart-data', { params: { days: 30 } }),
  })

  const statCards = [
    {
      key: 'products',
      label: t('dashboard.total_products') || 'Total Products',
      value: stats?.total_products || 0,
      icon: Package,
      color: 'bg-blue-500',
      bgColor: 'bg-blue-50 dark:bg-blue-900/20',
      trend: stats ? { value: 5, label: t('dashboard.vs_last_month') } : undefined,
    },
    {
      key: 'low_stock',
      label: t('dashboard.low_stock') || 'Low Stock Alerts',
      value: stats?.low_stock_products || 0,
      icon: AlertTriangle,
      color: 'bg-amber-500',
      bgColor: 'bg-amber-50 dark:bg-amber-900/20',
      variant: 'warning' as const,
    },
    {
      key: 'suppliers',
      label: t('dashboard.total_suppliers') || 'Active Suppliers',
      value: stats?.total_suppliers || 0,
      icon: Users,
      color: 'bg-green-500',
      bgColor: 'bg-green-50 dark:bg-green-900/20',
    },
    {
      key: 'customers',
      label: t('dashboard.total_customers') || 'Active Customers',
      value: stats?.total_customers || 0,
      icon: Users,
      color: 'bg-purple-500',
      bgColor: 'bg-purple-50 dark:bg-purple-900/20',
    },
    {
      key: 'pending_orders',
      label: t('dashboard.pending_orders') || 'Pending Orders',
      value: stats?.pending_orders || 0,
      icon: ShoppingCart,
      color: 'bg-blue-500',
      bgColor: 'bg-blue-50 dark:bg-blue-900/20',
    },
    {
      key: 'pending_deliveries',
      label: t('dashboard.pending_deliveries') || 'Pending Deliveries',
      value: stats?.pending_deliveries || 0,
      icon: Truck,
      color: 'bg-orange-500',
      bgColor: 'bg-orange-50 dark:bg-orange-900/20',
    },
    {
      key: 'overdue_invoices',
      label: t('dashboard.overdue_invoices') || 'Overdue Invoices',
      value: stats?.overdue_invoices || 0,
      icon: Clock,
      color: 'bg-red-500',
      bgColor: 'bg-red-50 dark:bg-red-900/20',
      variant: 'danger' as const,
    },
    {
      key: 'cash_flow',
      label: t('dashboard.cash_flow') || 'Cash Flow (MTD)',
      value: formatCurrency(stats?.cash_flow || 0),
      icon: CreditCard,
      color: stats && stats.cash_flow >= 0 ? 'bg-emerald-500' : 'bg-red-500',
      bgColor: stats && stats.cash_flow >= 0 ? 'bg-emerald-50 dark:bg-emerald-900/20' : 'bg-red-50 dark:bg-red-900/20',
      isCurrency: true,
    },
  ]

  const activityIcons: Record<string, React.ComponentType<{ className?: string }>> = {
    sale: ShoppingCart,
    purchase: Package,
    delivery: Truck,
    payment: CreditCard,
    ticket: AlertTriangle,
    stock: Package,
  }

  const activityColors: Record<string, string> = {
    sale: 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300',
    purchase: 'bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300',
    delivery: 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-300',
    payment: 'bg-emerald-100 dark:bg-emerald-900/30 text-emerald-700 dark:text-emerald-300',
    ticket: 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300',
    stock: 'bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300',
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('dashboard.title') || 'Dashboard'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('dashboard.subtitle') || 'Overview of your business performance'}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant="success" dot>{t('dashboard.live') || 'Live'}</Badge>
          <span className="text-sm text-neutral-500 dark:text-neutral-400">
            {t('dashboard.last_updated') || 'Last updated'} {formatRelativeTime(new Date())}
          </span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-8 gap-4">
        {statCards.map((stat, index) => (
          <Card key={stat.key} className={cn(stat.variant === 'warning' && 'border-amber-200 dark:border-amber-800', stat.variant === 'danger' && 'border-red-200 dark:border-red-800')}>
            <CardContent className="p-6">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm font-medium text-neutral-500 dark:text-neutral-400">{stat.label}</p>
                  <p className={cn(
                    'mt-2 font-bold',
                    stat.isCurrency ? 'text-2xl' : 'text-3xl',
                    'text-neutral-900 dark:text-neutral-100'
                  )}>
                    {stat.value}
                  </p>
                  {stat.trend && (
                    <div className="mt-2 flex items-center gap-1 text-sm">
                      <TrendingUp className="w-4 h-4 text-green-500" />
                      <span className="text-green-600 dark:text-green-400 font-medium">{stat.trend.value}%</span>
                      <span className="text-neutral-500 dark:text-neutral-400">{stat.trend.label}</span>
                    </div>
                  )}
                </div>
                <div className={cn('p-3 rounded-xl', stat.bgColor)}>
                  <stat.icon className={cn('w-6 h-6', stat.color)} />
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Charts & Tables Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Revenue Chart */}
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle>
              {t('dashboard.revenue_overview') || 'Revenue Overview'}
              <span className="text-sm font-normal text-neutral-500 dark:text-neutral-400 ml-2">
                (30 {t('common.days') || 'days'})
              </span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {chartLoading ? (
              <div className="h-64 flex items-center justify-center">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" />
              </div>
            ) : (
              <div className="h-64" style={{ position: 'relative' }}>
                <RevenueChart data={chartData || []} />
              </div>
            )}
          </CardContent>
        </Card>

        {/* Quick Actions */}
        <Card>
          <CardHeader>
            <CardTitle>{t('dashboard.quick_actions') || 'Quick Actions'}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-2">
              <QuickAction
                icon={ShoppingCart}
                label={t('dashboard.new_sale') || 'New Sale'}
                href="/customers/orders/new"
                color="bg-green-500"
              />
              <QuickAction
                icon={Package}
                label={t('dashboard.new_purchase') || 'New Purchase'}
                href="/suppliers/orders/new"
                color="bg-blue-500"
              />
              <QuickAction
                icon={Package}
                label={t('dashboard.new_product') || 'New Product'}
                href="/products/new"
                color="bg-purple-500"
              />
              <QuickAction
                icon={Users}
                label={t('dashboard.new_customer') || 'New Customer'}
                href="/customers/new"
                color="bg-orange-500"
              />
              <QuickAction
                icon={Truck}
                label={t('dashboard.new_delivery') || 'New Delivery'}
                href="/deliveries/new"
                color="bg-indigo-500"
              />
              <QuickAction
                icon={AlertTriangle}
                label={t('dashboard.new_ticket') || 'New Ticket'}
                href="/tickets/new"
                color="bg-red-500"
              />
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Recent Activity & Top Products */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Activity */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>{t('dashboard.recent_activity') || 'Recent Activity'}</CardTitle>
            <a href="/activity" className="text-sm text-primary-600 hover:text-primary-700">
              {t('common.view_all') || 'View all'}
            </a>
          </CardHeader>
          <CardContent>
            {activitiesLoading ? (
              <div className="space-y-4">
                {[1, 2, 3].map(i => (
                  <div key={i} className="animate-pulse flex items-center gap-4">
                    <div className="w-10 h-10 rounded-full bg-neutral-200 dark:bg-neutral-700" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 bg-neutral-200 dark:bg-neutral-700 rounded w-3/4" />
                      <div className="h-3 bg-neutral-200 dark:bg-neutral-700 rounded w-1/2" />
                    </div>
                  </div>
                ))}
              </div>
            ) : activities?.length === 0 ? (
              <div className="text-center py-8">
                <Package className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
                <p className="text-neutral-500 dark:text-neutral-400">
                  {t('dashboard.no_activity') || 'No recent activity'}
                </p>
              </div>
            ) : (
              <div className="space-y-4">
                {activities?.map((activity) => (
                  <ActivityItem
                    key={activity.id}
                    activity={activity}
                    activityIcons={activityIcons}
                    activityColors={activityColors}
                    t={t}
                    formatRelativeTime={formatRelativeTime}
                  />
                ))}
              </div>
            )}
          </CardContent>
        </Card>

        {/* Top Products */}
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <CardTitle>{t('dashboard.top_products') || 'Top Selling Products'}</CardTitle>
            <a href="/products?sort=sales" className="text-sm text-primary-600 hover:text-primary-700">
              {t('common.view_all') || 'View all'}
            </a>
          </CardHeader>
          <CardContent>
            {topProductsLoading ? (
              <div className="space-y-4">
                {[1, 2, 3].map(i => (
                  <div key={i} className="animate-pulse flex items-center gap-4">
                    <div className="w-10 h-10 rounded-lg bg-neutral-200 dark:bg-neutral-700" />
                    <div className="flex-1 space-y-2">
                      <div className="h-4 bg-neutral-200 dark:bg-neutral-700 rounded w-3/4" />
                      <div className="h-3 bg-neutral-200 dark:bg-neutral-700 rounded w-1/2" />
                    </div>
                  </div>
                ))}
              </div>
            ) : topProducts?.length === 0 ? (
              <div className="text-center py-8">
                <Package className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
                <p className="text-neutral-500 dark:text-neutral-400">
                  {t('dashboard.no_sales_data') || 'No sales data yet'}
                </p>
              </div>
            ) : (
              <div className="space-y-3">
                {topProducts?.map((product, index) => (
                  <div key={product.id} className="flex items-center gap-3">
                    <span className={cn(
                      'w-6 h-6 rounded-full flex items-center justify-center text-xs font-bold',
                      index === 0 ? 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300' :
                      index === 1 ? 'bg-neutral-100 text-neutral-700 dark:bg-neutral-700 dark:text-neutral-300' :
                      index === 2 ? 'bg-amber-50 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300' :
                      'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300'
                    )}>
                      {index + 1}
                    </span>
                    <div className="flex-1 min-w-0">
                      <p className="text-sm font-medium text-neutral-900 dark:text-neutral-100 truncate">
                        {product.name_fr}
                      </p>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        SKU: {product.sku}
                      </p>
                    </div>
                    <div className="text-right">
                      <p className="text-sm font-semibold text-neutral-900 dark:text-neutral-100">
                        {formatNumber(product.total_sold)} {t('common.units') || 'units'}
                      </p>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        {formatCurrency(product.revenue)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

// Revenue Chart Component using SVG
const RevenueChart = ({ data }: { data: ChartDataPoint[] }) => {
  if (!data.length) return null

  const width = '100%'
  const height = 256
  const padding = { top: 20, right: 30, bottom: 40, left: 60 }
  const chartWidth = `calc(100% - ${padding.left + padding.right}px)`
  const chartHeight = height - padding.top - padding.bottom

  const maxRevenue = Math.max(...data.map(d => d.revenue), 1)
  const maxPurchases = Math.max(...data.map(d => d.purchases), 1)
  const maxValue = Math.max(maxRevenue, maxPurchases)

  const xScale = (index: number) => (index / (data.length - 1)) * (width === '100%' ? 1 : 0)
  const yScale = (value: number) => chartHeight - (value / maxValue) * chartHeight

  const revenuePath = data.map((d, i) => {
    const x = (i / (data.length - 1)) * 100
    const y = (1 - d.revenue / maxValue) * 100
    return `${x}%,${y}%`
  }).join(' ')

  const purchasesPath = data.map((d, i) => {
    const x = (i / (data.length - 1)) * 100
    const y = (1 - d.purchases / maxValue) * 100
    return `${x}%,${y}%`
  }).join(' ')

  return (
    <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="w-full h-full" role="img" aria-label="Revenue chart">
      <defs>
        <linearGradient id="revenueGradient" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#3b82f6" stopOpacity="0.3" />
          <stop offset="100%" stopColor="#3b82f6" stopOpacity="0" />
        </linearGradient>
        <linearGradient id="purchasesGradient" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#ef4444" stopOpacity="0.3" />
          <stop offset="100%" stopColor="#ef4444" stopOpacity="0" />
        </linearGradient>
      </defs>
      {/* Grid lines */}
      <g stroke="#e5e7eb" strokeWidth="0.5" className="dark:stroke-neutral-700">
        {[0, 25, 50, 75, 100].map(y => (
          <line key={y} x1="0" y1={y} x2="100" y2={y} />
        ))}
      </g>
      {/* Revenue Area */}
      <path
        d={`M${revenuePath} L100,100 L0,100 Z`}
        fill="url(#revenueGradient)"
      />
      {/* Purchases Area */}
      <path
        d={`M${purchasesPath} L100,100 L0,100 Z`}
        fill="url(#purchasesGradient)"
      />
      {/* Revenue Line */}
      <path
        d={`M${revenuePath}`}
        stroke="#3b82f6"
        strokeWidth="1.5"
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
      {/* Purchases Line */}
      <path
        d={`M${purchasesPath}`}
        stroke="#ef4444"
        strokeWidth="1.5"
        fill="none"
        strokeLinecap="round"
        strokeLinejoin="round"
        strokeDasharray="5,5"
      />
    </svg>
  )
}

interface QuickActionProps {
  icon: React.ComponentType<{ className?: string }>
  label: string
  href: string
  color: string
}

const QuickAction = ({ icon: Icon, label, href, color }: QuickActionProps) => (
  <a
    href={href}
    className="flex items-center gap-3 p-3 rounded-xl hover:bg-neutral-50 dark:hover:bg-neutral-800 transition-colors group"
  >
    <div className={cn('p-2 rounded-lg text-white', color)}>
      <Icon className="w-5 h-5" />
    </div>
    <span className="text-sm font-medium text-neutral-700 dark:text-neutral-300 group-hover:text-primary-600 dark:group-hover:text-primary-400">
      {label}
    </span>
  </a>
)

interface ActivityItemProps {
  activity: RecentActivity
  activityIcons: Record<string, React.ComponentType<{ className?: string }>>
  activityColors: Record<string, string>
  t: (key: string) => string
  formatRelativeTime: (date: string | Date) => string
}

const ActivityItem = ({ activity, activityIcons, activityColors, t, formatRelativeTime }: ActivityItemProps) => {
  const Icon = activityIcons[activity.type] || Package
  const colorClass = activityColors[activity.type] || activityColors.stock

  return (
    <div className="flex items-start gap-3">
      <div className={cn('p-2 rounded-lg flex-shrink-0', colorClass)}>
        <Icon className="w-4 h-4" />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-neutral-900 dark:text-neutral-100">
          {activity.title}
        </p>
        <p className="text-xs text-neutral-500 dark:text-neutral-400 mt-0.5">
          {activity.description}
        </p>
        <div className="flex items-center gap-2 mt-1">
          <Avatar name={activity.user.full_name} size="xs" />
          <span className="text-xs text-neutral-500 dark:text-neutral-400">
            {activity.user.full_name}
          </span>
          <span className="text-xs text-neutral-400">·</span>
          <span className="text-xs text-neutral-500 dark:text-neutral-400">
            {formatRelativeTime(activity.created_at)}
          </span>
          {activity.amount && (
            <>
              <span className="text-xs text-neutral-400">·</span>
              <span className="text-xs font-medium text-primary-600 dark:text-primary-400">
                {activity.amount > 0 ? '+' : ''}{activity.amount} {activity.currency || 'MAD'}
              </span>
            </>
          )}
        </div>
      </div>
    </div>
  )
}