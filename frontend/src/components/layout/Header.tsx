import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { cn } from '@/utils/helpers'
import {
  Menu,
  Search,
  Bell,
  Moon,
  Sun,
  Monitor,
  Globe,
  ChevronDown,
  LogOut,
  User,
  Settings,
  Command,
  HelpCircle,
} from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { Button, Dropdown, Avatar, Tooltip } from '@/components/ui'
import { useTheme } from '@/contexts/ThemeContext'
import { useLanguage } from '@/contexts/LanguageContext'

export const Header = ({ onMenuClick, sidebarCollapsed, onSidebarCollapseToggle }: {
  onMenuClick: () => void
  sidebarCollapsed: boolean
  onSidebarCollapseToggle: () => void
}) => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const { theme, toggleTheme, setTheme } = useTheme()
  const { language, setLanguage } = useLanguage()

  const [notificationsOpen, setNotificationsOpen] = useState(false)
  const [userMenuOpen, setUserMenuOpen] = useState(false)

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const handleShortcuts = () => {
    // Open keyboard shortcuts help
    navigate('/help/shortcuts')
  }

  const notificationItems = [
    { label: t('header.notifications_all') || 'View all notifications', onClick: () => navigate('/notifications') },
    { label: t('header.mark_all_read') || 'Mark all as read', onClick: () => {}, danger: false },
  ]

  const userMenuItems = [
    { label: t('header.profile') || 'Profile', icon: <User className="w-4 h-4" />, onClick: () => navigate('/settings/profile') },
    { label: t('header.settings') || 'Settings', icon: <Settings className="w-4 h-4" />, onClick: () => navigate('/settings') },
    { label: t('header.shortcuts') || 'Keyboard Shortcuts', icon: <Command className="w-4 h-4" />, shortcut: '⌘K', onClick: handleShortcuts },
    { divider: true },
    { label: t('header.help') || 'Help & Documentation', icon: <HelpCircle className="w-4 h-4" />, onClick: () => navigate('/help/docs') },
    { divider: true },
    { label: t('header.logout') || 'Log out', icon: <LogOut className="w-4 h-4" />, danger: true, onClick: handleLogout },
  ]

  const languageItems = [
    { label: 'Français', value: 'fr', icon: <span className="text-sm">🇫🇷</span> },
    { label: 'العربية', value: 'ar', icon: <span className="text-sm">🇲🇦</span> },
    { label: 'English', value: 'en', icon: <span className="text-sm">🇬🇧</span> },
  ]

  const themeItems = [
    { label: t('header.light_mode') || 'Light', value: 'light', icon: <Sun className="w-4 h-4" /> },
    { label: t('header.dark_mode') || 'Dark', value: 'dark', icon: <Moon className="w-4 h-4" /> },
    { label: t('header.system_mode') || 'System', value: 'system', icon: <Monitor className="w-4 h-4" /> },
  ]

  return (
    <header className="fixed top-0 left-0 right-0 z-30 h-16 bg-white/80 dark:bg-neutral-900/80 backdrop-blur-lg border-b border-neutral-200 dark:border-neutral-700">
      <div className="flex items-center justify-between h-full px-4 lg:px-6">
        <div className="flex items-center gap-4">
          <button
            onClick={onMenuClick}
            className="lg:hidden p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
            aria-label="Open menu"
          >
            <Menu className="w-6 h-6" />
          </button>

          <button
            onClick={onSidebarCollapseToggle}
            className="hidden lg:flex p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors"
            aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
          >
            {sidebarCollapsed ? <ChevronDown className="w-5 h-5 rotate-90" /> : <Menu className="w-5 h-5" />}
          </button>

          <div className="relative hidden sm:block">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-neutral-400" />
            <input
              type="text"
              placeholder={t('header.search_placeholder') || 'Search...'}
              className="w-64 sm:w-80 pl-10 pr-4 py-2 text-sm bg-neutral-100 dark:bg-neutral-800 border border-neutral-200 dark:border-neutral-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent placeholder:text-neutral-400 transition-all"
              aria-label="Search"
            />
          </div>
        </div>

        <div className="flex items-center gap-2">
          <Tooltip content={t('header.language') || 'Language'}>
            <Dropdown
              trigger={
                <button className="p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors" aria-label="Language">
                  <Globe className="w-5 h-5" />
                </button>
              }
              items={languageItems.map(lang => ({
                label: lang.label,
                value: lang.value,
                icon: lang.icon,
                onClick: () => setLanguage(lang.value as any),
              }))}
            />
          </Tooltip>

          <Tooltip content={t('header.theme') || 'Theme'}>
            <Dropdown
              trigger={
                <button className="p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors" aria-label="Theme">
                  {theme === 'dark' ? <Moon className="w-5 h-5" /> : theme === 'light' ? <Sun className="w-5 h-5" /> : <Monitor className="w-5 h-5" />}
                </button>
              }
              items={themeItems.map(t => ({
                label: t.label,
                value: t.value,
                icon: t.icon,
                onClick: () => setTheme(t.value as any),
              }))}
            />
          </Tooltip>

          <Tooltip content={t('header.notifications') || 'Notifications'}>
            <Dropdown
              trigger={
                <button className="relative p-2 rounded-lg text-neutral-600 dark:text-neutral-400 hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors" aria-label="Notifications">
                  <Bell className="w-5 h-5" />
                  <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" aria-hidden="true" />
                </button>
              }
              items={notificationItems.map((item, i) => ({
                label: item.label,
                onClick: item.onClick,
                danger: item.danger,
              }))}
              width={320}
            />
          </Tooltip>

          <Tooltip content={t('header.user_menu') || 'User menu'}>
            <Dropdown
              trigger={
                <button className="flex items-center gap-2 p-1 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800 transition-colors" aria-label="User menu">
                  <Avatar
                    name={user?.full_name}
                    size="sm"
                    status="online"
                  />
                  <span className="hidden md:block text-sm font-medium text-neutral-700 dark:text-neutral-300">
                    {user?.full_name?.split(' ')[0] || 'User'}
                  </span>
                  <ChevronDown className="w-4 h-4 text-neutral-400 hidden md:block" />
                </button>
              }
              items={userMenuItems.map((item, i) => ({
                label: item.label,
                icon: item.icon,
                shortcut: item.shortcut,
                onClick: item.onClick,
                danger: item.danger,
                divider: item.divider,
              }))}
              align="right"
              width={240}
            />
          </Tooltip>
        </div>
      </div>
    </header>
  )
}