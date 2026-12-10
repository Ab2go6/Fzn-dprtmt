import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Card, CardHeader, CardTitle, CardContent, Badge, Tabs, TabPanel } from '@/components/ui'
import {
  Plus,
  Factory,
  ClipboardList,
  Building2,
  Box,
  RefreshCw,
  Search,
  Filter,
  Eye,
  Edit,
  MoreHorizontal,
  Download,
} from 'lucide-react'

interface BOM {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  product_id: string
  product?: { name_fr: string; sku: string }
  version: string
  is_active: boolean
  total_cost: number
  items_count: number
  created_at: string
}

interface ProductionOrder {
  id: string
  code: string
  bom_id: string
  bom?: { name_fr: string; code: string }
  quantity: number
  produced_quantity: number
  status: string
  priority: string
  start_date: string | null
  end_date: string | null
  created_at: string
}

interface WorkCenter {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  description_fr: string | null
  capacity_per_hour: number
  cost_per_hour: number
  is_active: boolean
}

export const Packaging = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const isRTL = i18n.language === 'ar'
  const [activeTab, setActiveTab] = useState<'bom' | 'orders' | 'work_centers'>('bom')

  const { data: bomsData } = useQuery({
    queryKey: ['boms'],
    queryFn: () => api.get('/packaging/boms', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: ordersData } = useQuery({
    queryKey: ['production-orders'],
    queryFn: () => api.get('/packaging/orders', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: workCentersData } = useQuery({
    queryKey: ['work-centers'],
    queryFn: () => api.get('/packaging/work-centers', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('packaging.title') || 'Packaging & Production'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('packaging.subtitle') || 'Manage BOMs, production orders, and work centers'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />}>Refresh</Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />}>Export</Button>
          {activeTab === 'bom' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/bom/new')}>
              {t('packaging.new_bom') || 'New BOM'}
            </Button>
          )}
          {activeTab === 'orders' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/orders/new')}>
              {t('packaging.new_order') || 'New Order'}
            </Button>
          )}
          {activeTab === 'work_centers' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/work-centers/new')}>
              {t('packaging.new_work_center') || 'New Work Center'}
            </Button>
          )}
        </div>
      </div>

      {/* Tabs */}
      <Tabs
        tabs={[
          { id: 'bom', label: t('packaging.tab.bom') || 'Bill of Materials', icon: Factory },
          { id: 'orders', label: t('packaging.tab.orders') || 'Production Orders', icon: ClipboardList },
          { id: 'work_centers', label: t('packaging.tab.work_centers') || 'Work Centers', icon: Building2 },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {activeTab === 'bom' && (
        <BOMTab boms={bomsData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'orders' && (
        <OrdersTab orders={ordersData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'work_centers' && (
        <WorkCentersTab workCenters={workCentersData || []} t={t} navigate={navigate} />
      )}
    </div>
  )
}

const BOMTab = ({ boms, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('packaging.bom_list') || 'Bill of Materials'}</CardTitle>
      <div className="flex items-center gap-2">
        <input
          type="text"
          placeholder={t('common.search') || 'Search...'}
          className="px-4 py-2 text-sm bg-neutral-100 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl w-64"
        />
      </div>
    </CardHeader>
    <CardContent>
      {boms.length === 0 ? (
        <div className="text-center py-12">
          <Factory className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('packaging.no_boms') || 'No BOMs found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/bom/new')}>
            {t('packaging.create_first_bom') || 'Create your first BOM'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.name')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.product')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.version')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.items')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('packaging.total_cost')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {boms.map((bom: any) => (
                <tr key={bom.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{bom.code}</td>
                  <td className="px-4 py-3">
                    <p className="font-medium">{i18n.language === 'ar' ? bom.name_ar : bom.name_fr}</p>
                  </td>
                  <td className="px-4 py-3">
                    {bom.product && (
                      <>
                        <p className="font-medium">{bom.product.name_fr}</p>
                        <p className="text-sm text-neutral-500">{bom.product.sku}</p>
                      </>
                    )}
                  </td>
                  <td className="px-4 py-3">{bom.version}</td>
                  <td className="px-4 py-3">{bom.items_count}</td>
                  <td className="px-4 py-3 text-right font-medium">{bom.total_cost.toFixed(2)} MAD</td>
                  <td className="px-4 py-3">
                    <Badge variant={bom.is_active ? 'success' : 'default'} dot>
                      {bom.is_active ? t('common.active') : t('common.inactive')}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                        <Eye className="w-4 h-4" />
                      </button>
                      <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                        <Edit className="w-4 h-4" />
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </CardContent>
  </Card>
)

const OrdersTab = ({ orders, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('packaging.production_orders') || 'Production Orders'}</CardTitle>
    </CardHeader>
    <CardContent>
      {orders.length === 0 ? (
        <div className="text-center py-12">
          <ClipboardList className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('packaging.no_orders') || 'No production orders'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/orders/new')}>
            {t('packaging.create_first_order') || 'Create your first order'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.bom')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('packaging.quantity')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('packaging.produced')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.status')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.priority')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('packaging.dates')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {orders.map((order: any) => (
                <tr key={order.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{order.code}</td>
                  <td className="px-4 py-3">
                    {order.bom && (
                      <>
                        <p className="font-medium">{order.bom.name_fr}</p>
                        <p className="text-sm text-neutral-500">{order.bom.code}</p>
                      </>
                    )}
                  </td>
                  <td className="px-4 py-3 text-right">{order.quantity}</td>
                  <td className="px-4 py-3 text-right">{order.produced_quantity}</td>
                  <td className="px-4 py-3">
                    <Badge variant={getStatusBadgeVariant(order.status)}>
                      {t(`packaging.status.${order.status}`) || order.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={order.priority === 'high' ? 'danger' : order.priority === 'medium' ? 'warning' : 'info'}>
                      {t(`packaging.priority.${order.priority}`) || order.priority}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-sm text-neutral-500">
                    {order.start_date && order.end_date ? `${order.start_date} → ${order.end_date}` : t('packaging.not_scheduled')}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Eye className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </CardContent>
  </Card>
)

const WorkCentersTab = ({ workCenters, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('packaging.work_centers') || 'Work Centers'}</CardTitle>
    </CardHeader>
    <CardContent>
      {workCenters.length === 0 ? (
        <div className="text-center py-12">
          <Building2 className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('packaging.no_work_centers') || 'No work centers'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/packaging/work-centers/new')}>
            {t('packaging.create_first_work_center') || 'Create your first work center'}
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {workCenters.map((wc: any) => (
            <div key={wc.id} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:border-primary-300 dark:hover:border-primary-700 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="p-3 rounded-lg bg-primary-100 dark:bg-primary-900/30">
                  <Factory className="w-6 h-6 text-primary-600 dark:text-primary-400" />
                </div>
                <Badge variant={wc.is_active ? 'success' : 'default'} dot>
                  {wc.is_active ? t('common.active') : t('common.inactive')}
                </Badge>
              </div>
              <h3 className="font-semibold text-neutral-900 dark:text-neutral-100 mb-1">
                {i18n.language === 'ar' ? wc.name_ar : wc.name_fr}
              </h3>
              <p className="text-sm text-neutral-500 mb-3">{wc.code}</p>
              {wc.description_fr && (
                <p className="text-sm text-neutral-600 dark:text-neutral-400 mb-3 line-clamp-2">
                  {wc.description_fr}
                </p>
              )}
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('packaging.capacity_per_hour')}</span>
                  <span className="font-medium">{wc.capacity_per_hour}/hr</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('packaging.cost_per_hour')}</span>
                  <span className="font-medium">{wc.cost_per_hour} MAD/hr</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </CardContent>
  </Card>
)

function getStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'planned': return 'info'
    case 'in_progress': return 'primary'
    case 'completed': return 'success'
    case 'cancelled': return 'danger'
    case 'on_hold': return 'warning'
    default: return 'default'
  }
}