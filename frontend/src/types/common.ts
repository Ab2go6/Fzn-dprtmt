export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
  has_next: boolean
  has_prev: boolean
}

export interface FilterParams {
  page?: number
  page_size?: number
  search?: string
  sort_by?: string
  sort_order?: 'asc' | 'desc'
  date_from?: string
  date_to?: string
  status?: string
  is_deleted?: boolean
  [key: string]: any
}

export interface SelectOption {
  value: string
  label_fr: string
  label_ar: string
  label_en: string
  disabled?: boolean
}

export interface StatsCard {
  label_fr: string
  label_ar: string
  label_en: string
  value: any
  change?: number
  change_label_fr?: string
  change_label_ar?: string
  change_label_en?: string
  icon?: string
  color?: string
}

export interface ChartDataPoint {
  label: string
  value: number
  category?: string
}

export interface ChartDataset {
  label_fr: string
  label_ar: string
  label_en: string
  data: number[]
  background_color?: string
  border_color?: string
}

export interface ChartResponse {
  labels: string[]
  datasets: ChartDataset[]
}

export interface MessageResponse {
  message: string
  detail?: string
}

export interface ErrorResponse {
  error: string
  code: string
  detail?: string
  field?: string
}

export interface BulkActionRequest {
  ids: string[]
  action: string
}

export interface BulkActionResponse {
  success: number
  failed: number
  errors: Array<{ id: string; error: string }>
}

export interface FileUploadResponse {
  filename: string
  url: string
  size: number
  mime_type: string
}

export interface HealthCheckResponse {
  status: string
  version: string
  environment: string
  database: string
  timestamp: number
}