import { forwardRef, useMemo, HTMLAttributes } from 'react'
import { cn } from '@/utils/helpers'
import { ChevronUp, ChevronDown, Check, Minus } from 'lucide-react'

export interface Column<T> {
  key: string
  header: string
  accessor: (item: T) => React.ReactNode
  sortable?: boolean
  width?: string
  align?: 'left' | 'center' | 'right'
  className?: string
  headerClassName?: string
  render?: (value: any, item: T, index: number) => React.ReactNode
}

export interface TableProps<T> extends HTMLAttributes<HTMLTableElement> {
  columns: Column<T>[]
  data: T[]
  keyExtractor: (item: T) => string
  onRowClick?: (item: T) => void
  selectable?: boolean
  selectedKeys?: Set<string>
  onSelectionChange?: (keys: Set<string>) => void
  sorting?: { key: string; direction: 'asc' | 'desc' } | null
  onSort?: (key: string, direction: 'asc' | 'desc') => void
  loading?: boolean
  emptyMessage?: string
  striped?: boolean
  hoverable?: boolean
  bordered?: boolean
  compact?: boolean
}

function TableHeader<T>({
  columns,
  sorting,
  onSort,
  selectable,
  selectedKeys,
  onSelectionChange,
  compact,
}: {
  columns: Column<T>[]
  sorting: TableProps<T>['sorting']
  onSort: TableProps<T>['onSort']
  selectable: boolean
  selectedKeys: Set<string> | undefined
  onSelectionChange: TableProps<T>['onSelectionChange']
  compact: boolean
}) {
  const allSelected = selectedKeys && selectedKeys.size > 0

  const handleSelectAll = () => {
    if (!onSelectionChange) return
    if (allSelected) {
      onSelectionChange(new Set())
    }
  }

  const handleSort = (key: string) => {
    if (!onSort) return
    const currentDirection = sorting?.key === key ? sorting.direction : null
    const newDirection = currentDirection === 'asc' ? 'desc' : 'asc'
    onSort(key, newDirection)
  }

  return (
    <thead className="bg-neutral-50 dark:bg-neutral-800/50">
      <tr className="border-b border-neutral-200 dark:border-neutral-700">
        {selectable && (
          <th
            className={cn(
              'px-4 py-3 text-left',
              compact && 'py-2'
            )}
          >
            <input
              type="checkbox"
              checked={allSelected}
              onChange={handleSelectAll}
              className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
              aria-label="Select all rows"
            />
          </th>
        )}
        {columns.map((column) => (
          <th
            key={column.key}
            style={{ width: column.width }}
            className={cn(
              'px-4 py-3 text-left font-medium text-sm text-neutral-500 dark:text-neutral-400 uppercase tracking-wider',
              column.align === 'center' && 'text-center',
              column.align === 'right' && 'text-right',
              column.sortable && 'cursor-pointer select-none hover:text-neutral-700 dark:hover:text-neutral-300',
              compact && 'py-2',
              column.headerClassName
            )}
            onClick={() => column.sortable && handleSort(column.key)}
            aria-sort={sorting?.key === column.key ? (sorting.direction === 'asc' ? 'ascending' : 'descending') : 'none'}
          >
            <div className="flex items-center gap-1">
              <span>{column.header}</span>
              {column.sortable && sorting?.key === column.key && (
                sorting.direction === 'asc' ? (
                  <ChevronUp className="w-4 h-4 text-primary-600" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-primary-600" />
                )
              )}
            </div>
          </th>
        ))}
      </tr>
    </thead>
  )
}

function TableBody<T>({
  columns,
  data,
  keyExtractor,
  onRowClick,
  selectable,
  selectedKeys,
  onSelectionChange,
  striped,
  hoverable,
  bordered,
  compact,
  emptyMessage,
}: {
  columns: Column<T>[]
  data: T[]
  keyExtractor: (item: T) => string
  onRowClick: TableProps<T>['onRowClick']
  selectable: boolean
  selectedKeys: Set<string> | undefined
  onSelectionChange: TableProps<T>['onSelectionChange']
  striped: boolean
  hoverable: boolean
  bordered: boolean
  compact: boolean
  emptyMessage: string
}) {
  if (data.length === 0) {
    return (
      <tbody>
        <tr>
          <td colSpan={columns.length + (selectable ? 1 : 0)} className="px-4 py-12 text-center">
            <p className="text-neutral-500 dark:text-neutral-400">{emptyMessage}</p>
          </td>
        </tr>
      </tbody>
    )
  }

  return (
    <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
      {data.map((item, rowIndex) => {
        const key = keyExtractor(item)
        const isSelected = selectedKeys?.has(key)
        const isStriped = striped && rowIndex % 2 === 1

        return (
          <tr
            key={key}
            className={cn(
              'transition-colors',
              isSelected && 'bg-primary-50 dark:bg-primary-900/20',
              isStriped && 'bg-neutral-50 dark:bg-neutral-800/50',
              hoverable && 'hover:bg-neutral-50 dark:hover:bg-neutral-800/50',
              onRowClick && 'cursor-pointer',
              bordered && 'border-b border-neutral-200 dark:border-neutral-700',
              compact && 'py-2'
            )}
            onClick={() => onRowClick?.(item)}
            onDoubleClick={() => onRowClick?.(item)}
          >
            {selectable && (
              <td className={cn('px-4 py-3', compact && 'py-2')}>
                <input
                  type="checkbox"
                  checked={isSelected}
                  onChange={(e) => {
                    e.stopPropagation()
                    const newKeys = new Set(selectedKeys)
                    if (e.target.checked) {
                      newKeys.add(key)
                    } else {
                      newKeys.delete(key)
                    }
                    onSelectionChange?.(newKeys)
                  }}
                  className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                  aria-label={`Select row ${rowIndex + 1}`}
                />
              </td>
            )}
            {columns.map((column) => (
              <td
                key={column.key}
                className={cn(
                  'px-4 py-3 text-sm text-neutral-900 dark:text-neutral-100',
                  column.align === 'center' && 'text-center',
                  column.align === 'right' && 'text-right',
                  compact && 'py-2',
                  column.className
                )}
              >
                {column.render
                  ? column.render(column.accessor(item), item, rowIndex)
                  : column.accessor(item)}
              </td>
            ))}
          </tr>
        )
      })}
    </tbody>
  )
}

export function Table<T>({
  columns,
  data,
  keyExtractor,
  onRowClick,
  selectable = false,
  selectedKeys,
  onSelectionChange,
  sorting,
  onSort,
  loading = false,
  emptyMessage = 'No data available',
  striped = true,
  hoverable = true,
  bordered = true,
  compact = false,
  className,
  ...props
}: TableProps<T>) {
  return (
    <div className="overflow-x-auto rounded-xl border border-neutral-200 dark:border-neutral-700 bg-white dark:bg-neutral-900">
      {loading && (
        <div className="absolute inset-0 bg-white/80 dark:bg-neutral-900/80 flex items-center justify-center z-10">
          <svg className="animate-spin h-8 w-8 text-primary-600" viewBox="0 0 24 24">
            <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
            <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
          </svg>
        </div>
      )}
      <table className={cn('w-full', className)} {...props}>
        <TableHeader
          columns={columns}
          sorting={sorting}
          onSort={onSort}
          selectable={selectable}
          selectedKeys={selectedKeys}
          onSelectionChange={onSelectionChange}
          compact={compact}
        />
        <TableBody
          columns={columns}
          data={data}
          keyExtractor={keyExtractor}
          onRowClick={onRowClick}
          selectable={selectable}
          selectedKeys={selectedKeys}
          onSelectionChange={onSelectionChange}
          striped={striped}
          hoverable={hoverable}
          bordered={bordered}
          compact={compact}
          emptyMessage={emptyMessage}
        />
      </table>
    </div>
  )
}

export interface DataTableToolbarProps {
  searchValue: string
  onSearchChange: (value: string) => void
  searchPlaceholder?: string
  filters?: React.ReactNode
  actions?: React.ReactNode
  showColumnPicker?: boolean
  columns?: Array<{ key: string; label: string; visible: boolean; onToggle: (key: string) => void }>
}

export const DataTableToolbar = ({
  searchValue,
  onSearchChange,
  searchPlaceholder = 'Search...',
  filters,
  actions,
  showColumnPicker = false,
  columns = [],
}: DataTableToolbarProps) => {
  return (
    <div className="flex flex-col sm:flex-row sm:items-center gap-4 mb-4 p-4 bg-white dark:bg-neutral-900 rounded-xl border border-neutral-200 dark:border-neutral-700">
      <div className="relative flex-1 max-w-md">
        <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-neutral-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
        <input
          type="text"
          value={searchValue}
          onChange={(e) => onSearchChange(e.target.value)}
          placeholder={searchPlaceholder}
          className="w-full pl-10 pr-4 py-2.5 text-sm bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
        />
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {filters}
        {showColumnPicker && columns.length > 0 && (
          <div className="relative">
            <button className="px-3 py-2 text-sm font-medium text-neutral-700 dark:text-neutral-300 bg-neutral-100 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl hover:bg-neutral-200 dark:hover:bg-neutral-700 transition-colors flex items-center gap-2">
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
              Columns
            </button>
            <div className="absolute right-0 mt-2 w-48 bg-white dark:bg-neutral-900 border border-neutral-200 dark:border-neutral-700 rounded-xl shadow-lg py-2 z-50">
              {columns.map((col) => (
                <label key={col.key} className="flex items-center gap-2 px-3 py-2 hover:bg-neutral-50 dark:hover:bg-neutral-800 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={col.visible}
                    onChange={() => col.onToggle(col.key)}
                    className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                  />
                  <span className="text-sm text-neutral-700 dark:text-neutral-300">{col.label}</span>
                </label>
              ))}
            </div>
          </div>
        )}
        {actions}
      </div>
    </div>
  )
}

export interface PaginationProps {
  currentPage: number
  totalPages: number
  totalItems: number
  pageSize: number
  onPageChange: (page: number) => void
  onPageSizeChange?: (size: number) => void
  pageSizeOptions?: number[]
  showPageSizeSelector?: boolean
}

export const Pagination = ({
  currentPage,
  totalPages,
  totalItems,
  pageSize,
  onPageChange,
  onPageSizeChange,
  pageSizeOptions = [10, 25, 50, 100],
  showPageSizeSelector = true,
}: PaginationProps) => {
  const startItem = (currentPage - 1) * pageSize + 1
  const endItem = Math.min(currentPage * pageSize, totalItems)

  const pages = useMemo(() => {
    if (totalPages <= 7) {
      return Array.from({ length: totalPages }, (_, i) => i + 1)
    }
    const pages: (number | 'ellipsis')[] = [1]
    if (currentPage > 3) pages.push('ellipsis')
    for (let i = Math.max(2, currentPage - 1); i <= Math.min(totalPages - 1, currentPage + 1); i++) {
      pages.push(i)
    }
    if (currentPage < totalPages - 2) pages.push('ellipsis')
    if (totalPages > 1) pages.push(totalPages)
    return pages
  }, [currentPage, totalPages])

  return (
    <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mt-4 p-4 bg-white dark:bg-neutral-900 rounded-xl border border-neutral-200 dark:border-neutral-700">
      <div className="text-sm text-neutral-600 dark:text-neutral-400">
        Showing <span className="font-medium">{startItem}</span> to{' '}
        <span className="font-medium">{endItem}</span> of{' '}
        <span className="font-medium">{totalItems}</span> results
      </div>
      <div className="flex flex-wrap items-center gap-3">
        {showPageSizeSelector && onPageSizeChange && (
          <select
            value={pageSize}
            onChange={(e) => onPageSizeChange(Number(e.target.value))}
            className="px-3 py-2 text-sm bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            {pageSizeOptions.map((size) => (
              <option key={size} value={size}>
                {size} per page
              </option>
            ))}
          </select>
        )}
        <nav className="flex items-center gap-1" aria-label="Pagination">
          <button
            onClick={() => onPageChange(currentPage - 1)}
            disabled={currentPage === 1}
            className="p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Previous page"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </button>
          {pages.map((page, index) =>
            page === 'ellipsis' ? (
              <span key={`ellipsis-${index}`} className="px-2 text-neutral-400">...</span>
            ) : (
              <button
                key={page}
                onClick={() => onPageChange(page)}
                className={cn(
                  'px-3 py-2 rounded-lg text-sm font-medium transition-colors',
                  page === currentPage
                    ? 'bg-primary-600 text-white'
                    : 'text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800'
                )}
                aria-current={page === currentPage ? 'page' : undefined}
              >
                {page}
              </button>
            )
          )}
          <button
            onClick={() => onPageChange(currentPage + 1)}
            disabled={currentPage === totalPages}
            className="p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            aria-label="Next page"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5l7 7-7 7" />
            </svg>
          </button>
        </nav>
      </div>
    </div>
  )
}