import { useState, useCallback } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn, formatCurrency, formatDate } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Input, Select, Badge, Table, DataTableToolbar, Pagination, Dropdown, Modal, ConfirmDialog, Tabs, TabPanel } from '@/components/ui'
import { customerSchema, type CustomerFormData } from '@/utils/validation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import {
  Plus,
  Search,
  Filter,
  Eye,
  Edit,
  Trash2,
  Users,
  ShoppingCart,
  FileText,
  CreditCard,
  BarChart2,
  Download,
  Upload,
  MoreHorizontal,
  Mail,
  Phone,
  MapPin,
  RefreshCw,
  DollarSign,
} from 'lucide-react'

interface Customer {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  trade_name_fr: string | null
  trade_name_ar: string | null
  trade_name_en: string | null
  customer_type: string
  tax_id: string | null
  vat_number: string | null
  rc_number: string | null
  email: string | null
  phone: string | null
  mobile: string | null
  fax: string | null
  website: string | null
  billing_address: string | null
  billing_city: string | null
  billing_state: string | null
  billing_postal_code: string | null
  billing_country: string
  shipping_address: string | null
  shipping_city: string | null
  shipping_state: string | null
  shipping_postal_code: string | null
  shipping_country: string
  payment_terms: string
  credit_limit: number
  currency: string
  discount_percent: number
  price_list_id: string | null
  sales_rep_id: string | null
  referral_source: string | null
  notes_fr: string | null
  notes_ar: string | null
  notes_en: string | null
  internal_notes: string | null
  is_active: boolean
  is_deleted: boolean
  created_at: string
  updated_at: string
  total_orders?: number
  total_revenue?: number
  outstanding_balance?: number
  last_order_date?: string | null
}

interface CustomersResponse {
  items: Customer[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}

export const Customers = () => {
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
  const [sortBy, setSortBy] = useState<'name' | 'code' | 'created_at' | 'total_revenue'>('name')
  const [sortOrder, setSortOrder] = useState<'asc' | 'desc'>('asc')
  const [selectedCustomers, setSelectedCustomers] = useState<Set<string>>(new Set())
  const [deleteDialogOpen, setDeleteDialogOpen] = useState(false)
  const [customerToDelete, setCustomerToDelete] = useState<Customer | null>(null)
  const [activeTab, setActiveTab] = useState<'list' | 'orders' | 'invoices' | 'payments' | 'price_lists'>('list')

  // Fetch customers
  const { data: customersData, isLoading, isFetching, refetch } = useQuery({
    queryKey: ['customers', { page, pageSize, search, typeFilter, statusFilter, countryFilter, sortBy, sortOrder }],
    queryFn: () => api.get<CustomersResponse>('/customers', {
      params: {
        page,
        page_size: pageSize,
        search: search || undefined,
        customer_type: typeFilter || undefined,
        is_active: statusFilter === 'active' ? true : statusFilter === 'inactive' ? false : undefined,
        country: countryFilter || undefined,
        sort_by: sortBy,
        sort_order: sortOrder,
      },
    }),
  })

  // Mutations
  const deleteMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/customers/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['customers'] })
      setDeleteDialogOpen(false)
      setCustomerToDelete(null)
    },
  })

  const toggleStatusMutation = useMutation({
    mutationFn: ({ id, is_active }: { id: string; is_active: boolean }) =>
      api.patch(`/customers/${id}`, { is_active }),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['customers'] }),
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

  const handleSelectionChange = (keys: Set<string>) => setSelectedCustomers(keys)

  const handleRowClick = (customer: Customer) => {
    navigate(`/customers/${customer.id}`)
  }

  const handleDeleteClick = (customer: Customer) => {
    setCustomerToDelete(customer)
    setDeleteDialogOpen(true)
  }

  const handleExport = async () => {
    try {
      const blob = await api.get('/customers/export', {
        params: {
          search: search || undefined,
          customer_type: typeFilter || undefined,
        },
        responseType: 'blob',
      })
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = `customers-${new Date().toISOString().split('T')[0]}.xlsx`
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
      header: t('customers.name') || 'Name',
      accessor: (customer: Customer) => (
        <div>
          <p className="font-medium text-neutral-900 dark:text-neutral-100">
            {i18n.language === 'ar' ? customer.name_ar : i18n.language === 'en' ? customer.name_en : customer.name_fr}
          </p>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">{customer.code}</p>
          {customer.trade_name_fr && (
            <p className="text-xs text-neutral-400 dark:text-neutral-500">
              {i18n.language === 'ar' ? customer.trade_name_ar : i18n.language === 'en' ? customer.trade_name_en : customer.trade_name_fr}
            </p>
          )}
        </div>
      ),
      sortable: true,
    },
    {
      key: 'type',
      header: t('customers.type') || 'Type',
      accessor: (customer: Customer) => (
        <Badge variant={getTypeBadgeVariant(customer.customer_type)}>
          {t(`customers.types.${customer.customer_type}`) || customer.customer_type}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'contact',
      header: t('customers.contact') || 'Contact',
      accessor: (customer: Customer) => (
        <div className="space-y-1">
          {customer.email && (
            <a href={`mailto:${customer.email}`} className="text-xs text-primary-600 hover:text-primary-700 flex items-center gap-1">
              <Mail className="w-3 h-3" />
              {customer.email}
            </a>
          )}
          {customer.phone && (
            <a href={`tel:${customer.phone}`} className="text-xs text-neutral-600 dark:text-neutral-400 flex items-center gap-1">
              <Phone className="w-3 h-3" />
              {customer.phone}
            </a>
          )}
          {customer.mobile && (
            <a href={`tel:${customer.mobile}`} className="text-xs text-neutral-600 dark:text-neutral-400 flex items-center gap-1">
              <Phone className="w-3 h-3" />
              {customer.mobile}
            </a>
          )}
        </div>
      ),
    },
    {
      key: 'location',
      header: t('customers.location') || 'Location',
      accessor: (customer: Customer) => {
        const parts = [customer.billing_city, customer.billing_state, customer.billing_country].filter(Boolean)
        return parts.join(', ') || '-'
      },
    },
    {
      key: 'payment_terms',
      header: t('customers.payment_terms') || 'Payment Terms',
      accessor: (customer: Customer) => (
        <Badge variant="secondary">
          {t(`customers.payment_terms.${customer.payment_terms}`) || customer.payment_terms}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'credit_limit',
      header: t('customers.credit_limit') || 'Credit Limit',
      accessor: (customer: Customer) => formatCurrency(customer.credit_limit, customer.currency),
      align: 'right',
      sortable: true,
    },
    {
      key: 'stats',
      header: t('customers.stats') || 'Stats',
      accessor: (customer: Customer) => (
        <div className="text-right space-y-1">
          <p className="text-sm font-medium text-neutral-900 dark:text-neutral-100">
            {formatCurrency(customer.total_revenue || 0, customer.currency)}
          </p>
          <p className="text-xs text-neutral-500 dark:text-neutral-400">
            {customer.total_orders || 0} {t('customers.orders_count') || 'orders'}
          </p>
          {customer.outstanding_balance && customer.outstanding_balance > 0 && (
            <p className="text-xs text-amber-600 dark:text-amber-400">
              {t('customers.outstanding')} {formatCurrency(customer.outstanding_balance, customer.currency)}
            </p>
          )}
          {customer.last_order_date && (
            <p className="text-xs text-neutral-400 dark:text-neutral-500">
              {t('customers.last_order')} {formatDate(customer.last_order_date)}
            </p>
          )}
        </div>
      ),
      align: 'right',
    },
    {
      key: 'status',
      header: t('customers.status') || 'Status',
      accessor: (customer: Customer) => (
        <Badge variant={customer.is_active ? 'success' : 'default'} dot>
          {t(customer.is_active ? 'common.active' : 'common.inactive')}
        </Badge>
      ),
      sortable: true,
    },
    {
      key: 'actions',
      header: '',
      accessor: (customer: Customer) => (
        <Dropdown
          trigger={
            <button className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors">
              <MoreHorizontal className="w-5 h-5" />
            </button>
          }
          items={[
            { label: t('common.view'), icon: <Eye className="w-4 h-4" />, onClick: () => handleRowClick(customer) },
            { label: t('common.edit'), icon: <Edit className="w-4 h-4" />, onClick: () => navigate(`/customers/${customer.id}/edit`) },
            { divider: true },
            { label: t('customers.new_order'), icon: <ShoppingCart className="w-4 h-4" />, onClick: () => navigate(`/customers/orders/new?customer=${customer.id}`) },
            { label: t('customers.new_invoice'), icon: <FileText className="w-4 h-4" />, onClick: () => navigate(`/customers/invoices/new?customer=${customer.id}`) },
            { label: t('customers.new_payment'), icon: <CreditCard className="w-4 h-4" />, onClick: () => navigate(`/customers/payments/new?customer=${customer.id}`) },
            { label: t('customers.view_statement'), icon: <DollarSign className="w-4 h-4" />, onClick: () => navigate(`/customers/${customer.id}/statement`) },
            { divider: true },
            { label: t('common.delete'), icon: <Trash2 className="w-4 h-4" />, danger: true, onClick: () => handleDeleteClick(customer) },
          ]}
          align="right"
        />
      ),
      align: 'right',
    },
  ]

  const customerTypes = [
    { value: 'retail', label: t('customers.types.retail') || 'Retail' },
    { value: 'wholesale', label: t('customers.types.wholesale') || 'Wholesale' },
    { value: 'horeca', label: t('customers.types.horeca') || 'HoReCa' },
    { value: 'corporate', label: t('customers.types.corporate') || 'Corporate' },
    { value: 'online', label: t('customers.types.online') || 'Online' },
    { value: 'export', label: t('customers.types.export') || 'Export' },
  ]

  const statusOptions = [
    { value: '', label: t('common.all') },
    { value: 'active', label: t('common.active') },
    { value: 'inactive', label: t('common.inactive') },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('customers.title') || 'Customers'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('customers.subtitle') || 'Manage your customers and sales'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />} onClick={() => refetch()}>
            {t('common.refresh')}
          </Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />} onClick={handleExport}>
            {t('common.export')}
          </Button>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/customers/new')}>
            {t('common.add_customer') || 'Add Customer'}
          </Button>
        </div>
      </div>

      {/* Tabs */}
      <Tabs
        tabs={[
          { id: 'list', label: t('customers.tab.customers') || 'Customers' },
          { id: 'orders', label: t('customers.tab.orders') || 'Sales Orders' },
          { id: 'invoices', label: t('customers.tab.invoices') || 'Invoices' },
          { id: 'payments', label: t('customers.tab.payments') || 'Payments' },
          { id: 'price_lists', label: t('customers.tab.price_lists') || 'Price Lists' },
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
            searchPlaceholder={t('customers.search_placeholder') || 'Search customers...'}
            filters={
              <div className="flex flex-wrap items-center gap-2">
                <Select
                  value={typeFilter}
                  onChange={setTypeFilter}
                  options={[
                    { value: '', label: t('customers.type') || 'Type' },
                    ...customerTypes,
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
                    { value: '', label: t('customers.country') || 'Country' },
                    { value: 'Morocco', label: 'Morocco' },
                    { value: 'France', label: 'France' },
                    { value: 'Spain', label: 'Spain' },
                    { value: 'Algeria', label: 'Algeria' },
                    { value: 'Tunisia', label: 'Tunisia' },
                    { value: 'Mauritania', label: 'Mauritania' },
                    { value: 'Senegal', label: 'Senegal' },
                  ]}
                  className="w-40"
                />
              </div>
            }
            actions={
              selectedCustomers.size > 0 && (
                <div className="flex items-center gap-2">
                  <span className="text-sm text-neutral-600 dark:text-neutral-400">
                    {selectedCustomers.size} {t('common.selected')}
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
            data={customersData?.items || []}
            keyExtractor={c => c.id}
            onRowClick={handleRowClick}
            selectable={true}
            selectedKeys={selectedCustomers}
            onSelectionChange={handleSelectionChange}
            sorting={{ key: sortBy, direction: sortOrder }}
            onSort={handleSort}
            loading={isLoading}
            emptyMessage={t('customers.no_customers') || 'No customers found'}
            striped
            hoverable
            bordered
          />

          {/* Pagination */}
          {customersData && (
            <Pagination
              currentPage={customersData.page}
              totalPages={customersData.total_pages}
              totalItems={customersData.total}
              pageSize={customersData.page_size}
              onPageChange={setPage}
              onPageSizeChange={setPageSize}
              pageSizeOptions={[10, 25, 50, 100]}
            />
          )}

          {/* Delete Confirmation Dialog */}
          <ConfirmDialog
            isOpen={deleteDialogOpen}
            onClose={() => setDeleteDialogOpen(false)}
            onConfirm={() => customerToDelete && deleteMutation.mutate(customerToDelete.id)}
            title={t('customers.delete_confirm_title') || 'Delete Customer'}
            message={customerToDelete
              ? t('customers.delete_confirm_message', { name: customerToDelete.name_fr })
              : t('customers.delete_confirm_generic')}
            confirmText={t('common.delete')}
            cancelText={t('common.cancel')}
            variant="danger"
            loading={deleteMutation.isPending}
          />
        </>
      )}

      {activeTab === 'orders' && (
        <OrdersTab />
      )}

      {activeTab === 'invoices' && (
        <InvoicesTab />
      )}

      {activeTab === 'payments' && (
        <PaymentsTab />
      )}

      {activeTab === 'price_lists' && (
        <PriceListsTab />
      )}
    </div>
  )
}

// Sub-components for tabs
const OrdersTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Sales Orders</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Sales Order</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <ShoppingCart className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Sales orders tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

const InvoicesTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Invoices</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Invoice</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <FileText className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Invoices tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

const PaymentsTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Payments</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>Record Payment</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <CreditCard className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Payments tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

const PriceListsTab = () => (
  <div className="space-y-4">
    <div className="flex items-center justify-between">
      <h2 className="text-lg font-semibold">Price Lists</h2>
      <Button leftIcon={<Plus className="w-4 h-4" />}>New Price List</Button>
    </div>
    <Card>
      <CardContent className="py-12 text-center">
        <BarChart2 className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
        <p className="text-neutral-500 dark:text-neutral-400">Price lists tab - to be implemented</p>
      </CardContent>
    </Card>
  </div>
)

function getTypeBadgeVariant(type: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (type) {
    case 'retail': return 'default'
    case 'wholesale': return 'primary'
    case 'horeca': return 'info'
    case 'corporate': return 'secondary'
    case 'online': return 'success'
    case 'export': return 'warning'
    default: return 'default'
  }
}