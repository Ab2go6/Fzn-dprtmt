import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn, formatDate } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Card, CardHeader, CardTitle, CardContent, Badge, Tabs, TabPanel } from '@/components/ui'
import {
  Plus,
  Truck,
  MapPin,
  Car,
  User,
  RefreshCw,
  Eye,
  Edit,
  MoreHorizontal,
  Download,
  Package,
  Navigation,
} from 'lucide-react'

interface Delivery {
  id: string
  code: string
  order_id: string
  order?: { code: string; customer?: { name_fr: string } }
  driver_id: string | null
  driver?: { full_name: string }
  vehicle_id: string | null
  vehicle?: { license_plate: string }
  status: string
  delivery_date: string | null
  delivery_address: string
  delivery_city: string
  delivery_notes: string | null
  proof_of_delivery_url: string | null
  created_at: string
}

interface Route {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  description_fr: string | null
  is_active: boolean
  stops_count: number
  estimated_duration: number
  estimated_distance: number
}

interface Vehicle {
  id: string
  license_plate: string
  brand: string
  model: string
  year: number
  capacity_volume: number
  capacity_weight: number
  fuel_type: string
  status: string
  driver_id: string | null
  driver?: { full_name: string }
}

interface Driver {
  id: string
  employee_id: string
  full_name: string
  license_number: string
  license_expiry: string
  phone: string | null
  email: string | null
  status: string
  hire_date: string
  vehicle_id: string | null
  vehicle?: { license_plate: string }
}

export const Deliveries = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const isRTL = i18n.language === 'ar'
  const [activeTab, setActiveTab] = useState<'deliveries' | 'routes' | 'vehicles' | 'drivers'>('deliveries')

  const { data: deliveriesData } = useQuery({
    queryKey: ['deliveries'],
    queryFn: () => api.get('/deliveries', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: routesData } = useQuery({
    queryKey: ['routes'],
    queryFn: () => api.get('/deliveries/routes', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: vehiclesData } = useQuery({
    queryKey: ['vehicles'],
    queryFn: () => api.get('/deliveries/vehicles', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: driversData } = useQuery({
    queryKey: ['drivers'],
    queryFn: () => api.get('/deliveries/drivers', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('deliveries.title') || 'Deliveries & Logistics'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('deliveries.subtitle') || 'Manage deliveries, routes, vehicles, and drivers'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />}>Refresh</Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />}>Export</Button>
          {activeTab === 'deliveries' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/new')}>
              {t('deliveries.new_delivery') || 'New Delivery'}
            </Button>
          )}
          {activeTab === 'routes' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/routes/new')}>
              {t('deliveries.new_route') || 'New Route'}
            </Button>
          )}
          {activeTab === 'vehicles' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/vehicles/new')}>
              {t('deliveries.new_vehicle') || 'New Vehicle'}
            </Button>
          )}
          {activeTab === 'drivers' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/drivers/new')}>
              {t('deliveries.new_driver') || 'New Driver'}
            </Button>
          )}
        </div>
      </div>

      {/* Tabs */}
      <Tabs
        tabs={[
          { id: 'deliveries', label: t('deliveries.tab.deliveries') || 'Deliveries', icon: Truck },
          { id: 'routes', label: t('deliveries.tab.routes') || 'Routes', icon: MapPin },
          { id: 'vehicles', label: t('deliveries.tab.vehicles') || 'Vehicles', icon: Car },
          { id: 'drivers', label: t('deliveries.tab.drivers') || 'Drivers', icon: User },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {activeTab === 'deliveries' && (
        <DeliveriesTab deliveries={deliveriesData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'routes' && (
        <RoutesTab routes={routesData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'vehicles' && (
        <VehiclesTab vehicles={vehiclesData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'drivers' && (
        <DriversTab drivers={driversData || []} t={t} navigate={navigate} />
      )}
    </div>
  )
}

const DeliveriesTab = ({ deliveries, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('deliveries.list') || 'Deliveries'}</CardTitle>
    </CardHeader>
    <CardContent>
      {deliveries.length === 0 ? (
        <div className="text-center py-12">
          <Truck className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('deliveries.no_deliveries') || 'No deliveries found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/new')}>
            {t('deliveries.create_first') || 'Create your first delivery'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.order')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.customer')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.driver')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.vehicle')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.address')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.date')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('deliveries.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {deliveries.map((delivery: any) => (
                <tr key={delivery.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{delivery.code}</td>
                  <td className="px-4 py-3">{delivery.order?.code || '-'}</td>
                  <td className="px-4 py-3">{delivery.order?.customer?.name_fr || '-'}</td>
                  <td className="px-4 py-3">{delivery.driver?.full_name || t('deliveries.unassigned')}</td>
                  <td className="px-4 py-3">{delivery.vehicle?.license_plate || t('deliveries.unassigned')}</td>
                  <td className="px-4 py-3 text-sm text-neutral-600 dark:text-neutral-400 max-w-xs truncate">
                    {delivery.delivery_address}, {delivery.delivery_city}
                  </td>
                  <td className="px-4 py-3">{delivery.delivery_date ? formatDate(delivery.delivery_date) : '-'}</td>
                  <td className="px-4 py-3">
                    <Badge variant={getDeliveryStatusBadgeVariant(delivery.status)}>
                      {t(`deliveries.status.${delivery.status}`) || delivery.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800" title={t('common.view')}>
                        <Eye className="w-4 h-4" />
                      </button>
                      <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800" title={t('common.edit')}>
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

const RoutesTab = ({ routes, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('deliveries.routes') || 'Routes'}</CardTitle>
    </CardHeader>
    <CardContent>
      {routes.length === 0 ? (
        <div className="text-center py-12">
          <MapPin className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('deliveries.no_routes') || 'No routes found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/routes/new')}>
            {t('deliveries.create_first_route') || 'Create your first route'}
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {routes.map((route: any) => (
            <div key={route.id} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:border-primary-300 dark:hover:border-primary-700 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="p-3 rounded-lg bg-blue-100 dark:bg-blue-900/30">
                  <Navigation className="w-6 h-6 text-blue-600 dark:text-blue-400" />
                </div>
                <Badge variant={route.is_active ? 'success' : 'default'} dot>
                  {route.is_active ? t('common.active') : t('common.inactive')}
                </Badge>
              </div>
              <h3 className="font-semibold text-neutral-900 dark:text-neutral-100 mb-1">
                {i18n.language === 'ar' ? route.name_ar : route.name_fr}
              </h3>
              <p className="text-sm text-neutral-500 mb-3">{route.code}</p>
              {route.description_fr && (
                <p className="text-sm text-neutral-600 dark:text-neutral-400 mb-3 line-clamp-2">
                  {route.description_fr}
                </p>
              )}
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.stops')}</span>
                  <span className="font-medium">{route.stops_count}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.duration')}</span>
                  <span className="font-medium">{route.estimated_duration} min</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.distance')}</span>
                  <span className="font-medium">{route.estimated_distance} km</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </CardContent>
  </Card>
)

const VehiclesTab = ({ vehicles, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('deliveries.vehicles') || 'Vehicles'}</CardTitle>
    </CardHeader>
    <CardContent>
      {vehicles.length === 0 ? (
        <div className="text-center py-12">
          <Car className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('deliveries.no_vehicles') || 'No vehicles found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/vehicles/new')}>
            {t('deliveries.create_first_vehicle') || 'Add your first vehicle'}
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {vehicles.map((vehicle: any) => (
            <div key={vehicle.id} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:border-primary-300 dark:hover:border-primary-700 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <div className="p-3 rounded-lg bg-green-100 dark:bg-green-900/30">
                  <Car className="w-6 h-6 text-green-600 dark:text-green-400" />
                </div>
                <Badge variant={getVehicleStatusBadgeVariant(vehicle.status)}>
                  {t(`deliveries.vehicle_status.${vehicle.status}`) || vehicle.status}
                </Badge>
              </div>
              <h3 className="font-semibold text-neutral-900 dark:text-neutral-100 mb-1">
                {vehicle.brand} {vehicle.model}
              </h3>
              <p className="text-lg font-mono text-primary-600 dark:text-primary-400 mb-1">{vehicle.license_plate}</p>
              <p className="text-sm text-neutral-500 mb-3">{vehicle.year}</p>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.capacity_volume')}</span>
                  <span className="font-medium">{vehicle.capacity_volume} m³</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.capacity_weight')}</span>
                  <span className="font-medium">{vehicle.capacity_weight} kg</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.fuel_type')}</span>
                  <span className="font-medium capitalize">{vehicle.fuel_type}</span>
                </div>
                {vehicle.driver && (
                  <div className="flex justify-between pt-2 border-t">
                    <span className="text-neutral-500">{t('deliveries.assigned_driver')}</span>
                    <span className="font-medium">{vehicle.driver.full_name}</span>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </CardContent>
  </Card>
)

const DriversTab = ({ drivers, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('deliveries.drivers') || 'Drivers'}</CardTitle>
    </CardHeader>
    <CardContent>
      {drivers.length === 0 ? (
        <div className="text-center py-12">
          <User className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('deliveries.no_drivers') || 'No drivers found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/deliveries/drivers/new')}>
            {t('deliveries.create_first_driver') || 'Add your first driver'}
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {drivers.map((driver: any) => (
            <div key={driver.id} className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700 hover:border-primary-300 dark:hover:border-primary-700 transition-colors">
              <div className="flex items-start justify-between mb-3">
                <Avatar name={driver.full_name} size="lg" />
                <Badge variant={getDriverStatusBadgeVariant(driver.status)}>
                  {t(`deliveries.driver_status.${driver.status}`) || driver.status}
                </Badge>
              </div>
              <h3 className="font-semibold text-neutral-900 dark:text-neutral-100 mb-1">{driver.full_name}</h3>
              <p className="text-sm text-neutral-500 mb-3">ID: {driver.employee_id}</p>
              <div className="space-y-2 text-sm">
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.license')}</span>
                  <span className="font-medium font-mono">{driver.license_number}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-neutral-500">{t('deliveries.license_expiry')}</span>
                  <span className="font-medium">{formatDate(driver.license_expiry)}</span>
                </div>
                {driver.phone && (
                  <div className="flex justify-between">
                    <span className="text-neutral-500">{t('deliveries.phone')}</span>
                    <span className="font-medium">{driver.phone}</span>
                  </div>
                )}
                {driver.vehicle && (
                  <div className="flex justify-between pt-2 border-t">
                    <span className="text-neutral-500">{t('deliveries.assigned_vehicle')}</span>
                    <span className="font-medium">{driver.vehicle.license_plate}</span>
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </CardContent>
  </Card>
)

function getDeliveryStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'pending': return 'warning'
    case 'assigned': return 'info'
    case 'in_transit': return 'primary'
    case 'delivered': return 'success'
    case 'failed': return 'danger'
    case 'returned': return 'warning'
    default: return 'default'
  }
}

function getVehicleStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'available': return 'success'
    case 'in_use': return 'primary'
    case 'maintenance': return 'warning'
    case 'out_of_service': return 'danger'
    default: return 'default'
  }
}

function getDriverStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'available': return 'success'
    case 'on_delivery': return 'primary'
    case 'on_break': return 'warning'
    case 'off_duty': return 'default'
    case 'unavailable': return 'danger'
    default: return 'default'
  }
}