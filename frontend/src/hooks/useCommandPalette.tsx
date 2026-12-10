import { useState, useEffect, useCallback, useRef } from 'react'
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

interface UseCommandPaletteOptions {
  items: CommandItem[]
  onOpen?: () => void
  onClose?: () => void
}

export function useCommandPalette({ items, onOpen, onClose }: UseCommandPaletteOptions) {
  const [isOpen, setIsOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [selectedIndex, setSelectedIndex] = useState(0)
  const { i18n } = useTranslation()
  const itemsRef = useRef(items)
  const selectedItemRef = useRef<HTMLDivElement>(null)

  itemsRef.current = items

  // Filter items based on query
  const filteredItems = itemsRef.current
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

  const open = useCallback(() => {
    setIsOpen(true)
    setQuery('')
    setSelectedIndex(0)
    onOpen?.()
  }, [onOpen])

  const close = useCallback(() => {
    setIsOpen(false)
    setQuery('')
    setSelectedIndex(0)
    onClose?.()
  }, [onClose])

  const toggle = useCallback(() => {
    if (isOpen) {
      close()
    } else {
      open()
    }
  }, [isOpen, open, close])

  // Handle keyboard navigation
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Open with Cmd/Ctrl + K
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        toggle()
        return
      }

      if (!isOpen) return

      switch (e.key) {
        case 'Escape':
          e.preventDefault()
          close()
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
            close()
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
  }, [isOpen, filteredItems, selectedIndex, toggle, close])

  // Scroll selected item into view
  useEffect(() => {
    if (selectedItemRef.current) {
      selectedItemRef.current.scrollIntoView({ block: 'nearest' })
    }
  }, [selectedIndex])

  const executeItem = useCallback((item: CommandItem) => {
    item.action()
    close()
  }, [close])

  return {
    isOpen,
    query,
    setQuery,
    selectedIndex,
    filteredItems,
    groupedItems,
    open,
    close,
    toggle,
    executeItem,
    selectedItemRef,
  }
}