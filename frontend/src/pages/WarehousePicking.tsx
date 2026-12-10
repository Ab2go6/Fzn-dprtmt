import { useState, useEffect, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import {
  Search,
  Package,
  Truck,
  AlertTriangle,
  CheckCircle,
  Clock,
  RotateCcw,
  ChevronLeft,
  ChevronRight,
  Plus,
  Minus,
  Scan,
  Eye,
  MoreVertical,
  Loader2,
  X,
  Zap,
} from 'lucide-react'
import { cn } from '@/utils/helpers'
import { inventoryApi } from '@/services/api'
import { Button } from '@/components/ui/Button'
import { Input, Select } from '@/components/ui/Input'
import { Card } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Modal } from '@/components/ui/Modal'
import { toast } from 'react-hot-toast'

// Types
interface Lot {
  id: string
  lot_number: string
  supplier_lot_number: string | null
  expiry_date: string | null
  manufacture_date: string | null
  received_date: string
  quantity_on_hand: number
  quantity_reserved: number
  quantity_available: number
  unit_cost: number
  status: string
  notes: string | null
}

interface ProductStock {
  product_id: string
  quantity_on_hand: number
  quantity_reserved: number
  quantity_available: number
  lots_count: number
}

interface ExpiringLot {
  id: string
  product_id: string
  product_sku: string
  product_name_fr: string
  product_name_ar: string
  lot_number: string
  warehouse_id: string
  warehouse_name_fr: string
  expiry_date: string
  days_until_expiry: number
  quantity_on_hand: number
  unit_cost: number
  status: string
}

interface LowStockProduct {
  product_id: string
  sku: string
  name_fr: string
  name_ar: string
  name_en: string
  min_stock_level: number
  quantity_available: number
  shortage: number
}

interface Warehouse {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
}

interface Product {
  id: string
  sku: string
  name_fr: string
  name_ar: string
  name_en: string
  track_lots: boolean
  track_expiry: boolean
  min_stock_level: number
}

// Main component
export const WarehousePicking = () => {
  const { t, i18n } = useTranslation()
  const queryClient = useQueryClient()
  const isRTL = i18n.language === 'ar'

  // State
  const [selectedWarehouse, setSelectedWarehouse] = useState<string>('')
  const [selectedProduct, setSelectedProduct] = useState<string>('')
  const [searchQuery, setSearchQuery] = useState('')
  const [showConsumeModal, setShowConsumeModal] = useState(false)
  const [selectedLotForConsume, setSelectedLotForConsume] = useState<Lot | null>(null)
  const [consumeQuantity, setConsumeQuantity] = useState(0)
  const [movementType, setMovementType] = useState<'sale' | 'adjustment_out' | 'transfer_out' | 'production_out' | 'return_out' | 'expired' | 'damaged'>('sale')
  const [referenceNumber, setReferenceNumber] = useState('')
  const [referenceType, setReferenceType] = useState<'sales_order' | 'delivery' | 'production_order' | 'transfer' | 'adjustment' | 'return'>('sales_order')
  const [notes, setNotes] = useState('')
  const [allowPartial, setAllowPartial] = useState(false)
  const [scanningMode, setScanningMode] = useState(false)
  const [scanInput, setScanInput] = useState('')

  // Fetch warehouses
  const { data: warehouses = [], isLoading: warehousesLoading } = useQuery({
    queryKey: ['warehouses'],
    queryFn: async () => {
      const response = await inventoryApi.getWarehouses?.() || { data: [] }
      return response.data || []
    },
  })

  // Fetch products with lot tracking
  const { data: products = [], isLoading: productsLoading } = useQuery({
    queryKey: ['products', 'lot-tracking'],
    queryFn: async () => {
      const response = await inventoryApi.listProducts?.({ track_lots: true }) || { data: [] }
      return response.data || []
    },
  })

  // Fetch available lots for selected product/warehouse
  const { data: lots = [], isLoading: lotsLoading, refetch: refetchLots } = useQuery({
    queryKey: ['available-lots', selectedProduct, selectedWarehouse],
    queryFn: async () => {
      if (!selectedProduct || !selectedWarehouse) return []
      const response = await inventoryApi.getAvailableLots(selectedProduct, selectedWarehouse)
      return response
    },
    enabled: !!selectedProduct && !!selectedWarehouse,
  })

  // Fetch product stock summary
  const { data: stockSummary } = useQuery({
    queryKey: ['stock-summary', selectedProduct, selectedWarehouse],
    queryFn: async () => {
      if (!selectedProduct || !selectedWarehouse) return null
      const response = await inventoryApi.getProductStock(selectedProduct, selectedWarehouse)
      return response
    },
    enabled: !!selectedProduct && !!selectedWarehouse,
  })

  // Fetch expiring lots alert
  const { data: expiringLots = [] } = useQuery({
    queryKey: ['expiring-lots', selectedWarehouse],
    queryFn: async () => {
      if (!selectedWarehouse) return []
      const response = await inventoryApi.getExpiringLots(30, selectedWarehouse)
      return response
    },
    enabled: !!selectedWarehouse,
    refetchInterval: 5 * 60 * 1000, // 5 minutes
  })

  // Fetch low stock products
  const { data: lowStockProducts = [] } = useQuery({
    queryKey: ['low-stock', selectedWarehouse],
    queryFn: async () => {
      if (!selectedWarehouse) return []
      const response = await inventoryApi.getLowStockProducts(selectedWarehouse)
      return response
    },
    enabled: !!selectedWarehouse,
    refetchInterval: 5 * 60 * 1000,
  })

  // Consume stock mutation
  const consumeMutation = useMutation({
    mutationFn: async () => {
      if (!selectedLotForConsume || !selectedProduct || !selectedWarehouse) return
      return inventoryApi.consumeStock({
        product_id: selectedProduct,
        warehouse_id: selectedWarehouse,
        quantity: consumeQuantity,
        movement_type: movementType,
        reference_type: referenceType,
        reference_number: referenceNumber || undefined,
        notes: notes || undefined,
        allow_partial: allowPartial,
      })
    },
    onSuccess: (data) => {
      toast.success(t('picking.consume_success', { qty: consumeQuantity }))
      refetchLots()
      queryClient.invalidateQueries({ queryKey: ['stock-summary'] })
      queryClient.invalidateQueries({ queryKey: ['low-stock'] })
      closeConsumeModal()
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || t('picking.consume_error'))
    },
  })

  // Receive stock mutation
  const receiveMutation = useMutation({
    mutationFn: async (data: {
      product_id: string
      warehouse_id: string
      lot_number: string
      quantity: number
      unit_cost: number
      expiry_date?: string
      reference_type?: string
      reference_number?: string
    }) => {
      return inventoryApi.receiveStock(data)
    },
    onSuccess: () => {
      toast.success(t('picking.receive_success'))
      refetchLots()
      queryClient.invalidateQueries({ queryKey: ['stock-summary'] })
      queryClient.invalidateQueries({ queryKey: ['low-stock'] })
    },
    onError: (error: any) => {
      toast.error(error.response?.data?.detail || t('picking.receive_error'))
    },
  })

  // Handlers
  const handleProductSelect = (productId: string) => {
    setSelectedProduct(productId)
    setSelectedLotForConsume(null)
  }

  const handleWarehouseSelect = (warehouseId: string) => {
    setSelectedWarehouse(warehouseId)
  }

  const openConsumeModal = (lot: Lot) => {
    setSelectedLotForConsume(lot)
    setConsumeQuantity(Math.min(lot.quantity_available, 1))
    setMovementType('sale')
    setReferenceType('sales_order')
    setReferenceNumber('')
    setNotes('')
    setAllowPartial(false)
    setShowConsumeModal(true)
  }

  const closeConsumeModal = () => {
    setShowConsumeModal(false)
    setSelectedLotForConsume(null)
    setConsumeQuantity(0)
  }

  const incrementQuantity = () => {
    if (selectedLotForConsume && consumeQuantity < selectedLotForConsume.quantity_available) {
      setConsumeQuantity(prev => prev + 1)
    }
  }

  const decrementQuantity = () => {
    if (consumeQuantity > 1) {
      setConsumeQuantity(prev => prev - 1)
    }
  }

  const handleScan = (code: string) => {
    // Try to match lot number or product SKU
    const lot = lots.find(l => l.lot_number === code || l.supplier_lot_number === code)
    const product = products.find(p => p.sku === code || p.barcode === code)

    if (lot) {
      openConsumeModal(lot)
      setScanInput('')
    } else if (product) {
      setSelectedProduct(product.id)
      setScanInput('')
      toast.success(t('picking.product_found', { name: product.name_fr || product.name_en }))
    } else {
      toast.error(t('picking.not_found'))
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && scanInput.trim()) {
      handleScan(scanInput.trim())
    }
  }

  // Format date for display
  const formatDate = (dateStr: string | null) => {
    if (!dateStr) return '-'
    const date = new Date(dateStr)
    return date.toLocaleDateString(i18n.language === 'ar' ? 'ar-MA' : i18n.language === 'fr' ? 'fr-FR' : 'en-US', {
      day: '2-digit',
      month: '2-digit',
      year: 'numeric',
    })
  }

  const getDaysUntilExpiry = (expiryDate: string | null) => {
    if (!expiryDate) return null
    const today = new Date()
    today.setHours(0, 0, 0, 0)
    const expiry = new Date(expiryDate)
    expiry.setHours(0, 0, 0, 0)
    const diff = Math.ceil((expiry.getTime() - today.getTime()) / (1000 * 60 * 60 * 24))
    return diff
  }

  const getExpiryStatus = (expiryDate: string | null) => {
    const days = getDaysUntilExpiry(expiryDate)
    if (days === null) return { color: 'neutral', label: t('picking.no_expiry') }
    if (days < 0) return { color: 'red', label: t('picking.expired') }
    if (days <= 7) return { color: 'red', label: t('picking.critical') }
    if (days <= 30) return { color: 'orange', label: t('picking.expiring_soon') }
    return { color: 'green', label: t('picking.fresh') }
  }

  const getStatusBadge = (status: string) => {
    const statuses: Record<string, { color: string; label: string }> = {
      available: { color: 'green', label: t('picking.status.available') },
      reserved: { color: 'blue', label: t('picking.status.reserved') },
      quarantine: { color: 'orange', label: t('picking.status.quarantine') },
      expired: { color: 'red', label: t('picking.status.expired') },
      depleted: { color: 'neutral', label: t('picking.status.depleted') },
      blocked: { color: 'red', label: t('picking.status.blocked') },
    }
    return statuses[status] || { color: 'neutral', label: status }
  }

  // Filter products based on search
  const filteredProducts = products.filter(p => {
    const search = searchQuery.toLowerCase()
    return (
      p.sku.toLowerCase().includes(search) ||
      p.name_fr?.toLowerCase().includes(search) ||
      p.name_ar?.toLowerCase().includes(search) ||
      p.name_en?.toLowerCase().includes(search)
    )
  })

  // Check if we have any data to show
  const hasData = selectedWarehouse && selectedProduct

  return (
    <div className="space-y-6" dir={isRTL ? 'rtl' : 'ltr'}>
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('picking.title')}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('picking.subtitle')}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button
            variant="outline"
            onClick={() => setScanningMode(!scanningMode)}
            className={cn('gap-2', scanningMode && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300 border-primary-300 dark:border-primary-700')}
          >
            <Scan className="w-4 h-4" />
            {scanningMode ? t('picking.scanning_active') : t('picking.scan_mode')}
          </Button>
          <Button onClick={() => refetchLots()} variant="outline" disabled={lotsLoading}>
            <RotateCcw className={cn('w-4 h-4', lotsLoading && 'animate-spin')} />
            {t('common.refresh')}
          </Button>
        </div>
      </div>

      {/* Alerts Bar */}
      {(expiringLots.length > 0 || lowStockProducts.length > 0) && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {expiringLots.length > 0 && (
            <Card className="border-orange-200 dark:border-orange-800 bg-orange-50 dark:bg-orange-900/20">
              <div className="p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-orange-100 dark:bg-orange-900/30 flex items-center justify-center">
                    <AlertTriangle className="w-5 h-5 text-orange-600 dark:text-orange-400" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-orange-800 dark:text-orange-200">
                      {t('picking.alerts.expiring_title')}
                    </h3>
                    <p className="text-sm text-orange-600 dark:text-orange-400">
                      {t('picking.alerts.expiring_desc', { count: expiringLots.length })}
                    </p>
                  </div>
                  <Badge variant="warning" className="text-sm">
                    {expiringLots.length}
                  </Badge>
                </div>
                <div className="mt-3 pt-3 border-t border-orange-200 dark:border-orange-800">
                  <div className="flex flex-wrap gap-2">
                    {expiringLots.slice(0, 3).map(lot => (
                      <Badge key={lot.id} variant="warning" className="text-xs">
                        {lot.product_sku} - {lot.lot_number} ({lot.days_until_expiry}d)
                      </Badge>
                    ))}
                    {expiringLots.length > 3 && (
                      <Badge variant="outline" className="text-xs">
                        +{expiringLots.length - 3} {t('common.more')}
                      </Badge>
                    )}
                  </div>
                </div>
              </div>
            </Card>
          )}
          {lowStockProducts.length > 0 && (
            <Card className="border-red-200 dark:border-red-800 bg-red-50 dark:bg-red-900/20">
              <div className="p-4">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-red-100 dark:bg-red-900/30 flex items-center justify-center">
                    <Package className="w-5 h-5 text-red-600 dark:text-red-400" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-semibold text-red-800 dark:text-red-200">
                      {t('picking.alerts.low_stock_title')}
                    </h3>
                    <p className="text-sm text-red-600 dark:text-red-400">
                      {t('picking.alerts.low_stock_desc', { count: lowStockProducts.length })}
                    </p>
                  </div>
                  <Badge variant="danger" className="text-sm">
                    {lowStockProducts.length}
                  </Badge>
                </div>
                <div className="mt-3 pt-3 border-t border-red-200 dark:border-red-800">
                  <div className="flex flex-wrap gap-2">
                    {lowStockProducts.slice(0, 3).map(prod => (
                      <Badge key={prod.product_id} variant="danger" className="text-xs">
                        {prod.sku} ({prod.quantity_available}/{prod.min_stock_level})
                      </Badge>
                    ))}
                    {lowStockProducts.length > 3 && (
                      <Badge variant="outline" className="text-xs">
                        +{lowStockProducts.length - 3} {t('common.more')}
                      </Badge>
                    )}
                  </div>
                </div>
              </div>
            </Card>
          )}
        </div>
      )}

      {/* Selection Bar */}
      <Card className="p-4">
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Warehouse Selector */}
          <div className={cn('space-y-2', !selectedWarehouse && 'sm:col-span-2 lg:col-span-2')}>
            <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
              {t('picking.warehouse')}
            </label>
            <Select
              value={selectedWarehouse}
              onValueChange={handleWarehouseSelect}
              placeholder={t('picking.select_warehouse')}
              options={warehouses.map(w => ({
                value: w.id,
                label: `${w.code} - ${w.name_fr || w.name_en}`,
              }))}
              disabled={warehousesLoading}
            />
          </div>

          {/* Product Selector */}
          <div className="space-y-2">
            <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
              {t('picking.product')}
            </label>
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-neutral-400" aria-hidden="true" />
              <Input
                type="search"
                placeholder={t('picking.search_product')}
                value={searchQuery}
                onChange={e => setSearchQuery(e.target.value)}
                className="pl-10"
                disabled={productsLoading || !selectedWarehouse}
              />
            </div>
            {!searchQuery && filteredProducts.length > 0 && (
              <div className="absolute z-50 mt-1 w-full max-h-60 overflow-auto bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-xl shadow-lg">
                {filteredProducts.slice(0, 10).map(product => (
                  <button
                    key={product.id}
                    onClick={() => handleProductSelect(product.id)}
                    className={cn(
                      'w-full px-4 py-3 text-left hover:bg-neutral-50 dark:hover:bg-neutral-800 transition-colors',
                      'flex items-center gap-3 border-b border-neutral-100 dark:border-neutral-800 last:border-0',
                      selectedProduct === product.id && 'bg-primary-50 dark:bg-primary-900/30'
                    )}
                  >
                    <Package className="w-5 h-5 text-neutral-400" />
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-sm text-neutral-900 dark:text-neutral-100 truncate">
                        {product.sku} - {product.name_fr || product.name_en}
                      </p>
                      <p className="text-xs text-neutral-500 dark:text-neutral-400">
                        {product.track_lots ? t('picking.lot_tracked') : t('picking.no_lot_tracking')}
                      </p>
                    </div>
                    {selectedProduct === product.id && (
                      <CheckCircle className="w-5 h-5 text-primary-600" />
                    )}
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Stock Summary */}
          {stockSummary && (
            <div className="space-y-2 sm:col-span-2 lg:col-span-1">
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
                {t('picking.available_stock')}
              </label>
              <div className="flex items-center justify-between p-4 bg-neutral-50 dark:bg-neutral-800/50 rounded-xl">
                <div>
                  <p className="text-3xl font-bold text-neutral-900 dark:text-neutral-100">
                    {stockSummary.quantity_available.toLocaleString()}
                  </p>
                  <p className="text-xs text-neutral-500 dark:text-neutral-400">
                    {t('picking.units_available')}
                  </p>
                </div>
                <div className="text-right">
                  <p className="text-sm text-neutral-500 dark:text-neutral-400">
                    {t('picking.on_hand')} {stockSummary.quantity_on_hand}
                  </p>
                  <p className="text-sm text-neutral-500 dark:text-neutral-400">
                    {t('picking.reserved')} {stockSummary.quantity_reserved}
                  </p>
                  <p className="text-sm text-neutral-500 dark:text-neutral-400">
                    {t('picking.lots')} {stockSummary.lots_count}
                  </p>
                </div>
              </div>
            </div>
          )}

          {/* Quick Actions */}
          <div className="space-y-2 flex items-end">
            <Button
              onClick={() => setSelectedProduct('')}
              disabled={!selectedProduct}
              variant="outline"
              className="w-full"
            >
              <X className="w-4 h-4 mr-2" />
              {t('picking.clear_selection')}
            </Button>
          </div>
        </div>
      </Card>

      {/* Scanning Mode Overlay */}
      {scanningMode && (
        <Card className="p-4 border-primary-200 dark:border-primary-800 bg-primary-50 dark:bg-primary-900/20 animate-pulse">
          <div className="flex items-center gap-4">
            <Zap className="w-6 h-6 text-primary-600 dark:text-primary-400" />
            <div className="flex-1">
              <h3 className="font-semibold text-primary-800 dark:text-primary-200">
                {t('picking.scanning_title')}
              </h3>
              <p className="text-sm text-primary-600 dark:text-primary-400">
                {t('picking.scanning_desc')}
              </p>
            </div>
            <Input
              type="text"
              placeholder={t('picking.scan_placeholder')}
              value={scanInput}
              onChange={e => setScanInput(e.target.value)}
              onKeyDown={handleKeyDown}
              autoFocus
              className="w-64"
            />
          </div>
        </Card>
      )}

      {/* Lots Grid */}
      {hasData ? (
        <>
          {lotsLoading ? (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {[1, 2, 3, 4].map(i => (
                <Card key={i} className="animate-pulse">
                  <div className="h-32 bg-neutral-200 dark:bg-neutral-700 rounded-xl mb-4" />
                  <div className="h-4 bg-neutral-200 dark:bg-neutral-700 rounded w-3/4 mb-2" />
                  <div className="h-4 bg-neutral-200 dark:bg-neutral-700 rounded w-1/2 mb-2" />
                  <div className="h-8 bg-neutral-200 dark:bg-neutral-700 rounded w-full" />
                </Card>
              ))}
            </div>
          ) : lots.length === 0 ? (
            <Card className="py-12 text-center">
              <Package className="w-16 h-16 text-neutral-300 dark:text-neutral-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-2">
                {t('picking.no_lots')}
              </h3>
              <p className="text-neutral-500 dark:text-neutral-400 mb-4">
                {t('picking.no_lots_desc')}
              </p>
              <Button onClick={() => setSelectedProduct('')}>
                {t('picking.select_another_product')}
              </Button>
            </Card>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
              {lots.map(lot => {
                const expiryStatus = getExpiryStatus(lot.expiry_date)
                const statusBadge = getStatusBadge(lot.status)
                const daysUntilExpiry = getDaysUntilExpiry(lot.expiry_date)
                const isSelected = selectedLotForConsume?.id === lot.id

                return (
                  <Card
                    key={lot.id}
                    className={cn(
                      'relative overflow-hidden transition-all duration-200',
                      'hover:shadow-lg hover:-translate-y-1',
                      isSelected && 'ring-2 ring-primary-500 dark:ring-primary-400'
                    )}
                  >
                    {/* Status indicator bar */}
                    <div
                      className="absolute top-0 left-0 right-0 h-1"
                      style={{
                        backgroundColor: statusBadge.color === 'green' ? '#22c55e' :
                                         statusBadge.color === 'blue' ? '#3b82f6' :
                                         statusBadge.color === 'orange' ? '#f97316' :
                                         statusBadge.color === 'red' ? '#ef4444' : '#9ca3af'
                      }}
                    />

                    {/* Expiry indicator */}
                    {lot.expiry_date && (
                      <div className={cn(
                        'absolute top-3 right-3 px-2 py-1 rounded-full text-xs font-medium',
                        expiryStatus.color === 'red' && 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300',
                        expiryStatus.color === 'orange' && 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-300',
                        expiryStatus.color === 'green' && 'bg-green-100 dark:bg-green-900/30 text-green-700 dark:text-green-300',
                        expiryStatus.color === 'neutral' && 'bg-neutral-100 dark:bg-neutral-800 text-neutral-700 dark:text-neutral-300'
                      )}>
                        {daysUntilExpiry !== null ? `${daysUntilExpiry}d` : t('picking.no_expiry')}
                      </div>
                    )}

                    <div className="p-4">
                      {/* Lot header */}
                      <div className="flex items-start justify-between mb-3">
                        <div className="flex items-center gap-2">
                          <Package className="w-5 h-5 text-neutral-400" />
                          <span className="font-mono text-sm font-semibold text-neutral-900 dark:text-neutral-100">
                            {lot.lot_number}
                          </span>
                        </div>
                        <Badge
                          variant={statusBadge.color === 'green' ? 'success' :
                                   statusBadge.color === 'blue' ? 'info' :
                                   statusBadge.color === 'orange' ? 'warning' :
                                   statusBadge.color === 'red' ? 'danger' : 'neutral'}
                          className="text-xs"
                        >
                          {statusBadge.label}
                        </Badge>
                      </div>

                      {/* Quantities */}
                      <div className="grid grid-cols-3 gap-3 mb-4 p-3 bg-neutral-50 dark:bg-neutral-800/50 rounded-xl">
                        <div className="text-center">
                          <p className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
                            {lot.quantity_on_hand.toLocaleString()}
                          </p>
                          <p className="text-xs text-neutral-500 dark:text-neutral-400">
                            {t('picking.on_hand')}
                          </p>
                        </div>
                        <div className="text-center">
                          <p className="text-2xl font-bold text-primary-600 dark:text-primary-400">
                            {lot.quantity_available.toLocaleString()}
                          </p>
                          <p className="text-xs text-neutral-500 dark:text-neutral-400">
                            {t('picking.available')}
                          </p>
                        </div>
                        <div className="text-center">
                          <p className="text-2xl font-bold text-orange-600 dark:text-orange-400">
                            {lot.quantity_reserved.toLocaleString()}
                          </p>
                          <p className="text-xs text-neutral-500 dark:text-neutral-400">
                            {t('picking.reserved')}
                          </p>
                        </div>
                      </div>

                      {/* Details */}
                      <div className="space-y-2 text-sm mb-4">
                        {lot.supplier_lot_number && (
                          <div className="flex items-center gap-2 text-neutral-500 dark:text-neutral-400">
                            <Truck className="w-4 h-4" />
                            <span>{t('picking.supplier_lot')}: {lot.supplier_lot_number}</span>
                          </div>
                        )}
                        {lot.expiry_date && (
                          <div className="flex items-center gap-2 text-neutral-500 dark:text-neutral-400">
                            <Clock className="w-4 h-4" />
                            <span>
                              {t('picking.expiry')}: {formatDate(lot.expiry_date)}
                              {daysUntilExpiry !== null && daysUntilExpiry <= 30 && (
                                <span className={cn(
                                  'ml-1 px-1.5 py-0.5 rounded text-xs font-medium',
                                  daysUntilExpiry < 0 && 'bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300',
                                  daysUntilExpiry <= 7 && 'bg-orange-100 dark:bg-orange-900/30 text-orange-700 dark:text-orange-300',
                                  daysUntilExpiry > 7 && 'bg-yellow-100 dark:bg-yellow-900/30 text-yellow-700 dark:text-yellow-300'
                                )}>
                                  {daysUntilExpiry < 0 ? t('picking.expired') :
                                   daysUntilExpiry <= 7 ? t('picking.critical') : t('picking.expiring_soon')}
                                </span>
                              )}
                            </span>
                          </div>
                        )}
                        <div className="flex items-center gap-2 text-neutral-500 dark:text-neutral-400">
                          <Clock className="w-4 h-4" />
                          <span>{t('picking.received')}: {formatDate(lot.received_date)}</span>
                        </div>
                        <div className="flex items-center gap-2 text-neutral-500 dark:text-neutral-400">
                          <span className="w-4 h-4" />{" "}
                          {t('picking.unit_cost')}: {lot.unit_cost.toLocaleString()} MAD
                        </div>
                      </div>

                      {/* Actions */}
                      <div className="flex gap-2 pt-3 border-t border-neutral-100 dark:border-neutral-800">
                        <Button
                          variant={lot.quantity_available > 0 ? 'primary' : 'outline'}
                          onClick={() => lot.quantity_available > 0 && openConsumeModal(lot)}
                          disabled={lot.quantity_available === 0 || consumeMutation.isPending}
                          className="flex-1"
                          size="sm"
                        >
                          {consumeMutation.isPending && selectedLotForConsume?.id === lot.id ? (
                            <>
                              <Loader2 className="w-4 h-4 animate-spin mr-2" />
                              {t('common.processing')}
                            </>
                          ) : (
                            <>
                              <Truck className="w-4 h-4 mr-2" />
                              {t('picking.pick')}
                            </>
                          )}
                        </Button>
                        <Button
                          variant="outline"
                          onClick={() => { /* View lot details */ }}
                          size="sm"
                          className="p-2"
                          aria-label={t('picking.view_details')}
                        >
                          <Eye className="w-4 h-4" />
                        </Button>
                      </div>
                    </div>
                  </Card>
                )
              })}
            </div>
          )}
        </>
      ) : (
        /* Empty State */
        <Card className="py-16 text-center">
          {!selectedWarehouse ? (
            <>
              <Building2 className="w-16 h-16 text-neutral-300 dark:text-neutral-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-2">
                {t('picking.select_warehouse_first')}
              </h3>
              <p className="text-neutral-500 dark:text-neutral-400">
                {t('picking.select_warehouse_desc')}
              </p>
            </>
          ) : !selectedProduct ? (
            <>
              <Package className="w-16 h-16 text-neutral-300 dark:text-neutral-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-2">
                {t('picking.select_product_first')}
              </h3>
              <p className="text-neutral-500 dark:text-neutral-400">
                {t('picking.select_product_desc')}
              </p>
            </>
          ) : (
            <>
              <Package className="w-16 h-16 text-neutral-300 dark:text-neutral-600 mx-auto mb-4" />
              <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-2">
                {t('picking.no_lots_found')}
              </h3>
              <p className="text-neutral-500 dark:text-neutral-400 mb-4">
                {t('picking.no_lots_found_desc')}
              </p>
              <div className="flex gap-3 justify-center">
                <Button variant="outline" onClick={() => setSelectedProduct('')}>
                  {t('picking.change_product')}
                </Button>
                <Button onClick={() => { /* Open receive modal */ }}>
                  <Plus className="w-4 h-4 mr-2" />
                  {t('picking.receive_new_stock')}
                </Button>
              </div>
            </>
          )}
        </Card>
      )}

      {/* Consume Modal */}
      <Modal
        isOpen={showConsumeModal}
        onClose={closeConsumeModal}
        title={t('picking.consume_title')}
        size="lg"
      >
        <div className="space-y-6">
          {selectedLotForConsume && (
            <Card className="p-4 bg-primary-50 dark:bg-primary-900/20 border-primary-200 dark:border-primary-800">
              <div className="flex items-center gap-3">
                <Package className="w-6 h-6 text-primary-600 dark:text-primary-400" />
                <div>
                  <p className="font-semibold text-neutral-900 dark:text-neutral-100">
                    {selectedLotForConsume.lot_number}
                  </p>
                  <p className="text-sm text-neutral-500 dark:text-neutral-400">
                    {t('picking.available')}: {selectedLotForConsume.quantity_available.toLocaleString()} | {t('picking.expiry')}: {formatDate(selectedLotForConsume.expiry_date)}
                  </p>
                </div>
              </div>
            </Card>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {/* Movement Type */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
                {t('picking.movement_type')}
              </label>
              <Select
                value={movementType}
                onValueChange={setMovementType}
                options={[
                  { value: 'sale', label: t('picking.movement_types.sale') },
                  { value: 'adjustment_out', label: t('picking.movement_types.adjustment_out') },
                  { value: 'transfer_out', label: t('picking.movement_types.transfer_out') },
                  { value: 'production_out', label: t('picking.movement_types.production_out') },
                  { value: 'return_out', label: t('picking.movement_types.return_out') },
                  { value: 'expired', label: t('picking.movement_types.expired') },
                  { value: 'damaged', label: t('picking.movement_types.damaged') },
                ]}
              />
            </div>

            {/* Reference Type */}
            <div className="space-y-2">
              <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
                {t('picking.reference_type')}
              </label>
              <Select
                value={referenceType}
                onValueChange={setReferenceType}
                options={[
                  { value: 'sales_order', label: t('picking.reference_types.sales_order') },
                  { value: 'delivery', label: t('picking.reference_types.delivery') },
                  { value: 'production_order', label: t('picking.reference_types.production_order') },
                  { value: 'transfer', label: t('picking.reference_types.transfer') },
                  { value: 'adjustment', label: t('picking.reference_types.adjustment') },
                  { value: 'return', label: t('picking.reference_types.return') },
                ]}
              />
            </div>
          </div>

          <div className="space-y-2">
            <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
              {t('picking.reference_number')}
            </label>
            <Input
              type="text"
              placeholder={t('picking.reference_placeholder')}
              value={referenceNumber}
              onChange={e => setReferenceNumber(e.target.value)}
            />
          </div>

          <div className="space-y-2">
            <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
              {t('picking.quantity')}
            </label>
            <div className="flex items-center gap-3">
              <Button
                variant="outline"
                size="icon"
                onClick={decrementQuantity}
                disabled={consumeQuantity <= 1}
                aria-label={t('common.decrement')}
              >
                <Minus className="w-4 h-4" />
              </Button>
              <Input
                type="number"
                value={consumeQuantity}
                onChange={e => setConsumeQuantity(Math.max(1, Math.min(selectedLotForConsume?.quantity_available || 999999, parseInt(e.target.value) || 1)))}
                className="w-24 text-center text-xl font-bold"
                min={1}
                max={selectedLotForConsume?.quantity_available || 999999}
              />
              <Button
                variant="outline"
                size="icon"
                onClick={incrementQuantity}
                disabled={selectedLotForConsume && consumeQuantity >= selectedLotForConsume.quantity_available}
                aria-label={t('common.increment')}
              >
                <Plus className="w-4 h-4" />
              </Button>
              <span className="text-sm text-neutral-500 dark:text-neutral-400 ml-auto">
                {t('picking.max_available', { max: selectedLotForConsume?.quantity_available || 0 })}
              </span>
            </div>
          </div>

          <div className="space-y-2">
            <label className="block text-sm font-medium text-neutral-700 dark:text-neutral-300">
              {t('picking.notes')}
            </label>
            <textarea
              placeholder={t('picking.notes_placeholder')}
              value={notes}
              onChange={e => setNotes(e.target.value)}
              className="w-full px-4 py-3 border border-neutral-200 dark:border-neutral-700 rounded-xl bg-white dark:bg-neutral-900 text-neutral-900 dark:text-neutral-100 focus:ring-2 focus:ring-primary-500 focus:border-transparent transition-all min-h-[80px] resize-y"
              rows={3}
            />
          </div>

          <div className="flex items-center gap-3">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={allowPartial}
                onChange={e => setAllowPartial(e.target.checked)}
                className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
              />
              <span className="text-sm text-neutral-700 dark:text-neutral-300">
                {t('picking.allow_partial')}
              </span>
            </label>
            <span className="text-xs text-neutral-500 dark:text-neutral-400 ml-auto">
              {t('picking.allow_partial_desc')}
            </span>
          </div>

          <div className="flex justify-end gap-3 pt-4 border-t border-neutral-100 dark:border-neutral-800">
            <Button variant="outline" onClick={closeConsumeModal}>
              {t('common.cancel')}
            </Button>
            <Button
              onClick={() => consumeMutation.mutate()}
              disabled={consumeMutation.isPending || consumeQuantity <= 0}
            >
              {consumeMutation.isPending ? (
                <>
                  <Loader2 className="w-4 h-4 animate-spin mr-2" />
                  {t('common.processing')}
                </>
              ) : (
                <>
                  <Truck className="w-4 h-4 mr-2" />
                  {t('picking.confirm_pick')}
                </>
              )}
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}

export default WarehousePicking