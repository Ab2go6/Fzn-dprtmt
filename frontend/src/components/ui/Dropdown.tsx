import { useState, useRef, useEffect, Fragment } from 'react'
import { createPortal } from 'react-dom'
import { ChevronDown, Check } from 'lucide-react'
import { cn } from '@/utils/helpers'

export interface DropdownItem {
  label: string
  value?: string
  icon?: React.ReactNode
  disabled?: boolean
  danger?: boolean
  divider?: boolean
  shortcut?: string
  onClick?: () => void
}

export interface DropdownProps {
  trigger: React.ReactNode
  items: DropdownItem[]
  align?: 'left' | 'right'
  width?: number | string
  closeOnSelect?: boolean
  onSelect?: (item: DropdownItem) => void
}

export const Dropdown = ({
  trigger,
  items,
  align = 'right',
  width,
  closeOnSelect = true,
  onSelect,
}: DropdownProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const dropdownRef = useRef<HTMLDivElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setIsOpen(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!isOpen) return
      if (e.key === 'Escape') {
        setIsOpen(false)
        triggerRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [isOpen])

  const handleItemClick = (item: DropdownItem) => {
    if (item.disabled || item.divider) return
    item.onClick?.()
    onSelect?.(item)
    if (closeOnSelect) {
      setIsOpen(false)
    }
  }

  const dropdownContent = (
    <div
      ref={dropdownRef}
      className={cn(
        'absolute z-50 mt-1.5 min-w-[180px] bg-white dark:bg-neutral-900 rounded-xl border border-neutral-200 dark:border-neutral-700 shadow-lg overflow-hidden animate-in fade-in-0 zoom-in-95 duration-150',
        align === 'right' ? 'right-0' : 'left-0',
        typeof width === 'number' ? `w-[${width}px]` : width ? `w-[${width}]` : ''
      )}
      style={{ width: typeof width === 'number' ? width : undefined }}
      role="menu"
    >
      {items.map((item, index) => (
        item.divider ? (
          <div key={`divider-${index}`} className="h-px bg-neutral-200 dark:bg-neutral-700 my-1" role="separator" />
        ) : (
          <button
            key={item.value || item.label || index}
            onClick={() => handleItemClick(item)}
            disabled={item.disabled}
            className={cn(
              'w-full px-4 py-2.5 text-left text-sm flex items-center gap-3 transition-colors',
              'text-neutral-700 dark:text-neutral-300',
              'hover:bg-neutral-100 dark:hover:bg-neutral-800',
              'focus:outline-none focus:bg-neutral-100 dark:focus:bg-neutral-800',
              item.danger && 'text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20',
              item.disabled && 'opacity-50 cursor-not-allowed'
            )}
            role="menuitem"
            aria-disabled={item.disabled}
          >
            {item.icon && <span className="w-5 h-5 flex-shrink-0">{item.icon}</span>}
            <span className="flex-1">{item.label}</span>
            {item.shortcut && (
              <kbd className="px-1.5 py-0.5 text-xs font-mono text-neutral-400 dark:text-neutral-500 bg-neutral-100 dark:bg-neutral-800 rounded">
                {item.shortcut}
              </kbd>
            )}
          </button>
        )
      ))}
    </div>
  )

  return (
    <div className="relative inline-block">
      <button
        ref={triggerRef}
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2"
        aria-haspopup="true"
        aria-expanded={isOpen}
      >
        {trigger}
        <ChevronDown className={cn('w-4 h-4 transition-transform', isOpen && 'rotate-180')} />
      </button>
      {isOpen && createPortal(dropdownContent, document.body)}
    </div>
  )
}

export interface SelectDropdownProps {
  value: string
  placeholder?: string
  options: Array<{ value: string; label: string; icon?: React.ReactNode; disabled?: boolean }>
  onChange: (value: string) => void
  disabled?: boolean
  className?: string
  searchable?: boolean
}

export const SelectDropdown = ({
  value,
  placeholder,
  options,
  onChange,
  disabled = false,
  className,
  searchable = false,
}: SelectDropdownProps) => {
  const [isOpen, setIsOpen] = useState(false)
  const [searchQuery, setSearchQuery] = useState('')
  const dropdownRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const filteredOptions = options.filter((opt) =>
    opt.label.toLowerCase().includes(searchQuery.toLowerCase())
  )

  const selectedOption = options.find((opt) => opt.value === value)

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setIsOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  useEffect(() => {
    if (isOpen && searchable && inputRef.current) {
      inputRef.current.focus()
    }
  }, [isOpen, searchable])

  const handleOptionClick = (option: typeof options[0]) => {
    if (option.disabled) return
    onChange(option.value)
    setIsOpen(false)
    setSearchQuery('')
  }

  return (
    <div className="relative" ref={dropdownRef}>
      <button
        onClick={() => !disabled && setIsOpen(!isOpen)}
        disabled={disabled}
        className={cn(
          'w-full flex items-center justify-between px-4 py-2.5 bg-white dark:bg-neutral-900 border rounded-xl transition-all',
          'text-left text-neutral-900 dark:text-neutral-100',
          'hover:border-neutral-400 dark:hover:border-neutral-500',
          'focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent',
          'disabled:bg-neutral-100 disabled:text-neutral-500 disabled:cursor-not-allowed dark:disabled:bg-neutral-800',
          className
        )}
        aria-haspopup="listbox"
        aria-expanded={isOpen}
      >
        <span className={cn('flex-1', !selectedOption && !value && 'text-neutral-400 dark:text-neutral-500')}>
          {selectedOption?.label || value || placeholder}
        </span>
        <ChevronDown className={cn('w-4 h-4 text-neutral-400 transition-transform', isOpen && 'rotate-180')} />
      </button>

      {isOpen && (
        <div className="absolute z-50 mt-1.5 w-full max-h-64 overflow-auto bg-white dark:bg-neutral-900 rounded-xl border border-neutral-200 dark:border-neutral-700 shadow-lg animate-in fade-in-0 zoom-in-95 duration-150">
          {searchable && (
            <div className="p-2 border-b border-neutral-200 dark:border-neutral-700 sticky top-0 bg-white dark:bg-neutral-900">
              <input
                ref={inputRef}
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search..."
                className="w-full px-3 py-2 text-sm bg-neutral-50 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              />
            </div>
          )}
          {filteredOptions.length === 0 ? (
            <div className="px-4 py-3 text-center text-sm text-neutral-500 dark:text-neutral-400">
              No options found
            </div>
          ) : (
            filteredOptions.map((option) => (
              <button
                key={option.value}
                onClick={() => handleOptionClick(option)}
                disabled={option.disabled}
                className={cn(
                  'w-full px-4 py-2.5 text-left text-sm flex items-center gap-3 transition-colors',
                  'hover:bg-neutral-100 dark:hover:bg-neutral-800',
                  'focus:outline-none focus:bg-neutral-100 dark:focus:bg-neutral-800',
                  option.disabled && 'opacity-50 cursor-not-allowed',
                  option.value === value && 'bg-primary-50 dark:bg-primary-900/30 text-primary-700 dark:text-primary-300'
                )}
                role="option"
                aria-selected={option.value === value}
                aria-disabled={option.disabled}
              >
                {option.icon && <span className="w-5 h-5 flex-shrink-0">{option.icon}</span>}
                <span className="flex-1">{option.label}</span>
                {option.value === value && <Check className="w-4 h-4 text-primary-600 flex-shrink-0" />}
              </button>
            ))
          )}
        </div>
      )}
    </div>
  )
}