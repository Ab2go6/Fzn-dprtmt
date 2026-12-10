import { Fragment, useEffect, useRef, useState } from 'react'
import { createPortal } from 'react-dom'
import { Search, ChevronDown, ChevronUp, Command, X } from 'lucide-react'
import { cn } from '@/utils/helpers'
import { useTranslation } from 'react-i18next'

interface CommandItem {
  id: string
  label: string
  description?: string
  shortcut?: string
  section: string
  action: () => void
  keywords?: string[]
  icon?: React.ReactNode
}

interface CommandPaletteProps {
  items: CommandItem[]
  isOpen: boolean
  onClose: () => void
  onOpen?: () => void
}

export const CommandPalette = ({ items, isOpen, onClose, onOpen }: CommandPaletteProps) => {
  const { i18n } = useTranslation()
  const [query, setQuery] = useState('')
  const [selectedIndex, setSelectedIndex] = useState(0)
  const inputRef = useRef<HTMLInputElement>(null)
  const itemsRef = useRef<HTMLDivElement>(null)

  // Filter items based on query
  const filteredItems = items
    .filter(item => {
      if (!query.trim()) return true
      const searchTerms = query.toLowerCase().split(' ').filter(Boolean)
      const searchableText = [
        item.label,
        item.description,
        ...(item.keywords || []),
      ].join(' ').toLowerCase()

      return searchTerms.every(term => searchableText.includes(term))
    })
    .sort((a, b) => {
      // Prioritize exact matches
      const aLabel = a.label.toLowerCase()
      const bLabel = b.label.toLowerCase()
      const q = query.toLowerCase()

      const aExact = aLabel === q
      const bExact = bLabel === q
      if (aExact && !bExact) return -1
      if (!aExact && bExact) return 1

      const aStarts = aLabel.startsWith(q)
      const bStarts = bLabel.startsWith(q)
      if (aStarts && !bStarts) return -1
      if (!aStarts && bStarts) return 1

      return 0
    })

  // Group by section
  const groupedItems = filteredItems.reduce((acc, item) => {
    if (!acc[item.section]) {
      acc[item.section] = []
    }
    acc[item.section].push(item)
    return acc
  }, {} as Record<string, CommandItem[]>)

  const sections = Object.keys(groupedItems)

  useEffect(() => {
    if (isOpen) {
      setQuery('')
      setSelectedIndex(0)
      onOpen?.()
      // Focus input after render
      setTimeout(() => inputRef.current?.focus(), 0)
    }
  }, [isOpen, onOpen])

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!isOpen) return

      switch (e.key) {
        case 'Escape':
          e.preventDefault()
          onClose()
          break
        case 'ArrowDown':
          e.preventDefault()
          setSelectedIndex(prev => Math.min(prev + 1, filteredItems.length - 1))
          break
        case 'ArrowUp':
          e.preventDefault()
          setSelectedIndex(prev => Math.max(prev - 1, 0))
          break
        case 'Enter':
          e.preventDefault()
          const selectedItem = filteredItems[selectedIndex]
          if (selectedItem) {
            selectedItem.action()
            onClose()
          }
          break
        case 'Tab':
          e.preventDefault()
          setSelectedIndex(prev => (prev + 1) % filteredItems.length)
          break
      }
    }

    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen, filteredItems, selectedIndex, onClose])

  // Scroll selected item into view
  useEffect(() => {
    if (itemsRef.current) {
      const selectedElement = itemsRef.current.querySelector('[data-selected="true"]')
      selectedElement?.scrollIntoView({ block: 'nearest' })
    }
  }, [selectedIndex])

  if (!isOpen) return null

  const paletteContent = (
    <div className="fixed inset-0 z-[100] flex items-start justify-center pt-16 px-4">
      <div
        className="absolute inset-0 bg-black/40 backdrop-blur-sm animate-in fade-in"
        onClick={onClose}
        aria-hidden="true"
      />
      <div className="relative w-full max-w-2xl animate-in slide-in-from-top-4 fade-in duration-200">
        <div className="bg-white dark:bg-neutral-900 rounded-2xl border border-neutral-200 dark:border-neutral-700 shadow-2xl overflow-hidden">
          <div className="relative p-4">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-neutral-400" />
              <input
                ref={inputRef}
                type="text"
                value={query}
                onChange={e => setQuery(e.target.value)}
                placeholder={i18n.t('common.search') || 'Search commands...'}
                className="w-full pl-10 pr-12 py-3 text-base bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent placeholder:text-neutral-400"
                autoComplete="off"
                spellCheck={false}
              />
              {query && (
                <button
                  onClick={() => setQuery('')}
                  className="absolute right-3 top-1/2 -translate-y-1/2 p-1 text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300 transition-colors"
                  aria-label="Clear search"
                >
                  <X className="w-5 h-5" />
                </button>
              )}
            </div>
            <div className="flex items-center gap-2 mt-3 text-xs text-neutral-400">
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                {navigator.platform.includes('Mac') ? '⌘' : 'Ctrl'}
              </kbd>
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                K
              </kbd>
              <span>{i18n.t('common.open_palette') || 'Open palette'}</span>
              <span className="mx-1">·</span>
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                ↑
              </kbd>
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                ↓
              </kbd>
              <span>{i18n.t('common.navigate') || 'Navigate'}</span>
              <span className="mx-1">·</span>
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                ↵
              </kbd>
              <span>{i18n.t('common.select') || 'Select'}</span>
              <span className="mx-1">·</span>
              <kbd className="px-1.5 py-0.5 bg-neutral-100 dark:bg-neutral-800 rounded text-neutral-600 dark:text-neutral-300 font-mono">
                Esc
              </kbd>
              <span>{i18n.t('common.close') || 'Close'}</span>
            </div>
          </div>

          <div ref={itemsRef} className="max-h-[50vh] overflow-y-auto">
            {filteredItems.length === 0 ? (
              <div className="p-8 text-center">
                <Search className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
                <p className="text-neutral-500 dark:text-neutral-400">
                  {query
                    ? i18n.t('common.no_results') || 'No commands found'
                    : i18n.t('common.type_to_search') || 'Type to search commands'}
                </p>
              </div>
            ) : (
              <>
                {sections.map((section, sectionIndex) => (
                  <div key={section}>
                    <div className="px-4 py-2 text-xs font-semibold text-neutral-400 dark:text-neutral-500 uppercase tracking-wider bg-neutral-50 dark:bg-neutral-800/50 border-b border-neutral-100 dark:border-neutral-800">
                      {section}
                    </div>
                    {groupedItems[section].map((item, itemIndex) => {
                      const globalIndex = filteredItems.indexOf(item)
                      const isSelected = globalIndex === selectedIndex

                      return (
                        <button
                          key={item.id}
                          onClick={() => {
                            item.action()
                            onClose()
                          }}
                          className={cn(
                            'w-full px-4 py-3 text-left flex items-center gap-3 transition-colors',
                            'hover:bg-neutral-50 dark:hover:bg-neutral-800/50',
                            isSelected && 'bg-primary-50 dark:bg-primary-900/20',
                            sectionIndex === sections.length - 1 && itemIndex === groupedItems[section].length - 1
                              ? 'rounded-b-none'
                              : ''
                          )}
                          data-selected={isSelected}
                          role="option"
                          aria-selected={isSelected}
                        >
                          <div className={cn('flex-1 min-w-0', isSelected ? 'text-primary-700 dark:text-primary-300' : 'text-neutral-700 dark:text-neutral-300')}>
                            <div className="flex items-center gap-2">
                              {item.icon && <span className="w-5 h-5 flex-shrink-0">{item.icon}</span>}
                              <span className="font-medium truncate">{item.label}</span>
                            </div>
                            {item.description && (
                              <p className={cn('text-sm truncate mt-0.5', isSelected ? 'text-primary-600 dark:text-primary-400' : 'text-neutral-500 dark:text-neutral-400')}>
                                {item.description}
                              </p>
                            )}
                          </div>
                          {item.shortcut && (
                            <kbd className={cn(
                              'px-2 py-1 text-xs font-mono rounded bg-neutral-100 dark:bg-neutral-800',
                              isSelected ? 'text-primary-700 dark:text-primary-300' : 'text-neutral-500 dark:text-neutral-400'
                            )}>
                              {item.shortcut}
                            </kbd>
                          )}
                          {isSelected && (
                            <ChevronDown className="w-4 h-4 text-primary-600 flex-shrink-0" />
                          )}
                        </button>
                      )
                    })}
                  </div>
                ))}
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  )

  return createPortal(<Fragment>{paletteContent}</Fragment>, document.body)
}

// Hook for using command palette globally
export function useGlobalCommandPalette() {
  const [isOpen, setIsOpen] = useState(false)
  const [items, setItems] = useState<CommandItem[]>([])

  const open = () => setIsOpen(true)
  const close = () => {
    setIsOpen(false)
    setQuery('')
  }
  const toggle = () => setIsOpen(prev => !prev)

  const registerItems = (newItems: CommandItem[]) => {
    setItems(prev => [...prev, ...newItems])
  }

  const unregisterItems = (ids: string[]) => {
    setItems(prev => prev.filter(item => !ids.includes(item.id)))
  }

  // Note: The actual palette rendering should be done at the app root level
  // This hook just manages state

  return { isOpen, open, close, toggle, items, registerItems, unregisterItems }
}

// State for query (needs to be shared)
let query = ''

function setQuery(value: string) {
  query = value
}

// Default command items for the app
export const createDefaultCommands = (t: (key: string) => string, navigate: (path: string) => void): CommandItem[] => [
  // Navigation
  {
    id: 'nav-dashboard',
    label: t('nav.dashboard') || 'Dashboard',
    description: t('nav.dashboard_desc') || 'Go to dashboard overview',
    shortcut: 'G D',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/dashboard'),
    keywords: ['home', 'overview', 'stats'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2V6zM14 6a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2V6zM4 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2H6a2 2 0 01-2-2v-2zM14 16a2 2 0 012-2h2a2 2 0 012 2v2a2 2 0 01-2 2h-2a2 2 0 01-2-2v-2z" /></svg>,
  },
  {
    id: 'nav-products',
    label: t('nav.products') || 'Products',
    description: t('nav.products_desc') || 'Manage products and inventory',
    shortcut: 'G P',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/products'),
    keywords: ['items', 'inventory', 'stock', 'catalog'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4" /></svg>,
  },
  {
    id: 'nav-suppliers',
    label: t('nav.suppliers') || 'Suppliers',
    description: t('nav.suppliers_desc') || 'Manage suppliers and purchases',
    shortcut: 'G S',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/suppliers'),
    keywords: ['vendors', 'purchases', 'procurement'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 21V5a2 2 0 00-2-2H7a2 2 0 00-2 2v16m14 0h2m-2 0h-5m-9 0H3m2 0h5M9 7h1m-1 4h1m4-4h1m-1 4h1m-5 10v-5a1 1 0 011-1h2a1 1 0 011 1v5m-4 0h4" /></svg>,
  },
  {
    id: 'nav-customers',
    label: t('nav.customers') || 'Customers',
    description: t('nav.customers_desc') || 'Manage customers and sales',
    shortcut: 'G C',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/customers'),
    keywords: ['clients', 'sales', 'orders'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>,
  },
  {
    id: 'nav-packaging',
    label: t('nav.packaging') || 'Packaging & Production',
    description: t('nav.packaging_desc') || 'Manage BOM and production orders',
    shortcut: 'G K',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/packaging'),
    keywords: ['bom', 'production', 'manufacturing', 'kitting'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>,
  },
  {
    id: 'nav-deliveries',
    label: t('nav.deliveries') || 'Deliveries',
    description: t('nav.deliveries_desc') || 'Manage deliveries and logistics',
    shortcut: 'G L',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/deliveries'),
    keywords: ['shipping', 'logistics', 'transport'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16V6a1 1 0 00-1-1H4a1 1 0 00-1 1v10a1 1 0 001 1h8a1 1 0 001-1z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 3h4v4" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16a2 2 0 11-4 0 2 2 0 014 0zm0 0a2 2 0 10-4 0 2 2 0 004 0zm8-8a2 2 0 11-4 0 2 2 0 014 0zm0 0a2 2 0 10-4 0 2 2 0 004 0z" /></svg>,
  },
  {
    id: 'nav-accounting',
    label: t('nav.accounting') || 'Accounting',
    description: t('nav.accounting_desc') || 'Manage finances and accounting',
    shortcut: 'G A',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/accounting'),
    keywords: ['finance', 'invoices', 'payments', 'ledger'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  },
  {
    id: 'nav-tickets',
    label: t('nav.tickets') || 'Tickets',
    description: t('nav.tickets_desc') || 'Manage support tickets',
    shortcut: 'G T',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/tickets'),
    keywords: ['support', 'issues', 'helpdesk'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>,
  },
  {
    id: 'nav-settings',
    label: t('nav.settings') || 'Settings',
    description: t('nav.settings_desc') || 'Application settings',
    shortcut: 'G ,',
    section: t('sections.navigation') || 'Navigation',
    action: () => navigate('/settings'),
    keywords: ['preferences', 'config', 'options'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /></svg>,
  },

  // Actions
  {
    id: 'action-new-product',
    label: t('actions.new_product') || 'New Product',
    description: t('actions.new_product_desc') || 'Create a new product',
    shortcut: 'N P',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/products/new'),
    keywords: ['create', 'add', 'item'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" /></svg>,
  },
  {
    id: 'action-new-supplier',
    label: t('actions.new_supplier') || 'New Supplier',
    description: t('actions.new_supplier_desc') || 'Add a new supplier',
    shortcut: 'N S',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/suppliers/new'),
    keywords: ['create', 'add', 'vendor'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" /></svg>,
  },
  {
    id: 'action-new-customer',
    label: t('actions.new_customer') || 'New Customer',
    description: t('actions.new_customer_desc') || 'Add a new customer',
    shortcut: 'N C',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/customers/new'),
    keywords: ['create', 'add', 'client'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18 9v3m0 0v3m0-3h3m-3 0h-3m-2-5a4 4 0 11-8 0 4 4 0 018 0zM3 20a6 6 0 0112 0v1H3v-1z" /></svg>,
  },
  {
    id: 'action-new-order',
    label: t('actions.new_order') || 'New Sales Order',
    description: t('actions.new_order_desc') || 'Create a new sales order',
    shortcut: 'N O',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/customers/orders/new'),
    keywords: ['create', 'sale', 'invoice'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>,
  },
  {
    id: 'action-new-purchase',
    label: t('actions.new_purchase') || 'New Purchase Order',
    description: t('actions.new_purchase_desc') || 'Create a new purchase order',
    shortcut: 'N U',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/suppliers/orders/new'),
    keywords: ['create', 'buy', 'procurement'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z" /></svg>,
  },
  {
    id: 'action-new-delivery',
    label: t('actions.new_delivery') || 'New Delivery',
    description: t('actions.new_delivery_desc') || 'Create a new delivery',
    shortcut: 'N D',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/deliveries/new'),
    keywords: ['create', 'ship', 'dispatch'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16V6a1 1 0 00-1-1H4a1 1 0 00-1 1v10a1 1 0 001 1h8a1 1 0 001-1z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 3h4v4" /></svg>,
  },
  {
    id: 'action-new-ticket',
    label: t('actions.new_ticket') || 'New Ticket',
    description: t('actions.new_ticket_desc') || 'Create a support ticket',
    shortcut: 'N T',
    section: t('sections.actions') || 'Actions',
    action: () => navigate('/tickets/new'),
    keywords: ['create', 'support', 'issue'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 6v6m0 0v6m0-6h6m-6 0H6" /></svg>,
  },

  // Views
  {
    id: 'view-low-stock',
    label: t('views.low_stock') || 'Low Stock Items',
    description: t('views.low_stock_desc') || 'View products with low stock',
    shortcut: 'V L',
    section: t('sections.views') || 'Views',
    action: () => navigate('/products?filter=low_stock'),
    keywords: ['inventory', 'alert', 'reorder'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" /></svg>,
  },
  {
    id: 'view-expiring',
    label: t('views.expiring') || 'Expiring Products',
    description: t('views.expiring_desc') || 'View products nearing expiry',
    shortcut: 'V E',
    section: t('sections.views') || 'Views',
    action: () => navigate('/products?filter=expiring'),
    keywords: ['expiry', 'lots', 'alerts'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  },
  {
    id: 'view-pending-orders',
    label: t('views.pending_orders') || 'Pending Orders',
    description: t('views.pending_orders_desc') || 'View pending sales orders',
    shortcut: 'V O',
    section: t('sections.views') || 'Views',
    action: () => navigate('/customers/orders?status=pending'),
    keywords: ['sales', 'processing'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4" /></svg>,
  },
  {
    id: 'view-overdue-invoices',
    label: t('views.overdue_invoices') || 'Overdue Invoices',
    description: t('views.overdue_invoices_desc') || 'View overdue customer invoices',
    shortcut: 'V I',
    section: t('sections.views') || 'Views',
    action: () => navigate('/accounting/invoices?status=overdue'),
    keywords: ['payments', 'collection', 'receivables'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  },

  // Settings
  {
    id: 'settings-profile',
    label: t('settings.profile') || 'My Profile',
    description: t('settings.profile_desc') || 'Edit your profile',
    shortcut: 'S P',
    section: t('sections.settings') || 'Settings',
    action: () => navigate('/settings/profile'),
    keywords: ['account', 'user', 'preferences'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" /></svg>,
  },
  {
    id: 'settings-change-password',
    label: t('settings.change_password') || 'Change Password',
    description: t('settings.change_password_desc') || 'Update your password',
    shortcut: 'S W',
    section: t('sections.settings') || 'Settings',
    action: () => navigate('/settings/password'),
    keywords: ['security', 'credentials'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 15v2m-6 4h12a2 2 0 002-2v-6a2 2 0 00-2-2H6a2 2 0 00-2 2v6a2 2 0 002 2zm10-10V7a4 4 0 00-8 0v4h8z" /></svg>,
  },
  {
    id: 'settings-language',
    label: t('settings.language') || 'Language',
    description: t('settings.language_desc') || 'Change application language',
    shortcut: 'S L',
    section: t('sections.settings') || 'Settings',
    action: () => navigate('/settings/language'),
    keywords: ['locale', 'i18n', 'translation'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 12a9 9 0 01-9 9m9-9a9 9 0 00-9-9m9 9H3m9 9a9 9 0 01-9-9m9 9c1.657 0 3-4.03 3-9s-1.343-9-3-9m0 18c-1.657 0-3-4.03-3-9s1.343-9 3-9m-9 9a9 9 0 019-9" /></svg>,
  },
  {
    id: 'settings-theme',
    label: t('settings.theme') || 'Theme',
    description: t('settings.theme_desc') || 'Change application theme',
    shortcut: 'S T',
    section: t('sections.settings') || 'Settings',
    action: () => navigate('/settings/theme'),
    keywords: ['appearance', 'dark mode', 'light mode'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" /></svg>,
  },
  {
    id: 'settings-users',
    label: t('settings.users') || 'User Management',
    description: t('settings.users_desc') || 'Manage users and permissions',
    shortcut: 'S U',
    section: t('sections.settings') || 'Settings',
    action: () => navigate('/settings/users'),
    keywords: ['admin', 'roles', 'permissions', 'rbac'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" /></svg>,
  },

  // Help
  {
    id: 'help-shortcuts',
    label: t('help.shortcuts') || 'Keyboard Shortcuts',
    description: t('help.shortcuts_desc') || 'View all keyboard shortcuts',
    shortcut: '?',
    section: t('sections.help') || 'Help',
    action: () => navigate('/help/shortcuts'),
    keywords: ['keys', 'hotkeys', 'commands'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" /><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7z" /></svg>,
  },
  {
    id: 'help-documentation',
    label: t('help.documentation') || 'Documentation',
    description: t('help.documentation_desc') || 'Read the user guide',
    shortcut: 'F1',
    section: t('sections.help') || 'Help',
    action: () => window.open('/docs', '_blank'),
    keywords: ['guide', 'manual', 'help'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" /></svg>,
  },
  {
    id: 'help-about',
    label: t('help.about') || 'About FOUZANA ERP',
    description: t('help.about_desc') || 'Version and license information',
    section: t('sections.help') || 'Help',
    action: () => navigate('/about'),
    keywords: ['version', 'license', 'credits'],
    icon: <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>,
  },
]