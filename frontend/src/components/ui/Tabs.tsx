import { useState, useRef, useEffect } from 'react'
import { cn } from '@/utils/helpers'

export interface TabItem {
  id: string
  label: string
  icon?: React.ReactNode
  badge?: string | number
  disabled?: boolean
}

export interface TabsProps {
  tabs: TabItem[]
  activeTab: string
  onChange: (tabId: string) => void
  variant?: 'line' | 'enclosed' | 'soft' | 'pills'
  fullWidth?: boolean
  className?: string
}

export const Tabs = ({
  tabs,
  activeTab,
  onChange,
  variant = 'line',
  fullWidth = false,
  className,
}: TabsProps) => {
  const tabsRef = useRef<HTMLDivElement>(null)
  const indicatorRef = useRef<HTMLDivElement>(null)

  const variants = {
    line: 'border-b border-neutral-200 dark:border-neutral-700',
    enclosed: 'bg-neutral-100 dark:bg-neutral-800 rounded-xl p-1',
    soft: 'bg-transparent',
    pills: 'bg-transparent',
  }

  const tabVariants = {
    line: (active: boolean) =>
      cn(
        'relative px-4 py-3 text-sm font-medium transition-colors',
        active
          ? 'text-primary-600 dark:text-primary-400'
          : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-300'
      ),
    enclosed: (active: boolean) =>
      cn(
        'px-4 py-2 text-sm font-medium rounded-lg transition-all',
        active
          ? 'bg-white dark:bg-neutral-900 text-primary-600 dark:text-primary-400 shadow-sm'
          : 'text-neutral-500 dark:text-neutral-400 hover:text-neutral-700 dark:hover:text-neutral-300'
      ),
    soft: (active: boolean) =>
      cn(
        'px-4 py-3 text-sm font-medium rounded-lg transition-all',
        active
          ? 'bg-primary-50 dark:bg-primary-900/30 text-primary-600 dark:text-primary-400'
          : 'text-neutral-500 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800'
      ),
    pills: (active: boolean) =>
      cn(
        'px-5 py-2.5 text-sm font-medium rounded-xl transition-all',
        active
          ? 'bg-primary-600 text-white shadow-sm shadow-primary-500/20'
          : 'text-neutral-500 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800'
      ),
  }

  useEffect(() => {
    if (variant === 'line' && indicatorRef.current && tabsRef.current) {
      const activeTabElement = tabsRef.current.querySelector('[data-active-tab]')
      if (activeTabElement) {
        const rect = activeTabElement.getBoundingClientRect()
        const containerRect = tabsRef.current.getBoundingClientRect()
        indicatorRef.current.style.width = `${rect.width}px`
        indicatorRef.current.style.transform = `translateX(${rect.left - containerRect.left}px)`
      }
    }
  }, [activeTab, variant])

  return (
    <div className={cn(variants[variant], className)}>
      <div
        ref={tabsRef}
        className="flex gap-1 overflow-x-auto"
        role="tablist"
        aria-label="Tabs"
      >
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => !tab.disabled && onChange(tab.id)}
            disabled={tab.disabled}
            role="tab"
            aria-selected={activeTab === tab.id}
            aria-controls={`panel-${tab.id}`}
            id={`tab-${tab.id}`}
            data-active-tab={activeTab === tab.id ? '' : undefined}
            className={cn(
              tabVariants[variant](activeTab === tab.id),
              'flex items-center gap-2 whitespace-nowrap',
              tab.disabled && 'opacity-50 cursor-not-allowed',
              fullWidth && 'flex-1 justify-center'
            )}
          >
            {tab.icon && <span className="w-4 h-4 flex-shrink-0">{tab.icon}</span>}
            {tab.label}
            {tab.badge !== undefined && tab.badge !== '' && (
              <span className={cn(
                'px-1.5 py-0.5 text-xs font-medium rounded-full',
                activeTab === tab.id
                  ? 'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300'
                  : 'bg-neutral-100 text-neutral-600 dark:bg-neutral-700 dark:text-neutral-300'
              )}>
                {tab.badge}
              </span>
            )}
          </button>
        ))}
        {variant === 'line' && (
          <div
            ref={indicatorRef}
            className="absolute bottom-0 h-0.5 bg-primary-600 transition-all duration-200 ease-out pointer-events-none"
            style={{ width: 0, transform: 'translateX(0)' }}
            aria-hidden="true"
          />
        )}
      </div>
    </div>
  )
}

export interface TabPanelProps {
  id: string
  activeTab: string
  children: React.ReactNode
  className?: string
}

export const TabPanel = ({ id, activeTab, children, className }: TabPanelProps) => {
  if (activeTab !== id) return null

  return (
    <div
      id={`panel-${id}`}
      role="tabpanel"
      aria-labelledby={`tab-${id}`}
      className={cn('animate-in fade-in duration-200', className)}
    >
      {children}
    </div>
  )
}