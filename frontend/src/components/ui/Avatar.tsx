import { cn, getInitials, getColorFromString } from '@/utils/helpers'

export interface AvatarProps extends React.HTMLAttributes<HTMLDivElement> {
  src?: string | null
  alt?: string
  name?: string
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl' | '2xl'
  shape?: 'circle' | 'square'
  status?: 'online' | 'offline' | 'busy' | 'away'
  statusPosition?: 'bottom-right' | 'bottom-left' | 'top-right' | 'top-left'
}

export const Avatar = ({
  className,
  src,
  alt,
  name,
  size = 'md',
  shape = 'circle',
  status,
  statusPosition = 'bottom-right',
  ...props
}: AvatarProps) => {
  const sizes = {
    xs: 'w-6 h-6 text-[10px]',
    sm: 'w-8 h-8 text-xs',
    md: 'w-10 h-10 text-sm',
    lg: 'w-12 h-12 text-base',
    xl: 'w-16 h-16 text-lg',
    '2xl': 'w-24 h-24 text-xl',
  }

  const statusSizes = {
    xs: 'w-1.5 h-1.5',
    sm: 'w-2 h-2',
    md: 'w-2.5 h-2.5',
    lg: 'w-3 h-3',
    xl: 'w-4 h-4',
    '2xl': 'w-5 h-5',
  }

  const statusColors = {
    online: 'bg-emerald-500',
    offline: 'bg-neutral-400',
    busy: 'bg-red-500',
    away: 'bg-amber-500',
  }

  const shapeClass = shape === 'circle' ? 'rounded-full' : 'rounded-xl'

  const statusPositionClasses = {
    'bottom-right': 'bottom-0 right-0',
    'bottom-left': 'bottom-0 left-0',
    'top-right': 'top-0 right-0',
    'top-left': 'top-0 left-0',
  }

  const showInitials = !src || src === ''

  return (
    <div className={cn('relative inline-flex shrink-0', className)} {...props}>
      <div
        className={cn(
          'overflow-hidden bg-neutral-100 dark:bg-neutral-800 flex items-center justify-center',
          sizes[size],
          shapeClass
        )}
        role="img"
        aria-label={alt || name || 'Avatar'}
      >
        {src && !showInitials ? (
          <img
            src={src}
            alt={alt || name || ''}
            className="w-full h-full object-cover"
            onError={(e) => {
              e.currentTarget.style.display = 'none'
            }}
          />
        ) : name ? (
          <span
            className="font-medium select-none"
            style={{ color: 'white', backgroundColor: getColorFromString(name) }}
          >
            {getInitials(name)}
          </span>
        ) : (
          <svg
            className="w-1/2 h-1/2 text-neutral-400 dark:text-neutral-500"
            fill="currentColor"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path d="M24 20.993V24H0v-2.996A14.977 14.977 0 0112.004 15c4.904 0 9.26 2.354 11.996 5.993zM16.002 8.999a4 4 0 11-8 0 4 4 0 018 0z" />
          </svg>
        )}
      </div>

      {status && (
        <span
          className={cn(
            'absolute border-2 border-white dark:border-neutral-900 rounded-full',
            statusSizes[size],
            statusColors[status],
            statusPositionClasses[statusPosition]
          )}
          aria-label={status}
        />
      )}
    </div>
  )
}

export interface AvatarGroupProps extends React.HTMLAttributes<HTMLDivElement> {
  avatars: Array<AvatarProps & { id: string }>
  max?: number
  size?: AvatarProps['size']
  overlap?: number
}

export const AvatarGroup = ({ avatars, max = 5, size = 'md', overlap = 8, className, ...props }: AvatarGroupProps) => {
  const visibleAvatars = avatars.slice(0, max)
  const remainingCount = avatars.length - max

  return (
    <div className={cn('flex items-center', className)} {...props}>
      <div className="flex -space-x-2" role="group" aria-label={`${avatars.length} users`}>
        {visibleAvatars.map((avatar, index) => (
          <Avatar
            key={avatar.id}
            {...avatar}
            size={size}
            className={cn(
              'ring-2 ring-white dark:ring-neutral-900 transition-transform hover:z-10 hover:scale-105',
              avatar.className
            )}
            style={{ zIndex: visibleAvatars.length - index }}
          />
        ))}
        {remainingCount > 0 && (
          <div
            className={cn(
              'flex items-center justify-center bg-neutral-100 dark:bg-neutral-800 border-2 border-white dark:border-neutral-900 font-medium text-neutral-600 dark:text-neutral-400',
              sizes[size],
              'rounded-full'
            )}
            aria-label={`${remainingCount} more users`}
          >
            +{remainingCount}
          </div>
        )}
      </div>
    </div>
  )
}