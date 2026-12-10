import { useState, useRef, useEffect } from 'react'
import { createPortal } from 'react-dom'
import { cn } from '@/utils/helpers'

export interface TooltipProps {
  content: React.ReactNode
  children: React.ReactElement
  position?: 'top' | 'bottom' | 'left' | 'right'
  delay?: number
  className?: string
}

export const Tooltip = ({
  content,
  children,
  position = 'top',
  delay = 200,
  className,
}: TooltipProps) => {
  const [isVisible, setIsVisible] = useState(false)
  const timeoutRef = useRef<NodeJS.Timeout>()
  const tooltipRef = useRef<HTMLDivElement>(null)

  const showTooltip = () => {
    timeoutRef.current = setTimeout(() => {
      setIsVisible(true)
    }, delay)
  }

  const hideTooltip = () => {
    if (timeoutRef.current) {
      clearTimeout(timeoutRef.current)
    }
    setIsVisible(false)
  }

  useEffect(() => {
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current)
      }
    }
  }, [])

  const positions = {
    top: 'bottom-full left-1/2 -translate-x-1/2 mb-2',
    bottom: 'top-full left-1/2 -translate-x-1/2 mt-2',
    left: 'right-full top-1/2 -translate-y-1/2 mr-2',
    right: 'left-full top-1/2 -translate-y-1/2 ml-2',
  }

  const arrows = {
    top: 'top-full left-1/2 -translate-x-1/2 border-t-neutral-900',
    bottom: 'bottom-full left-1/2 -translate-x-1/2 border-b-neutral-900',
    left: 'left-full top-1/2 -translate-y-1/2 border-l-neutral-900',
    right: 'right-full top-1/2 -translate-y-1/2 border-r-neutral-900',
  }

  const tooltipContent = (
    <div
      ref={tooltipRef}
      className={cn(
        'absolute z-50 px-3 py-2 text-xs font-medium text-white bg-neutral-900 dark:bg-neutral-100 rounded-lg shadow-lg',
        'whitespace-nowrap animate-in fade-in-0 zoom-in-95 duration-150',
        positions[position],
        className
      )}
      role="tooltip"
    >
      {content}
      <div
        className={cn(
          'absolute w-0 h-0 border-4 border-transparent',
          arrows[position]
        )}
      />
    </div>
  )

  const childWithEvents = typeof children === 'object' && children !== null ? (
    { ...children, props: { ...children.props, onMouseEnter: showTooltip, onMouseLeave: hideTooltip, onFocus: showTooltip, onBlur: hideTooltip } }
  ) : children

  return (
    <>
      {childWithEvents}
      {isVisible && createPortal(tooltipContent, document.body)}
    </>
  )
}

export interface TooltipTriggerProps {
  children: React.ReactNode
}

export const TooltipTrigger = ({ children }: TooltipTriggerProps) => {
  return <span className="relative inline-flex">{children}</span>
}

export interface TooltipContentProps {
  children: React.ReactNode
  side?: 'top' | 'bottom' | 'left' | 'right'
  align?: 'start' | 'center' | 'end'
  className?: string
}

export const TooltipContent = ({ children, side = 'top', align = 'center', className }: TooltipContentProps) => {
  return (
    <div className={cn('px-3 py-2 text-xs font-medium text-white bg-neutral-900 dark:bg-neutral-100 rounded-lg shadow-lg', className)}>
      {children}
    </div>
  )
}

export interface TooltipProviderProps {
  children: React.ReactNode
  delayDuration?: number
  skipDelayDuration?: number
}

export const TooltipProvider = ({ children, delayDuration = 200, skipDelayDuration = 0 }: TooltipProviderProps) => {
  return <>{children}</>
}