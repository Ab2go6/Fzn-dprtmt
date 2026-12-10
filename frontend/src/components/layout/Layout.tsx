import { useState } from 'react'
import { Outlet, useLocation } from 'react-router-dom'
import { cn } from '@/utils/helpers'
import { Sidebar } from './Sidebar'
import { Header } from './Header'
import { MobileNav } from './MobileNav'
import { CommandPalette } from '@/components/ui'
import { createDefaultCommands } from '@/components/ui/CommandPalette'
import { useTranslation } from 'react-i18next'
import { useAuth } from '@/contexts/AuthContext'

export const Layout = () => {
  const { t } = useTranslation()
  const location = useLocation()
  const { user, hasPermission } = useAuth()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)

  const handleMenuClick = () => setSidebarOpen(true)
  const handleSidebarClose = () => setSidebarOpen(false)
  const handleSidebarCollapseToggle = () => setSidebarCollapsed(prev => !prev)

  const navigate = (path: string) => {
    window.location.href = path
  }

  const commandItems = createDefaultCommands(t, navigate)

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-neutral-950">
      <Header
        onMenuClick={handleMenuClick}
        sidebarCollapsed={sidebarCollapsed}
        onSidebarCollapseToggle={handleSidebarCollapseToggle}
      />

      <Sidebar
        isOpen={sidebarOpen}
        onClose={handleSidebarClose}
        collapsed={sidebarCollapsed}
        onToggleCollapse={handleSidebarCollapseToggle}
      />

      <main
        className={cn(
          'pt-16 transition-all duration-300 min-h-screen',
          'lg:pl-64',
          sidebarCollapsed && 'lg:pl-16',
          !sidebarCollapsed && 'lg:pl-64'
        )}
        style={{ marginLeft: sidebarOpen && window.innerWidth < 1024 ? '16rem' : 0 }}
      >
        <div className="p-4 lg:p-6">
          <Outlet />
        </div>
      </main>

      <MobileNav onClose={handleSidebarClose} />

      <CommandPalette
        items={commandItems}
        isOpen={commandPaletteOpen}
        onClose={() => setCommandPaletteOpen(false)}
        onOpen={() => setCommandPaletteOpen(true)}
      />
    </div>
  )
}

// Keyboard shortcut to open command palette
import { useEffect } from 'react'

export const useCommandPaletteShortcut = (onOpen: () => void) => {
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault()
        onOpen()
      }
    }
    window.addEventListener('keydown', handleKeyDown)
    return () => window.removeEventListener('keydown', handleKeyDown)
  }, [onOpen])
}