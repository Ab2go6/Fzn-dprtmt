import { cn } from '@/utils/helpers'

export interface BadgeProps extends React.HTMLAttributes<HTMLSpanElement> {
  variant?: 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary'
  size?: 'sm' | 'md' | 'lg'
  dot?: boolean
}

export const Badge = ({ className, variant = 'default', size = 'md', dot = false, children, ...props }: BadgeProps) => {
  const variants = {
    default: 'bg-neutral-100 text-neutral-700 dark:bg-neutral-800 dark:text-neutral-300',
    primary: 'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300',
    secondary: 'bg-neutral-200 text-neutral-800 dark:bg-neutral-700 dark:text-neutral-200',
    success: 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300',
    warning: 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300',
    danger: 'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300',
    info: 'bg-sky-100 text-sky-700 dark:bg-sky-900/30 dark:text-sky-300',
  }

  const sizes = {
    sm: 'px-2 py-0.5 text-xs gap-1',
    md: 'px-2.5 py-1 text-xs gap-1.5',
    lg: 'px-3 py-1.5 text-sm gap-2',
  }

  return (
    <span
      className={cn(
        'inline-flex items-center font-medium rounded-full border',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {dot && <span className={cn('w-1.5 h-1.5 rounded-full flex-shrink-0', variants[variant].replace('bg-', 'bg-').replace('text-', 'bg-'))} />}
      {children}
    </span>
  )
}

export interface StatusBadgeProps {
  status: string
  statusConfig?: Record<string, { label: string; variant: BadgeProps['variant']; dot?: boolean }>
}

const defaultStatusConfig: StatusBadgeProps['statusConfig'] = {
  draft: { label: 'Draft', variant: 'default' },
  pending: { label: 'Pending', variant: 'warning', dot: true },
  confirmed: { label: 'Confirmed', variant: 'info', dot: true },
  processing: { label: 'Processing', variant: 'primary', dot: true },
  shipped: { label: 'Shipped', variant: 'primary' },
  delivered: { label: 'Delivered', variant: 'success', dot: true },
  completed: { label: 'Completed', variant: 'success' },
  cancelled: { label: 'Cancelled', variant: 'danger' },
  returned: { label: 'Returned', variant: 'warning' },
  refunded: { label: 'Refunded', variant: 'info' },
  paid: { label: 'Paid', variant: 'success', dot: true },
  partial: { label: 'Partial', variant: 'warning' },
  overdue: { label: 'Overdue', variant: 'danger', dot: true },
  active: { label: 'Active', variant: 'success', dot: true },
  inactive: { label: 'Inactive', variant: 'default' },
  archived: { label: 'Archived', variant: 'secondary' },
  low_stock: { label: 'Low Stock', variant: 'warning', dot: true },
  out_of_stock: { label: 'Out of Stock', variant: 'danger', dot: true },
  in_stock: { label: 'In Stock', variant: 'success', dot: true },
}

export const StatusBadge = ({ status, statusConfig = {} }: StatusBadgeProps) => {
  const config = { ...defaultStatusConfig, ...statusConfig }
  const statusInfo = config[status] || { label: status, variant: 'default' as const }

  return <Badge variant={statusInfo.variant} dot={statusInfo.dot}>{statusInfo.label}</Badge>
}