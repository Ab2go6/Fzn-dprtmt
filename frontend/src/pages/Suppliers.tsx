import { useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn, formatCurrency, formatDate } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Input, Select, Badge, Table, DataTableToolbar, Pagination, Dropdown, Modal, ConfirmDialog, Tabs, TabPanel } from '@/components/ui'
import { supplierSchema, type SupplierFormData } from '@/utils/validation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import {
  Plus,
  Search,
  Filter,
  Eye,
  Edit,
  Trash2,
  Building2,
  ClipboardList,
  Truck,
  Warehouse,
  FileText,
  Download,
  Upload,
  MoreHorizontal,
  Mail,
  Phone,
  MapPin,
  CreditCard,
  RefreshCw,
} from 'lucide-react'

interface Supplier {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  trade_name_fr: string | null
  trade_name_ar: string | null
  trade_name_en: string | null
  supplier_type: string
  tax_id: string | null
  vat_number: string | null
  rc_number: string | null
  email: string | null
  phone: string | null
  mobile: string | null
  fax: string | null
  website: string | null
  address_line1: string | null
  address_line2: string | null
  city: string | null
  state_province: string | null
  postal_code: string | null
  country: string
  bank_name: string | null
  bank_account: string | null
  iban: string | null
  swift_bic: string | null
  payment_terms: string
  credit_limit: number
  currency: string
  discount_percent: number
  contact_person: string | null
  contact_email: string | null
  contact_phone: string | null
  notes_fr: string | null
  notes_ar: string | null
  notes_en: string | null
  is_active: boolean
  is_deleted: boolean
  created_at: string
  updated_at: string
  total_orders?: number
  total_spent?: number
  outstanding_balance?: number
}

interface SuppliersResponse {
  items: Supplier[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}

export const Suppliers = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isRTL = i18n.language === 'ar'

  // State
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(25)
  const [search, setSearch] = useState('')
  const [typeFilter, setTypeFilter] = useState('')
  const [statusFilter, setStatusFilter] = useState('')
  const [countryFilter, setCountryFilter] = useState('')
  const [sortBy, setSortBy] = useState<'name' | 'code' | 'created_at' | 'total_spent'>('name')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [selectedSuppliers, setSelectedSuppliers] = useState<Set<string>>(new Set())
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [supplierToDelete, setSupplierToDelete] = useState<Supplier | null>(null)
  const [activeTab, setActiveTab] = useState<'list' | 'orders' | 'receipts' | 'warehouses'>('list')

  // Fetch suppliers
  const { data: suppliersData, isLoading, isFetching, refetch } = useQuery({
    queryKey: ['suppliers', { page, pageSize, search, typeFilter, statusFilter, countryFilter, sortBy, sortOrder }],
    queryFn: () => api.get<SuppliersResponse>('/suppliers', {
      params: {
        page,
        page_size: pageSize,
        search: search || undefined,
        supplier_type: typeFilter || undefined,
        is_active: statusFilter === 'active' ? true : statusFilter === 'inactive' ? false : undefined,
        country: countryFilter || undefined,
        sort_by: sortBy,
        sort_order: sortOrder,
      },
    }),
  })

  // Mutations
  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/suppliers/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['suppliers'] })
      setDeleteDialogOpen(false)
      setSupplierToDelete(null)
    },
  })

  const toggleStatusMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: string; is_active: boolean }) =>
      api.patch(`/suppliers/${id}`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['suppliers'] }),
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

  const handleSelectionChange = (keys: Set<string>) => setSelectedSuppliers(keys)

  const handleRowClick = (supplier: Supplier) => {
    navigate(`/suppliers/${supplier.id}`)
  }

  const handleDeleteClick = (supplier: Supplier) => {
    setSupplierToDelete(supplier)
    setDeleteDialogOpen(true)
  }

  const handleExport = async () => {
    try {
      const blob = await api.get('/suppliers/export', {
        params: {
          search: search || undefined,
          supplier_type: typeFilter || undefined,
        },
        responseType: 'blob',
      })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `suppliers-${new Date().toISOString().split('T')[0]}.xlsx`
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Export failed:', error)
    }
  }

  // Columns
  const columns = [
    {
      key: 'name',
      header: t('suppliers.name') || 'Name',
      accessor: (supplier: Supplier) => (
        <div>
          <p className="font-medium text-neutral-900 dark:text-neutral-100">
            {i18n.language === 'ar' ? supplier.name_ar : i18n.language === 'en' ? supplier.name_en : supplier.name_fr}
          </p>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">{supplier.code}</p>
          {supplier.trade_name_fr && (
            <p className="text-xs text-neutral-400 dark:text-neutral-500">
              {i18n.language === 'ar' ? supplier.trade_name_ar : i18n.language === 'en' ? supplier.trade_name_en : supplier.trade_name_fr}
            </p>
          )}
        </div>
      ),
      sortable: true,
    },
    {
      key: 'type',
      header: t('suppliers.type') || 'Type',
      accessor: (supplier: Supplier) => (
        <Badge variant={getTypeBadgeVariant(supplier.supplier_type)}>
          {t(`suppliers.types.${supplier.supplier_type}`) || supplier.supplier_type}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'contact',
      header: t('suppliers.contact') || 'Contact',
      accessor: (supplier: Supplier) => (
        <div className="space-y-1">
          {supplier.contact_person && (
            <p className="text-sm text-neutral-900 dark:text-neutral-100">{supplier.contact_person}</p>
          )}
          {supplier.email && (
            <a href={`mailto:${supplier.email}`} className="text-xs text-primary-600 hover:text-primary-700 flex items-center gap-1">
              <Mail className="w-3 h-3" />
              {supplier.email}
            </a>
          )}
          {supplier.phone && (
            <a href={`tel:${supplier.phone}`} className="text-xs text-neutral-600 dark:text-neutral-400 flex items-center gap-1">
              <Phone className="w-3 h-3" />
              {supplier.phone}
            </a>
          )}
        </div>
      ),
    },
    {
      key: 'location',
      header: t('suppliers.location') || 'Location',
      accessor: (supplier: Supplier) => {
        const parts = [supplier.city, supplier.state_province, supplier.country].filter(Boolean)
        return parts.join(', ') || '-'
      },
    },
    {
      key: 'payment_terms',
      header: t('suppliers.payment_terms') || 'Payment Terms',
      accessor: (supplier: Supplier) => (
        <Badge variant="secondary">
          {t(`suppliers.payment_terms.${supplier.payment_terms}`) || supplier.payment_terms}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'credit_limit',
      header: t('suppliers.credit_limit') || 'Credit Limit',
      accessor: (supplier: Supplier) => formatCurrency(supplier.credit_limit, supplier.currency),
      align: 'right',
      sortable: true,
    },
    {
      key: 'stats',
      header: t('suppliers.stats') || 'Stats',
      accessor: (supplier: Supplier) => (
        <div className="text-right space-y-1">
          <p className="text-sm font-medium text-neutral-900 dark:text-neutral-100">
            {formatCurrency(supplier.total_spent || 0, supplier.currency)}
          </p>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">
            {supplier.total_orders || 0} {t('suppliers.orders_count') || 'orders'}
          </p>
          {supplier.outstanding_balance && supplier.outstanding_balance > 0 && (
            <p className="text-xs text-amber-600 dark:text-amber-400">
              {t('suppliers.outstanding')} {formatCurrency(supplier.outstanding_balance, supplier.currency)}
            </p>
          )}
        </div>
      ),
      align: 'right',
    },
    {
      key: 'status',
      header: t('suppliers.status') || 'Status',
      accessor: (supplier: Supplier) => (
        <Badge variant={supplier.is_active ? 'success' : 'default'} dot>
          {t(supplier.is_active ? 'common.active' : 'common.inactive')}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'actions',
      header: '',
      accessor: (supplier: Supplier) => (
        <Dropdown
          trigger={
            <button className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors">
              <MoreHorizontal className="w-5 h-5" />
            </button>
          }
          items={[
            { label: t('common.view'), icon: <Eye className="w-4 h-4" />, onClick: () => handleRowClick(supplier) },
            { label: t('common.edit'), icon: <Edit className="w-4 h-4" />, onClick: () => navigate(`/suppliers/${supplier.id}/edit`) },
            { divider: true },
            { label: t('suppliers.new_order'), icon: <ClipboardList className="w-4 h-4" />, onClick: () => navigate(`/suppliers/orders/new?supplier=${supplier.id}`) },
            { label: t('suppliers.new_receipt'), icon: <Truck className="w-4 h-4" />, onClick: () => navigate(`/suppliers/receipts/new?supplier=${supplier.id}`) },
            { label: t('suppliers.view_documents'), icon: <FileText className="w-4 h-4" />, onClick: () => navigate(`/suppliers/${supplier.id}/documents`) },
            { divider: true },
            { label: t('common.delete'), icon: <Trash2 className="w-4 h-4" />, danger: true, onClick: () => handleDeleteClick(supplier) },
          ]}
          align="right"
        />
      ),
      align: 'right',
    },
  ]

  const supplierTypes = [
    { value: 'manufacturer', label: t('suppliers.types.manufacturer') || 'Manufacturer' },
    { value: 'distributor', label: t('suppliers.types.distributor') || 'Distributor' },
    { value: 'importer', label: t('suppliers.types.importer') || 'Importer' },
    { value: 'local_producer', label: t('suppliers.types.local_producer') || 'Local Producer' },
    { value: 'service_provider', label: t('suppliers.types.service_provider') || 'Service Provider' },
  ]

  const statusOptions = [
    { value: '', label: t('common.all') },
    { value: 'active', label: t('common.active') },
    { value: 'inactive', label: t('common.inactive') },
  ]

  const paymentTermsOptions = [
    { value: 'cash', label: t('suppliers.payment_terms.cash') || 'Cash' },
    { value: 'net_15', label: 'Net 15' },
    { value: 'net_30', label: 'Net 30' },
    { value: 'net_45', label: 'Net 45' },
    { value: 'net_60', label: 'Net 60' },
    { value: 'net_90', label: 'Net 90' },
    { value: 'advance_30', label: t('suppliers.payment_terms.advance_30') || 'Advance 30%' },
    { value: 'advance_50', label: t('suppliers.payment_terms.advance_50') || 'Advance 50%' },
    { value: 'letter_of_credit', label: t('suppliers.payment_terms.letter_of_credit') || 'Letter of Credit' },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('suppliers.title') || 'Suppliers'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('suppliers.subtitle') || 'Manage your suppliers and procurement'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />} onClick={() => refetch()}>
            {t('common.refresh')}
          </Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />} onClick={handleExport}>
            {t('common.export')}
          </Button>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/suppliers/new')}>
            {t('common.add_supplier') || 'Add Supplier'}
          </Button>
        </div>
      </div>

      {/* Tabs */}
      <Tabs
        tabs={[
          { id: 'list', label: t('suppliers.tab.suppliers') || 'Suppliers' },
          { id: 'orders', label: t('suppliers.tab.orders') || 'Purchase Orders' },
          { id: 'receipts', label: t('suppliers.tab.receipts') || 'Receipts' },
          { id: 'warehouses', label: t('suppliers.tab.warehouses') || 'Warehouses' },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {activeTab === 'list' && (
        <>
          {/* Toolbar */}
          <DataTableToolbar
            searchValue={search}
            onSearchChange={setSearch}
            searchPlaceholder={t('suppliers.search_placeholder') || 'Search suppliers...'}
            filters={
              <div className="flex flex-wrap items-center gap-2">
                <Select
                  value={typeFilter}
                  onChange={setTypeFilter}
                  options={[
                    { value: '', label: t('suppliers.type') || 'Type' },
                    ...supplierTypes,
                  ]}
                  className="w-48"
                />
                <Select
                  value={statusFilter}
                  onChange={setStatusFilter}
                  options={statusOptions}
                  className="w-36"
                />
                <Select
                  value={countryFilter}
                  onChange={setCountryFilter}
                  options={[
                    { value: '', label: t('suppliers.country') || 'Country' },
                    { value: 'Morocco', label: 'Morocco' },
                    { value: 'France', label: 'France' },
                    { value: 'Spain', label: 'Spain' },
                    { value: 'China', label: 'China' },
                    { value: 'Turkey', label: 'Turkey' },
                    { value: 'Italy', label: 'Italy' },
                  ]}
                  className="w-40"
                />
              </div>
            }
            actions={
              selectedSuppliers.size > 0 && (
                <div className="flex items-center gap-2">
                  <span className="text-sm text-neutral-600 dark:text-neutral-400">
                    {selectedSuppliers.size} {t('common.selected')}
                  </span>
                  <Button variant="outline" size="sm" onClick={() => {}} leftIcon={<Trash2 className="w-3 h-3" />}>
                    {t('common.delete')}
                  </Button>
                </div>
              )
            }
          />

          {/* Table */}
          <Table
            columns={columns}
            data={suppliersData?.items || []}
            keyExtractor={s => s.id}
            onRowClick={handleRowClick}
            selectable={true}
            selectedKeys={selectedSuppliers}
            onSelectionChange={handleSelectionChange}
            sorting={{ key: sortBy, direction: sortOrder }}
            onSort={handleSort}
            loading={isLoading}
            emptyMessage={t('suppliers.no_suppliers') || 'No suppliers found'}
            striped
            hoverable
            bordered
          />

          {/* Pagination */}
          {suppliersData && (
            <Pagination
              currentPage={suppliersData.page}
              totalPages={suppliersData.total_pages}
              totalItems={suppliersData.total}
              pageSize={suppliersData.page_size}
              onPageChange={setPage}
              onPageSizeChange={setPageSize}
              pageSizeOptions={[10, 25, 50, 100]}
            />
          )}

          {/* Delete Confirmation Dialog */}
          <ConfirmDialog
            isOpen={deleteDialogOpen}
            onClose={() => setDeleteDialogOpen(false)}
            onConfirm={() => supplierToDelete && deleteMutation.mutate(supplierToDelete.id)}
            title={t('suppliers.delete_confirm_title') || 'Delete Supplier'}
            message={supplierToDelete
              ? t('suppliers.delete_confirm_message', { name: supplierToDelete.name_fr })
              : t('suppliers.delete_confirm_generic')}
            confirmText={t('common.delete')}
            cancelText={t('common.cancel')}
            variant="danger"
            loading={deleteMutation.isPending}
          />
        </>
      )}

      {activeTab === 'orders' && (
        <PurchaseOrdersTab />
      )}

      {activeTab === 'receipts' && (
        <ReceiptsTab />
      )}

      {activeTab === 'warehouses' && (
        <WarehousesTab />
      )}
    </div>
  )
}

// Sub-components for tabs
const PurchaseOrdersTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Purchase Orders</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Purchase Order</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <ClipboardList className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Purchase orders tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

const ReceiptsTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Receipts</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Receipt</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <Truck className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Receipts tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

const WarehousesTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Warehouses</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Warehouse</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <Warehouse className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Warehouses tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

function getTypeBadgeVariant(type: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (type) {
    case 'manufacturer': return 'primary'
    case 'distributor': return 'secondary'
    case 'importer': return 'info'
    case 'local_producer': return 'success'
    case 'service_provider': return 'warning'
    default: return 'default'
  }
}