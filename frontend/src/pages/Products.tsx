import { useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn, formatCurrency, formatNumber } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Input, Select, Badge, Table, DataTableToolbar, Pagination, Dropdown, Modal, ConfirmDialog } from '@/components/ui'
import { productSchema, type ProductFormData } from '@/utils/validation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import {
  Plus,
  Search,
  Filter,
  Eye,
  Edit,
  Trash2,
  Package,
  BarChart2,
  Download,
  Upload,
  MoreHorizontal,
  ChevronDown,
  ChevronUp,
  RefreshCw,
} from 'lucide-react'

interface Product {
  id: string
  sku: string
  barcode: string | null
  name_fr: string
  name_ar: string
  name_en: string
  description_fr: string | null
  description_ar: string | null
  description_en: string | null
  product_type: string
  category_id: string | null
  category?: { name_fr: string; name_ar: string; name_en: string }
  base_unit_id: string
  base_unit?: { symbol_fr: string; symbol_ar: string; symbol_en: string }
  purchase_unit_id: string | null
  sales_unit_id: string | null
  purchase_to_base_rate: number
  sales_to_base_rate: number
  standard_cost: number
  standard_price: number
  min_sale_price: number
  tax_rate: number
  tax_exempt: boolean
  track_lots: boolean
  track_expiry: boolean
  min_stock_level: number
  max_stock_level: number | null
  reorder_point: number
  reorder_qty: number
  weight: number | null
  volume: number | null
  dimensions: string | null
  image_url: string | null
  is_active: boolean
  is_deleted: boolean
  created_at: string
  updated_at: string
  current_stock?: number
  reserved_stock?: number
  available_stock?: number
}

interface ProductsResponse {
  items: Product[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}

interface Category {
  id: string
  name_fr: string
  name_ar: string
  name_en: string
}

interface Unit {
  id: string
  symbol_fr: string
  symbol_ar: string
  symbol_en: string
}

export const Products = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isRTL = i18n.language === 'ar'

  // State
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [categoryFilter, setCategoryFilter] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [stockFilter, setStockFilter] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'sku' | 'stock' | 'price' | 'created_at'>('name')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [selectedProducts, setSelectedProducts] = useState<Set<string>>(new Set())
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [productToDelete, setProductToDelete] = useState<Product | null>(null)
  const [bulkDeleteOpen, setBulkDeleteOpen] = useState(false)
  const [viewMode, setViewMode] = useState<'table' | 'cards'>('table')

  // Fetch categories and units for filters
  const { data: categories } = useQuery({
    queryKey: ['categories'],
    queryFn: () => api.get<Category[]>('/products/categories', { params: { is_active: true, page_size: 1000 } }),
    select: data => data.items,
  })

  const { data: units } = useQuery({
    queryKey: ['units'],
    queryFn: () => api.get<Unit[]>('/products/units', { params: { is_active: true, page_size: 1000 } }),
    select: data => data.items,
  })

  // Fetch products
  const { data: productsData, isLoading, isFetching, refetch } = useQuery({
    queryKey: ['products', { page, pageSize, search, categoryFilter, typeFilter, statusFilter, stockFilter, sortBy, sortOrder }],
    queryFn: () => api.get<ProductsResponse>('/products', {
      params: {
        page,
        page_size: pageSize,
        search: search || undefined,
        category_id: categoryFilter || undefined,
        product_type: typeFilter || undefined,
        is_active: statusFilter === 'active' ? true : statusFilter === 'inactive' ? false : undefined,
        stock_status: stockFilter || undefined,
        sort_by: sortBy,
        sort_order: sortOrder,
      },
    }),
  })

  // Mutations
  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/products/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['products'] })
      setDeleteDialogOpen(false)
      setProductToDelete(null)
    },
  })

  const bulkDeleteMutation = useMutation({
    mutationFn: (ids: string[]) => api.post('/products/bulk-delete', { ids }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['products'] })
      setBulkDeleteOpen(false)
      setSelectedProducts(new Set())
    },
  })

  const toggleStatusMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: string; is_active: boolean }) =>
      api.patch(`/products/${id}`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['products'] }),
  })

  // Handlers
  const handleSort = useCallback((key: string) => {
    if (key === sortBy) {
      setSortOrder(prev => prev === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(key as any)
      setSortOrder('asc')
    }
  }, [sortBy])

  const handleSelectionChange = (keys: Set<string>) => setSelectedProducts(keys)

  const handleRowClick = (product: Product) => {
    navigate(`/products/${product.id}`)
  }

  const handleDeleteClick = (product: Product) => {
    setProductToDelete(product)
    setDeleteDialogOpen(true)
  }

  const handleBulkDelete = () => {
    if (selectedProducts.size > 0) {
      setBulkDeleteOpen(true)
    }
  }

  const handleExport = async () => {
    try {
      const blob = await api.get('/products/export', {
        params: {
          search: search || undefined,
          category_id: categoryFilter || undefined,
          product_type: typeFilter || undefined,
        },
        responseType: 'blob',
      })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `products-${new Date().toISOString().split('T')[0]}.xlsx`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Export failed:', error)
    }
  }

  const handleImport = () => {
    navigate('/products/import')
  }

  // Columns
  const columns = [
    {
      key: 'name',
      header: t('products.name') || 'Name',
      accessor: (product: Product) => (
        <div>
          <p className="font-medium text-neutral-900 dark:text-neutral-100">
            {i18n.language === 'ar' ? product.name_ar : i18n.language === 'en' ? product.name_en : product.name_fr}
          </p>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">{product.sku}</p>
        </div>
      ),
      sortable: true,
    },
    {
      key: 'category',
      header: t('products.category') || 'Category',
      accessor: (product: Product) => product.category ? (
        i18n.language === 'ar' ? product.category.name_ar :
        i18n.language === 'en' ? product.category.name_en :
        product.category.name_fr
      ) : '-',
      sortable: true,
    },
    {
      key: 'type',
      header: t('products.type') || 'Type',
      accessor: (product: Product) => (
        <Badge variant={getTypeBadgeVariant(product.product_type)}>
          {t(`products.types.${product.product_type}`) || product.product_type}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'unit',
      header: t('products.unit') || 'Unit',
      accessor: (product: Product) => product.base_unit ? (
        i18n.language === 'ar' ? product.base_unit.symbol_ar :
        i18n.language === 'en' ? product.base_unit.symbol_en :
        product.base_unit.symbol_fr
      ) : '-',
    },
    {
      key: 'stock',
      header: t('products.current_stock') || 'Stock',
      accessor: (product: Product) => (
        <div className="flex items-center gap-2">
          <span className={cn(
            'font-medium',
            product.available_stock !== undefined && product.available_stock <= product.min_stock_level
              ? 'text-red-600 dark:text-red-400'
              : 'text-neutral-900 dark:text-neutral-100'
          )}>
            {product.current_stock !== undefined ? formatNumber(product.current_stock) : '-'}
          </span>
          {product.available_stock !== undefined && product.available_stock <= product.min_stock_level && (
            <Badge variant="danger" size="xs" dot>
              {t('products.low_stock') || 'Low'}
            </Badge>
          )}
        </div>
      ),
      align: 'right',
      sortable: true,
    },
    {
      key: 'price',
      header: t('products.standard_price') || 'Price',
      accessor: (product: Product) => formatCurrency(product.standard_price),
      align: 'right',
      sortable: true,
    },
    {
      key: 'cost',
      header: t('products.standard_cost') || 'Cost',
      accessor: (product: Product) => formatCurrency(product.standard_cost),
      align: 'right',
    },
    {
      key: 'status',
      header: t('products.status') || 'Status',
      accessor: (product: Product) => (
        <Badge variant={product.is_active ? 'success' : 'default'} dot>
          {t(product.is_active ? 'common.active' : 'common.inactive')}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'actions',
      header: '',
      accessor: (product: Product) => (
        <Dropdown
          trigger={
            <button className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors">
              <MoreHorizontal className="w-5 h-5" />
            </button>
          }
          items={[
            { label: t('common.view'), icon: <Eye className="w-4 h-4" />, onClick: () => handleRowClick(product) },
            { label: t('common.edit'), icon: <Edit className="w-4 h-4" />, onClick: () => navigate(`/products/${product.id}/edit`) },
            { divider: true },
            { label: t('products.manage_stock'), icon: <Package className="w-4 h-4" />, onClick: () => navigate(`/products/${product.id}/stock`) },
            { label: t('products.view_lots'), icon: <Package className="w-4 h-4" />, onClick: () => navigate(`/products/${product.id}/lots`) },
            { label: t('products.view_movements'), icon: <BarChart2 className="w-4 h-4" />, onClick: () => navigate(`/products/${product.id}/movements`) },
            { divider: true },
            { label: t('common.delete'), icon: <Trash2 className="w-4 h-4" />, danger: true, onClick: () => handleDeleteClick(product) },
          ]}
          align="right"
        />
      ),
      align: 'right',
    },
  ]

  const productTypes = [
    { value: 'raw_material', label: t('products.types.raw_material') || 'Raw Material' },
    { value: 'finished_good', label: t('products.types.finished_good') || 'Finished Good' },
    { value: 'packaging', label: t('products.types.packaging') || 'Packaging' },
    { value: 'consumable', label: t('products.types.consumable') || 'Consumable' },
    { value: 'service', label: t('products.types.service') || 'Service' },
  ]

  const statusOptions = [
    { value: '', label: t('common.all') },
    { value: 'active', label: t('common.active') },
    { value: 'inactive', label: t('common.inactive') },
  ]

  const stockOptions = [
    { value: '', label: t('common.all') },
    { value: 'in_stock', label: t('products.stock.in_stock') || 'In Stock' },
    { value: 'low_stock', label: t('products.stock.low_stock') || 'Low Stock' },
    { value: 'out_of_stock', label: t('products.stock.out_of_stock') || 'Out of Stock' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('products.title') || 'Products'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('products.subtitle') || 'Manage your product catalog and inventory'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />} onClick={() => refetch()}>
            {t('common.refresh')}
          </Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />} onClick={handleExport}>
            {t('common.export')}
          </Button>
          <Button variant="outline" leftIcon={<Upload className="w-4 h-4" />} onClick={handleImport}>
            {t('common.import')}
          </Button>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/products/new')}>
            {t('common.add_product') || 'Add Product'}
          </Button>
        </div>
      </div>

      {/* Toolbar */}
      <DataTableToolbar
        searchValue={search}
        onSearchChange={setSearch}
        searchPlaceholder={t('products.search_placeholder') || 'Search products...'}
        filters={
          <div className="flex flex-wrap items-center gap-2">
            <Select
              value={categoryFilter}
              onChange={setCategoryFilter}
              options={[
                { value: '', label: t('products.category') || 'Category' },
                ...(categories?.map(c => ({
                  value: c.id,
                  label: i18n.language === 'ar' ? c.name_ar : i18n.language === 'en' ? c.name_en : c.name_fr,
                })) || []),
              ]}
              className="w-48"
            />
            <Select
              value={typeFilter}
              onChange={setTypeFilter}
              options={[
                { value: '', label: t('products.type') || 'Type' },
                ...productTypes,
              ]}
              className="w-40"
            />
            <Select
              value={statusFilter}
              onChange={setStatusFilter}
              options={statusOptions}
              className="w-36"
            />
            <Select
              value={stockFilter}
              onChange={setStockFilter}
              options={stockOptions}
              className="w-40"
            />
          </div>
        }
        actions={
          selectedProducts.size > 0 && (
            <div className="flex items-center gap-2">
              <span className="text-sm text-neutral-600 dark:text-neutral-400">
                {selectedProducts.size} {t('common.selected')}
              </span>
              <Button variant="outline" size="sm" onClick={handleBulkDelete} leftIcon={<Trash2 className="w-3 h-3" />}>
                {t('common.delete')}
              </Button>
            </div>
          )
        }
        showColumnPicker
        columns={columns.map(c => ({
          key: c.key,
          label: c.header,
          visible: true,
          onToggle: () => {},
        }))}
      />

      {/* Table */}
      <Table
        columns={columns}
        data={productsData?.items || []}
        keyExtractor={p => p.id}
        onRowClick={handleRowClick}
        selectable={true}
        selectedKeys={selectedProducts}
        onSelectionChange={handleSelectionChange}
        sorting={{ key: sortBy, direction: sortOrder }}
        onSort={handleSort}
        loading={isLoading}
        emptyMessage={t('products.no_products') || 'No products found'}
        striped
        hoverable
        bordered
      />

      {/* Pagination */}
      {productsData && (
        <Pagination
          currentPage={productsData.page}
          totalPages={productsData.total_pages}
          totalItems={productsData.total}
          pageSize={productsData.page_size}
          onPageChange={setPage}
          onPageSizeChange={setPageSize}
          pageSizeOptions={[10, 25, 50, 100]}
        />
      )}

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={deleteDialogOpen}
        onClose={() => setDeleteDialogOpen(false)}
        onConfirm={() => productToDelete && deleteMutation.mutate(productToDelete.id)}
        title={t('products.delete_confirm_title') || 'Delete Product'}
        message={productToDelete
          ? t('products.delete_confirm_message', { name: productToDelete.name_fr })
          : t('products.delete_confirm_generic')}
        confirmText={t('common.delete')}
        cancelText={t('common.cancel')}
        variant="danger"
        loading={deleteMutation.isPending}
      />

      {/* Bulk Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={bulkDeleteOpen}
        onClose={() => setBulkDeleteOpen(false)}
        onConfirm={() => bulkDeleteMutation.mutate(Array.from(selectedProducts))}
        title={t('products.bulk_delete_title') || 'Delete Selected Products'}
        message={t('products.bulk_delete_message', { count: selectedProducts.size })}
        confirmText={t('common.delete')}
        cancelText={t('common.cancel')}
        variant="danger"
        loading={bulkDeleteMutation.isPending}
      />
    </div>
  )
}

function getTypeBadgeVariant(type: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (type) {
    case 'raw_material': return 'primary'
    case 'finished_good': return 'success'
    case 'packaging': return 'info'
    case 'consumable': return 'warning'
    case 'service': return 'secondary'
    default: return 'default'
  }
}