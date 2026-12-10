import axios, { AxiosError, AxiosInstance, InternalAxiosRequestConfig } from 'axios'
import toast from 'react-hot-toast'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

class ApiClient {
  private client: AxiosInstance

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
      timeout: 30000,
    })

    this.setupInterceptors()
  }

  private setupInterceptors() {
    // Request interceptor
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = localStorage.getItem('access_token')
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`
        }
        return config
      },
      (error) => Promise.reject(error)
    )

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest = error.config as InternalAxiosRequestConfig & { _retry?: boolean }

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true

          try {
            const refreshToken = localStorage.getItem('refresh_token')
            if (refreshToken) {
              const response = await axios.post(`${API_BASE_URL}/auth/refresh`, {
                refresh_token: refreshToken,
              })

              const { access_token, refresh_token } = response.data
              localStorage.setItem('access_token', access_token)
              localStorage.setItem('refresh_token', refresh_token)

              if (originalRequest.headers) {
                originalRequest.headers.Authorization = `Bearer ${access_token}`
              }

              return this.client(originalRequest)
            }
          } catch {
            // Refresh failed, redirect to login
            localStorage.removeItem('access_token')
            localStorage.removeItem('refresh_token')
            window.location.href = '/login'
            return Promise.reject(error)
          }
        }

        // Handle other errors
        if (error.response) {
          const message = (error.response.data as any)?.detail || error.response.data?.message || error.message

          if (error.response.status !== 401) {
            toast.error(message)
          }
        } else if (error.code === 'ECONNABORTED') {
          toast.error('Request timeout. Please try again.')
        } else if (!navigator.onLine) {
          toast.error('No internet connection. Please check your network.')
        } else {
          toast.error('Network error. Please try again.')
        }

        return Promise.reject(error)
      }
    )
  }

  // Generic methods
  async get<T>(url: string, params?: Record<string, any>) {
    const response = await this.client.get<T>(url, { params })
    return response.data
  }

  async post<T>(url: string, data?: any) {
    const response = await this.client.post<T>(url, data)
    return response.data
  }

  async put<T>(url: string, data?: any) {
    const response = await this.client.put<T>(url, data)
    return response.data
  }

  async patch<T>(url: string, data?: any) {
    const response = await this.client.patch<T>(url, data)
    return response.data
  }

  async delete<T>(url: string) {
    const response = await this.client.delete<T>(url)
    return response.data
  }

  // File upload
  async upload<T>(url: string, file: File, onProgress?: (progress: number) => void) {
    const formData = new FormData()
    formData.append('file', file)

    const response = await this.client.post<T>(url, formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      onUploadProgress: (progressEvent) => {
        if (progressEvent.total && onProgress) {
          onProgress(Math.round((progressEvent.loaded * 100) / progressEvent.total))
        }
      },
    })
    return response.data
  }

  // Get the underlying axios instance for advanced usage
  getAxiosInstance() {
    return this.client
  }
}

export const api = new ApiClient()

// Auth API
export const authApi = {
  login: (credentials: { email: string; password: string; remember_me?: boolean }) =>
    api.post<{ access_token: string; refresh_token: string; token_type: string; expires_in: number }>('/auth/login', credentials),

  register: (data: { email: string; username: string; full_name: string; password: string; confirm_password: string; phone?: string; language?: string }) =>
    api.post('/auth/register', data),

  logout: (allDevices = false) =>
    api.post('/auth/logout', { all_devices: allDevices }),

  refreshToken: () => {
    const refreshToken = localStorage.getItem('refresh_token')
    return api.post<{ access_token: string; refresh_token: string; token_type: string; expires_in: number }>('/auth/refresh', { refresh_token: refreshToken })
  },

  getProfile: () => api.get('/auth/me'),

  updateProfile: (data: Partial<{ full_name: string; phone: string; language: string; timezone: string; avatar_url: string }>) =>
    api.put('/auth/me', data),

  changePassword: (currentPassword: string, newPassword: string) =>
    api.post('/auth/change-password', { current_password: currentPassword, new_password: newPassword, confirm_password: newPassword }),

  forgotPassword: (email: string) =>
    api.post('/auth/forgot-password', { email }),

  resetPassword: (token: string, newPassword: string) =>
    api.post('/auth/reset-password', { token, new_password: newPassword, confirm_password: newPassword }),
}

// Users API
export const usersApi = {
  list: (params?: { page?: number; page_size?: number; search?: string; status?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/users', { params }),

  get: (id: string) => api.get(`/users/${id}`),

  create: (data: any) => api.post('/users', data),

  update: (id: string, data: any) => api.put(`/users/${id}`, data),

  delete: (id: string) => api.delete(`/users/${id}`),

  bulkAction: (ids: string[], action: string) => api.post('/users/bulk', { user_ids: ids, action }),
}

// Products API
export const productsApi = {
  list: (params?: { page?: number; page_size?: number; search?: string; category_id?: string; product_type?: string; status?: string; low_stock?: boolean; sort_by?: string; sort_order?: string }) =>
    api.get('/products', { params }),

  get: (id: string) => api.get(`/products/${id}`),

  create: (data: any) => api.post('/products', data),

  update: (id: string, data: any) => api.put(`/products/${id}`, data),

  delete: (id: string) => api.delete(`/products/${id}`),

  // Variants
  listVariants: (productId: string) => api.get(`/products/${productId}/variants`),

  createVariant: (productId: string, data: any) => api.post(`/products/${productId}/variants`, data),

  // Categories
  listCategories: (params?: { page?: number; page_size?: number; search?: string; is_deleted?: boolean }) =>
    api.get('/products/categories', { params }),

  getCategoryTree: () => api.get('/products/categories/tree'),

  createCategory: (data: any) => api.post('/products/categories', data),

  // Units
  listUnits: () => api.get('/products/units'),

  createUnit: (data: any) => api.post('/products/units', data),
}

// Suppliers API
export const suppliersApi = {
  list: (params?: { page?: number; page_size?: number; search?: string; status?: string; supplier_type?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/suppliers', { params }),

  get: (id: string) => api.get(`/suppliers/${id}`),

  create: (data: any) => api.post('/suppliers', data),

  update: (id: string, data: any) => api.put(`/suppliers/${id}`, data),

  delete: (id: string) => api.delete(`/suppliers/${id}`),

  // Contacts
  listContacts: (supplierId: string) => api.get(`/suppliers/${supplierId}/contacts`),

  createContact: (supplierId: string, data: any) => api.post(`/suppliers/${supplierId}/contacts`, data),

  // Warehouses
  listWarehouses: () => api.get('/suppliers/warehouses'),

  createWarehouse: (data: any) => api.post('/suppliers/warehouses', data),

  // Purchase Orders
  listPurchaseOrders: (params?: { page?: number; page_size?: number; supplier_id?: string; status?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/suppliers/purchase-orders', { params }),

  createPurchaseOrder: (data: any) => api.post('/suppliers/purchase-orders', data),

  // Purchase Receipts
  createPurchaseReceipt: (data: any) => api.post('/suppliers/purchase-receipts', data),
}

// Customers API
export const customersApi = {
  list: (params?: { page?: number; page_size?: number; search?: string; status?: string; customer_type?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/customers', { params }),

  get: (id: string) => api.get(`/customers/${id}`),

  create: (data: any) => api.post('/customers', data),

  update: (id: string, data: any) => api.put(`/customers/${id}`, data),

  delete: (id: string) => api.delete(`/customers/${id}`),

  // Addresses
  listAddresses: (customerId: string) => api.get(`/customers/${customerId}/addresses`),

  createAddress: (customerId: string, data: any) => api.post(`/customers/${customerId}/addresses`, data),

  // Price Lists
  listPriceLists: () => api.get('/customers/price-lists'),

  // Sales Orders
  listSalesOrders: (params?: { page?: number; page_size?: number; customer_id?: string; status?: string; sales_rep_id?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/customers/sales-orders', { params }),

  createSalesOrder: (data: any) => api.post('/customers/sales-orders', data),

  // Invoices
  listInvoices: (params?: { page?: number; page_size?: number; customer_id?: string; status?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/customers/invoices', { params }),

  createInvoice: (data: any) => api.post('/customers/invoices', data),

  // Payments
  createPayment: (data: any) => api.post('/customers/payments', data),

  // Deliveries
  listDeliveries: (params?: { page?: number; page_size?: number; customer_id?: string; status?: string; driver_id?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/customers/deliveries', { params }),

  createDelivery: (data: any) => api.post('/customers/deliveries', data),
}

// Dashboard API
export const dashboardApi = {
  getStats: () => api.get('/dashboard/stats'),
  getCharts: (params?: { period?: string }) => api.get('/dashboard/charts', { params }),
  getRecentActivity: (limit?: number) => api.get('/dashboard/recent-activity', { params: { limit } }),
}

// Reports API
export const reportsApi = {
  list: (category?: string) => api.get('/reports', { params: { category } }),
  generate: (reportId: string, params: any) => api.post(`/reports/${reportId}/generate`, params),
  export: (reportId: string, format: 'pdf' | 'excel' | 'csv', params: any) =>
    api.post(`/reports/${reportId}/export`, { format, ...params }, { responseType: 'blob' }),
}

// Notifications API
export const notificationsApi = {
  list: (params?: { unread_only?: boolean; limit?: number }) => api.get('/notifications', { params }),
  markAsRead: (id: string) => api.post(`/notifications/${id}/read`),
  markAllAsRead: () => api.post('/notifications/read-all'),
  delete: (id: string) => api.delete(`/notifications/${id}`),
}

// Audit Log API
export const auditLogApi = {
  list: (params?: { page?: number; page_size?: number; user_id?: string; action?: string; entity_type?: string; date_from?: string; date_to?: string }) =>
    api.get('/audit-logs', { params }),
}

// Roles API
export const rolesApi = {
  list: () => api.get('/roles'),
  getPermissions: () => api.get('/roles/permissions'),
  get: (roleId: string) => api.get(`/roles/${roleId}`),
  getUsers: (roleId: string, params?: { page?: number; page_size?: number }) => api.get(`/roles/${roleId}/users`, { params }),
}

// Settings API
export const settingsApi = {
  get: () => api.get('/settings'),
  update: (data: any) => api.put('/settings', data),
}

// Accounting API
export const accountingApi = {
  // Accounts
  listAccounts: (params?: { page?: number; page_size?: number; search?: string; account_type?: string; is_active?: boolean; parent_id?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/accounting/accounts', { params }),

  getAccount: (id: string) => api.get(`/accounting/accounts/${id}`),

  createAccount: (data: any) => api.post('/accounting/accounts', data),

  updateAccount: (id: string, data: any) => api.patch(`/accounting/accounts/${id}`, data),

  deleteAccount: (id: string) => api.delete(`/accounting/accounts/${id}`),

  // Journal Entries
  listJournals: (params?: { page?: number; page_size?: number; search?: string; status?: string; date_from?: string; date_to?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/accounting/journals', { params }),

  getJournal: (id: string) => api.get(`/accounting/journals/${id}`),

  createJournal: (data: any) => api.post('/accounting/journals', data),

  updateJournal: (id: string, data: any) => api.patch(`/accounting/journals/${id}`, data),

  postJournal: (id: string) => api.post(`/accounting/journals/${id}/post`),

  // Invoices
  listInvoices: (params?: { page?: number; page_size?: number; search?: string; status?: string; customer_id?: string; date_from?: string; date_to?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/accounting/invoices', { params }),

  getInvoice: (id: string) => api.get(`/accounting/invoices/${id}`),

  createInvoice: (data: any) => api.post('/accounting/invoices', data),

  updateInvoice: (id: string, data: any) => api.patch(`/accounting/invoices/${id}`, data),

  // Payments
  listPayments: (params?: { page?: number; page_size?: number; search?: string; status?: string; payment_method?: string; customer_id?: string; supplier_id?: string; date_from?: string; date_to?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/accounting/payments', { params }),

  getPayment: (id: string) => api.get(`/accounting/payments/${id}`),

  createPayment: (data: any) => api.post('/accounting/payments', data),

  updatePayment: (id: string, data: any) => api.patch(`/accounting/payments/${id}`, data),
}

// Packaging API
export const packagingApi = {
  // BOMs
  listBOMs: (params?: { page?: number; page_size?: number; search?: string; product_id?: string; is_active?: boolean; sort_by?: string; sort_order?: string }) =>
    api.get('/packaging/boms', { params }),

  getBOM: (id: string) => api.get(`/packaging/boms/${id}`),

  createBOM: (data: any) => api.post('/packaging/boms', data),

  updateBOM: (id: string, data: any) => api.patch(`/packaging/boms/${id}`, data),

  deleteBOM: (id: string) => api.delete(`/packaging/boms/${id}`),

  // Production Orders
  listOrders: (params?: { page?: number; page_size?: number; search?: string; status?: string; priority?: string; bom_id?: string; date_from?: string; date_to?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/packaging/orders', { params }),

  getOrder: (id: string) => api.get(`/packaging/orders/${id}`),

  createOrder: (data: any) => api.post('/packaging/orders', data),

  updateOrder: (id: string, data: any) => api.patch(`/packaging/orders/${id}`, data),

  startOrder: (id: string) => api.post(`/packaging/orders/${id}/start`),

  completeOrder: (id: string, producedQuantity: number) => api.post(`/packaging/orders/${id}/complete`, { produced_quantity: producedQuantity }),

  // Work Centers
  listWorkCenters: (params?: { page?: number; page_size?: number; search?: string; is_active?: boolean; sort_by?: string; sort_order?: string }) =>
    api.get('/packaging/work-centers', { params }),

  getWorkCenter: (id: string) => api.get(`/packaging/work-centers/${id}`),

  createWorkCenter: (data: any) => api.post('/packaging/work-centers', data),

  updateWorkCenter: (id: string, data: any) => api.patch(`/packaging/work-centers/${id}`, data),

  deleteWorkCenter: (id: string) => api.delete(`/packaging/work-centers/${id}`),
}

// Deliveries API
export const deliveriesApi = {
  // Deliveries
  listDeliveries: (params?: { page?: number; page_size?: number; search?: string; status?: string; driver_id?: string; vehicle_id?: string; date_from?: string; date_to?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/deliveries', { params }),

  getDelivery: (id: string) => api.get(`/deliveries/${id}`),

  createDelivery: (data: any) => api.post('/deliveries', data),

  updateDelivery: (id: string, data: any) => api.patch(`/deliveries/${id}`, data),

  assignDelivery: (id: string, driverId?: string, vehicleId?: string) =>
    api.post(`/deliveries/${id}/assign`, { driver_id: driverId, vehicle_id: vehicleId }),

  startDelivery: (id: string) => api.post(`/deliveries/${id}/start`),

  completeDelivery: (id: string, proofOfDeliveryUrl?: string, deliveryNotes?: string) =>
    api.post(`/deliveries/${id}/complete`, { proof_of_delivery_url: proofOfDeliveryUrl, delivery_notes: deliveryNotes }),

  // Routes
  listRoutes: (params?: { page?: number; page_size?: number; search?: string; is_active?: boolean; sort_by?: string; sort_order?: string }) =>
    api.get('/deliveries/routes', { params }),

  getRoute: (id: string) => api.get(`/deliveries/routes/${id}`),

  createRoute: (data: any) => api.post('/deliveries/routes', data),

  updateRoute: (id: string, data: any) => api.patch(`/deliveries/routes/${id}`, data),

  deleteRoute: (id: string) => api.delete(`/deliveries/routes/${id}`),

  // Vehicles
  listVehicles: (params?: { page?: number; page_size?: number; search?: string; status?: string; fuel_type?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/deliveries/vehicles', { params }),

  getVehicle: (id: string) => api.get(`/deliveries/vehicles/${id}`),

  createVehicle: (data: any) => api.post('/deliveries/vehicles', data),

  updateVehicle: (id: string, data: any) => api.patch(`/deliveries/vehicles/${id}`, data),

  deleteVehicle: (id: string) => api.delete(`/deliveries/vehicles/${id}`),

  // Drivers
  listDrivers: (params?: { page?: number; page_size?: number; search?: string; status?: string; sort_by?: string; sort_order?: string }) =>
    api.get('/deliveries/drivers', { params }),

  getDriver: (id: string) => api.get(`/deliveries/drivers/${id}`),

  createDriver: (data: any) => api.post('/deliveries/drivers', data),

  updateDriver: (id: string, data: any) => api.patch(`/deliveries/drivers/${id}`, data),

  deleteDriver: (id: string) => api.delete(`/deliveries/drivers/${id}`),
}

// Inventory API
export const inventoryApi = {
  // Lots
  getAvailableLots: (productId: string, warehouseId: string, onlyPositive = true) =>
    api.get(`/inventory/lots/${productId}/${warehouseId}`, { params: { only_positive: onlyPositive } }),

  receiveStock: (data: {
    product_id: string
    warehouse_id: string
    lot_number: string
    quantity: number
    unit_cost: number
    expiry_date?: string
    manufacture_date?: string
    supplier_lot_number?: string
    reference_type?: string
    reference_id?: string
    reference_number?: string
    notes?: string
  }) => api.post('/inventory/receive', data),

  consumeStock: (data: {
    product_id: string
    warehouse_id: string
    quantity: number
    movement_type: string
    reference_type?: string
    reference_id?: string
    reference_number?: string
    notes?: string
    allow_partial?: boolean
  }) => api.post('/inventory/consume', data),

  getProductStock: (productId: string, warehouseId?: string) =>
    api.get(`/inventory/stock/${productId}`, { params: { warehouse_id: warehouseId } }),

  getExpiringLots: (days = 30, warehouseId?: string) =>
    api.get('/inventory/alerts/expiring', { params: { days, warehouse_id: warehouseId } }),

  getLowStockProducts: (warehouseId?: string) =>
    api.get('/inventory/alerts/low-stock', { params: { warehouse_id: warehouseId } }),

  // Warehouses (reuse from suppliers)
  listWarehouses: () => api.get('/suppliers/warehouses'),

  // Products with lot tracking
  listProducts: (params?: { track_lots?: boolean; track_expiry?: boolean }) =>
    api.get('/products', { params }),
}

// Health check
export const healthApi = {
  check: () => api.get('/health'),
}

export default api