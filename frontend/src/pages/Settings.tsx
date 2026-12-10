import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { cn, formatDate } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Input, Select, Badge, Card, CardHeader, CardTitle, CardContent, Tabs, TabPanel, Avatar, Modal, ConfirmDialog } from '@/components/ui'
import { useAuth } from '@/contexts/AuthContext'
import { useTheme } from '@/contexts/ThemeContext'
import { useLanguage } from '@/contexts/LanguageContext'
import {
  User,
  Users,
  Shield,
  Building2,
  Globe,
  Bell,
  Plug,
  Database,
  Key,
  Moon,
  Sun,
  Monitor,
  Save,
  Loader2,
  Eye,
  EyeOff,
  ChevronRight,
  AlertCircle,
  CheckCircle,
} from 'lucide-react'

interface UserProfile {
  id: string
  email: string
  username: string
  full_name: string
  phone: string | null
  role: string
  language: string
  theme: string
  avatar_url: string | null
  is_active: boolean
  is_superuser: boolean
  last_login: string | null
  created_at: string
  updated_at: string
}

interface CompanySettings {
  id: string
  name_fr: string
  name_ar: string
  name_en: string
  trade_name_fr: string | null
  trade_name_ar: string | null
  trade_name_en: string | null
  tax_id: string | null
  vat_number: string | null
  rc_number: string | null
  address: string | null
  city: string | null
  state: string | null
  postal_code: string | null
  country: string
  phone: string | null
  email: string | null
  website: string | null
  logo_url: string | null
  primary_color: string
  secondary_color: string
  currency: string
  timezone: string
  date_format: string
  number_format: string
  fiscal_year_start: number
}

interface SystemUser {
  id: string
  email: string
  username: string
  full_name: string
  phone: string | null
  role: string
  language: string
  theme: string
  is_active: boolean
  is_superuser: boolean
  last_login: string | null
  created_at: string
}

interface UsersResponse {
  items: SystemUser[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

const settingsTabs = [
  { id: 'profile', label: 'settings.tabs.profile', icon: User },
  { id: 'security', label: 'settings.tabs.security', icon: Key },
  { id: 'appearance', label: 'settings.tabs.appearance', icon: Monitor },
  { id: 'notifications', label: 'settings.tabs.notifications', icon: Bell },
  { id: 'company', label: 'settings.tabs.company', icon: Building2 },
  { id: 'users', label: 'settings.tabs.users', icon: Users },
  { id: 'roles', label: 'settings.tabs.roles', icon: Shield },
  { id: 'localization', label: 'settings.tabs.localization', icon: Globe },
  { id: 'integrations', label: 'settings.tabs.integrations', icon: Plug },
  { id: 'backup', label: 'settings.tabs.backup', icon: Database },
]

export const Settings = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { user, updateProfile } = useAuth()
  const { theme, setTheme } = useTheme()
  const { language, setLanguage } = useLanguage()
  const isRTL = i18n.language === 'ar'
  const [activeTab, setActiveTab] = useState('profile')
  const [saving, setSaving] = useState(false)

  // Fetch user profile
  const { data: profile } = useQuery({
    queryKey: ['user-profile'],
    queryFn: () => api.get<UserProfile>('/auth/me'),
  })

  // Fetch company settings
  const { data: company } = useQuery({
    queryKey: ['company-settings'],
    queryFn: () => api.get<CompanySettings>('/settings/company'),
    enabled: user?.role === 'super_admin' || user?.role === 'admin',
  })

  // Fetch users
  const { data: usersData } = useQuery({
    queryKey: ['system-users', { page: 1, page_size: 50 }],
    queryFn: () => api.get<UsersResponse>('/users', { params: { page: 1, page_size: 50 } }),
    enabled: user?.role === 'super_admin' || user?.role === 'admin',
  })

  // Mutations
  const updateProfileMutation = useMutation({
    mutationFn: (data: Partial<UserProfile>) => api.patch('/auth/me', data),
    onSuccess: (data) => {
      updateProfile(data)
      queryClient.invalidateQueries({ queryKey: ['user-profile'] })
    },
  })

  const changePasswordMutation = useMutation({
    mutationFn: (data: { current_password: string; new_password: string }) =>
      api.post('/auth/change-password', data),
  })

  const updateCompanyMutation = useMutation({
    mutationFn: (data: Partial<CompanySettings>) => api.patch('/settings/company', data),
  })

  const updateUserMutation = useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<SystemUser> }) =>
      api.patch(`/users/${id}`, data),
  })

  const deleteUserMutation = useMutation({
    mutationFn: (id: string) => api.delete(`/users/${id}`),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['system-users'] }),
  })

  // Forms
  const [profileForm, setProfileForm] = useState({
    full_name: user?.full_name || '',
    email: user?.email || '',
    phone: '',
    language: language,
  })

  const [passwordForm, setPasswordForm] = useState({
    current_password: '',
    new_password: '',
    confirm_password: '',
  })

  const [companyForm, setCompanyForm] = useState({
    name_fr: '',
    name_ar: '',
    name_en: '',
    trade_name_fr: '',
    trade_name_ar: '',
    trade_name_en: '',
    tax_id: '',
    vat_number: '',
    rc_number: '',
    address: '',
    city: '',
    state: '',
    postal_code: '',
    country: 'Morocco',
    phone: '',
    email: '',
    website: '',
    currency: 'MAD',
    timezone: 'Africa/Casablanca',
    date_format: 'DD/MM/YYYY',
    number_format: '1,234.56',
    fiscal_year_start: 1,
  })

  // Handlers
  const handleSaveProfile = async () => {
    setSaving(true)
    try {
      await updateProfileMutation.mutateAsync(profileForm)
      setSaving(false)
    } catch (error) {
      setSaving(false)
    }
  }

  const handleChangePassword = async () => {
    if (passwordForm.new_password !== passwordForm.confirm_password) {
      alert(t('settings.passwords_mismatch'))
      return
    }
    try {
      await changePasswordMutation.mutateAsync({
        current_password: passwordForm.current_password,
        new_password: passwordForm.new_password,
      })
      setPasswordForm({ current_password: '', new_password: '', confirm_password: '' })
      alert(t('settings.password_changed'))
    } catch (error) {
      alert(t('settings.password_change_failed'))
    }
  }

  const handleSaveCompany = async () => {
    setSaving(true)
    try {
      await updateCompanyMutation.mutateAsync(companyForm)
      setSaving(false)
    } catch (error) {
      setSaving(false)
    }
  }

  // Load data when available
  if (profile) {
    setProfileForm(prev => ({
      ...prev,
      full_name: profile.full_name,
      email: profile.email,
      phone: profile.phone || '',
      language: profile.language,
    }))
  }

  if (company) {
    setCompanyForm(prev => ({
      ...prev,
      ...company,
    }))
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('settings.title') || 'Settings'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('settings.subtitle') || 'Manage your account and system preferences'}
          </p>
        </div>
      </div>

      {/* Tabs */}
      <Tabs
        tabs={settingsTabs.map(tab => ({
          id: tab.id,
          label: t(tab.label),
          icon: <tab.icon className="w-4 h-4" />,
        }))}
        activeTab={activeTab}
        onChange={setActiveTab}
        className="mb-6"
      />

      {/* Tab Panels */}
      <TabPanel id="profile" activeTab={activeTab}>
        <ProfileTab
          profile={profile}
          form={profileForm}
          setForm={setProfileForm}
          saving={saving}
          onSave={handleSaveProfile}
          t={t}
        />
      </TabPanel>

      <TabPanel id="security" activeTab={activeTab}>
        <SecurityTab
          form={passwordForm}
          setForm={setPasswordForm}
          onSave={handleChangePassword}
          t={t}
        />
      </TabPanel>

      <TabPanel id="appearance" activeTab={activeTab}>
        <AppearanceTab
          theme={theme}
          setTheme={setTheme}
          language={language}
          setLanguage={setLanguage}
          t={t}
        />
      </TabPanel>

      <TabPanel id="notifications" activeTab={activeTab}>
        <NotificationsTab t={t} />
      </TabPanel>

      <TabPanel id="company" activeTab={activeTab}>
        {user?.role === 'super_admin' || user?.role === 'admin' ? (
          <CompanyTab
            form={companyForm}
            setForm={setCompanyForm}
            saving={saving}
            onSave={handleSaveCompany}
            t={t}
          />
        ) : (
          <AccessDenied t={t} />
        )}
      </TabPanel>

      <TabPanel id="users" activeTab={activeTab}>
        {user?.role === 'super_admin' || user?.role === 'admin' ? (
          <UsersTab
            users={usersData?.items || []}
            loading={usersData === undefined}
            onUpdate={updateUserMutation}
            onDelete={deleteUserMutation}
            t={t}
          />
        ) : (
          <AccessDenied t={t} />
        )}
      </TabPanel>

      <TabPanel id="roles" activeTab={activeTab}>
        {user?.role === 'super_admin' ? (
          <RolesTab t={t} />
        ) : (
          <AccessDenied t={t} />
        )}
      </TabPanel>

      <TabPanel id="localization" activeTab={activeTab}>
        <LocalizationTab t={t} />
      </TabPanel>

      <TabPanel id="integrations" activeTab={activeTab}>
        <IntegrationsTab t={t} />
      </TabPanel>

      <TabPanel id="backup" activeTab={activeTab}>
        <BackupTab t={t} />
      </TabPanel>
    </div>
  )
}

// Profile Tab
const ProfileTab = ({ profile, form, setForm, saving, onSave, t }: any) => (
  <Card>
    <CardHeader>
      <CardTitle>{t('settings.profile.title') || 'Profile Settings'}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div className="flex items-center gap-6">
        <Avatar
          name={form.full_name}
          size="2xl"
          src={profile?.avatar_url}
        />
        <div>
          <Button variant="outline" leftIcon={<Upload className="w-4 h-4" />}>
            {t('settings.profile.change_avatar') || 'Change Avatar'}
          </Button>
          <p className="text-sm text-neutral-500 dark:text-neutral-400 mt-2">
            {t('settings.profile.avatar_hint') || 'JPG, PNG up to 2MB'}
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input
          label={t('settings.profile.full_name') || 'Full Name'}
          value={form.full_name}
          onChange={e => setForm({ ...form, full_name: e.target.value })}
          placeholder={t('settings.profile.full_name_placeholder')}
        />
        <Input
          label={t('settings.profile.email') || 'Email'}
          type="email"
          value={form.email}
          onChange={e => setForm({ ...form, email: e.target.value })}
          disabled
        />
        <Input
          label={t('settings.profile.phone') || 'Phone'}
          value={form.phone}
          onChange={e => setForm({ ...form, phone: e.target.value })}
          placeholder={t('settings.profile.phone_placeholder')}
        />
        <Select
          label={t('settings.profile.language') || 'Language'}
          value={form.language}
          onChange={v => setForm({ ...form, language: v })}
          options={[
            { value: 'fr', label: 'Français' },
            { value: 'ar', label: 'العربية' },
            { value: 'en', label: 'English' },
          ]}
        />
      </div>

      <div className="pt-4 border-t border-neutral-200 dark:border-neutral-700">
        <Button onClick={onSave} loading={saving} leftIcon={<Save className="w-4 h-4" />}>
          {t('common.save') || 'Save Changes'}
        </Button>
      </div>
    </CardContent>
  </Card>
)

// Security Tab
const SecurityTab = ({ form, setForm, onSave, t }: any) => (
  <Card>
    <CardHeader>
      <CardTitle>{t('settings.security.title') || 'Security'}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div>
        <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-4">
          {t('settings.security.change_password') || 'Change Password'}
        </h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <Input
            label={t('settings.security.current_password') || 'Current Password'}
            type="password"
            value={form.current_password}
            onChange={e => setForm({ ...form, current_password: e.target.value })}
            required
          />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
          <Input
            label={t('settings.security.new_password') || 'New Password'}
            type="password"
            value={form.new_password}
            onChange={e => setForm({ ...form, new_password: e.target.value })}
            required
            helperText={t('settings.security.password_requirements') || 'At least 8 characters with uppercase, lowercase, number, and special character'}
          />
          <Input
            label={t('settings.security.confirm_password') || 'Confirm New Password'}
            type="password"
            value={form.confirm_password}
            onChange={e => setForm({ ...form, confirm_password: e.target.value })}
            required
          />
        </div>
        <Button onClick={onSave} className="mt-4" leftIcon={<Key className="w-4 h-4" />}>
          {t('settings.security.update_password') || 'Update Password'}
        </Button>
      </div>

      <div className="pt-6 border-t border-neutral-200 dark:border-neutral-700">
        <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-4">
          {t('settings.security.two_factor') || 'Two-Factor Authentication'}
        </h3>
        <p className="text-neutral-500 dark:text-neutral-400 mb-4">
          {t('settings.security.two_factor_desc') || 'Add an extra layer of security to your account'}
        </p>
        <Button variant="outline" leftIcon={<Shield className="w-4 h-4" />}>
          {t('settings.security.enable_2fa') || 'Enable 2FA'}
        </Button>
      </div>

      <div className="pt-6 border-t border-neutral-200 dark:border-neutral-700">
        <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-4">
          {t('settings.security.sessions') || 'Active Sessions'}
        </h3>
        <div className="space-y-2">
          <SessionItem
            current={true}
            device="Chrome on Windows"
            location="Casablanca, Morocco"
            lastActive="Now"
            t={t}
          />
          <SessionItem
            device="Mobile App"
            location="Rabat, Morocco"
            lastActive="2 hours ago"
            t={t}
          />
        </div>
        <Button variant="ghost" className="mt-4" leftIcon={<AlertCircle className="w-4 h-4" />}>
          {t('settings.security.revoke_all') || 'Revoke All Other Sessions'}
        </Button>
      </div>
    </CardContent>
  </Card>
)

const SessionItem = ({ current, device, location, lastActive, t }: any) => (
  <div className="flex items-center justify-between p-4 rounded-xl bg-neutral-50 dark:bg-neutral-800/50">
    <div className="flex items-center gap-4">
      <div className="w-10 h-10 rounded-lg bg-primary-100 dark:bg-primary-900/30 flex items-center justify-center">
        <Monitor className="w-5 h-5 text-primary-600 dark:text-primary-400" />
      </div>
      <div>
        <p className="font-medium text-neutral-900 dark:text-neutral-100">{device}</p>
        <p className="text-sm text-neutral-500 dark:text-neutral-400">{location}</p>
      </div>
      {current && <Badge variant="success" size="sm" dot>{t('settings.security.current') || 'Current'}</Badge>}
    </div>
    <div className="text-right">
      <p className="text-sm text-neutral-500 dark:text-neutral-400">{lastActive}</p>
      {!current && (
        <Button variant="ghost" size="sm" className="mt-1">
          {t('settings.security.revoke') || 'Revoke'}
        </Button>
      )}
    </div>
  </div>
)

// Appearance Tab
const AppearanceTab = ({ theme, setTheme, language, setLanguage, t }: any) => (
  <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
    <Card>
      <CardHeader>
        <CardTitle>{t('settings.appearance.theme') || 'Theme'}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-3 gap-4">
          <ThemeOption
            value="light"
            label={t('settings.appearance.light') || 'Light'}
            icon={<Sun className="w-6 h-6" />}
            selected={theme === 'light'}
            onClick={() => setTheme('light')}
          />
          <ThemeOption
            value="dark"
            label={t('settings.appearance.dark') || 'Dark'}
            icon={<Moon className="w-6 h-6" />}
            selected={theme === 'dark'}
            onClick={() => setTheme('dark')}
          />
          <ThemeOption
            value="system"
            label={t('settings.appearance.system') || 'System'}
            icon={<Monitor className="w-6 h-6" />}
            selected={theme === 'system'}
            onClick={() => setTheme('system')}
          />
        </div>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>{t('settings.appearance.language') || 'Language'}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          <LanguageOption
            value="fr"
            label="Français"
            flag="🇫🇷"
            selected={language === 'fr'}
            onClick={() => setLanguage('fr')}
          />
          <LanguageOption
            value="ar"
            label="العربية"
            flag="🇲🇦"
            selected={language === 'ar'}
            onClick={() => setLanguage('ar')}
          />
          <LanguageOption
            value="en"
            label="English"
            flag="🇬🇧"
            selected={language === 'en'}
            onClick={() => setLanguage('en')}
          />
        </div>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>{t('settings.appearance.density') || 'Density'}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-3 gap-4">
          <DensityOption value="comfortable" label={t('settings.appearance.comfortable') || 'Comfortable'} />
          <DensityOption value="compact" label={t('settings.appearance.compact') || 'Compact'} />
          <DensityOption value="condensed" label={t('settings.appearance.condensed') || 'Condensed'} />
        </div>
      </CardContent>
    </Card>

    <Card>
      <CardHeader>
        <CardTitle>{t('settings.appearance.animations') || 'Animations'}</CardTitle>
      </CardHeader>
      <CardContent>
        <label className="flex items-center gap-3 cursor-pointer">
          <input type="checkbox" className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500" defaultChecked />
          <span className="text-neutral-700 dark:text-neutral-300">
            {t('settings.apparance.enable_animations') || 'Enable transitions and animations'}
          </span>
        </label>
        <label className="flex items-center gap-3 cursor-pointer mt-3">
          <input type="checkbox" className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500" />
          <span className="text-neutral-700 dark:text-neutral-300">
            {t('settings.appearance.reduce_motion') || 'Reduce motion (accessibility)'}
          </span>
        </label>
      </CardContent>
    </Card>
  </div>
)

const ThemeOption = ({ value, label, icon: Icon, selected, onClick }: any) => (
  <button
    onClick={onClick}
    className={cn(
      'p-4 rounded-xl border-2 transition-all text-left',
      selected
        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
        : 'border-neutral-200 dark:border-neutral-700 hover:border-neutral-300 dark:hover:border-neutral-600'
    )}
  >
    <div className={cn('p-3 rounded-lg text-white mb-3', selected ? 'bg-primary-600' : 'bg-neutral-200 dark:bg-neutral-700')}>
      <Icon className={cn('w-6 h-6', selected ? 'text-white' : 'text-neutral-600 dark:text-neutral-400')} />
    </div>
    <p className="font-medium text-neutral-900 dark:text-neutral-100">{label}</p>
    {selected && <CheckCircle className="w-5 h-5 text-primary-500 mt-2" />}
  </button>
)

const LanguageOption = ({ value, label, flag, selected, onClick }: any) => (
  <button
    onClick={onClick}
    className={cn(
      'w-full p-3 rounded-xl border-2 transition-all text-left flex items-center gap-3',
      selected
        ? 'border-primary-500 bg-primary-50 dark:bg-primary-900/20'
        : 'border-neutral-200 dark:border-neutral-700 hover:border-neutral-300 dark:hover:border-neutral-600'
    )}
  >
    <span className="text-2xl">{flag}</span>
    <span className="font-medium text-neutral-900 dark:text-neutral-100">{label}</span>
    {selected && <CheckCircle className="w-5 h-5 text-primary-500 ml-auto" />}
  </button>
)

const DensityOption = ({ value, label }: any) => (
  <button className="p-3 rounded-lg border border-neutral-200 dark:border-neutral-700 hover:border-neutral-300 dark:hover:border-neutral-600 transition-colors text-left w-full">
    <p className="font-medium text-neutral-900 dark:text-neutral-100">{label}</p>
  </button>
)

// Notifications Tab
const NotificationsTab = ({ t }: any) => (
  <Card>
    <CardHeader>
      <CardTitle>{t('settings.notifications.title') || 'Notifications'}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <NotificationCategory title={t('settings.notifications.email') || 'Email Notifications'} items={[
        { key: 'order_confirmed', label: t('settings.notifications.order_confirmed') || 'Order confirmed', enabled: true },
        { key: 'order_shipped', label: t('settings.notifications.order_shipped') || 'Order shipped', enabled: true },
        { key: 'payment_received', label: t('settings.notifications.payment_received') || 'Payment received', enabled: true },
        { key: 'low_stock', label: t('settings.notifications.low_stock') || 'Low stock alert', enabled: true },
        { key: 'expiring_products', label: t('settings.notifications.expiring_products') || 'Expiring products', enabled: false },
        { key: 'weekly_report', label: t('settings.notifications.weekly_report') || 'Weekly report', enabled: false },
      ]} />
      <NotificationCategory title={t('settings.notifications.in_app') || 'In-App Notifications'} items={[
        { key: 'mentions', label: t('settings.notifications.mentions') || 'Mentions', enabled: true },
        { key: 'comments', label: t('settings.notifications.comments') || 'Comments', enabled: true },
        { key: 'assignments', label: t('settings.notifications.assignments') || 'Task assignments', enabled: true },
      ]} />
    </CardContent>
  </Card>
)

const NotificationCategory = ({ title, items }: any) => (
  <div>
    <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-4">{title}</h3>
    <div className="space-y-3">
      {items.map((item: any) => (
        <label key={item.key} className="flex items-center justify-between p-3 rounded-lg hover:bg-neutral-50 dark:hover:bg-neutral-800/50 cursor-pointer">
          <span className="text-neutral-700 dark:text-neutral-300">{item.label}</span>
          <input
            type="checkbox"
            defaultChecked={item.enabled}
            className="w-5 h-5 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
          />
        </label>
      ))}
    </div>
  </div>
)

// Company Tab
const CompanyTab = ({ form, setForm, saving, onSave, t }: any) => (
  <Card>
    <CardHeader>
      <CardTitle>{t('settings.company.title') || 'Company Information'}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Input label={t('settings.company.name_fr') || 'Name (French)'} value={form.name_fr} onChange={e => setForm({ ...form, name_fr: e.target.value })} required />
        <Input label={t('settings.company.name_ar') || 'Name (Arabic)'} value={form.name_ar} onChange={e => setForm({ ...form, name_ar: e.target.value })} required />
        <Input label={t('settings.company.name_en') || 'Name (English)'} value={form.name_en} onChange={e => setForm({ ...form, name_en: e.target.value })} required />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Input label={t('settings.company.trade_name_fr') || 'Trade Name (French)'} value={form.trade_name_fr} onChange={e => setForm({ ...form, trade_name_fr: e.target.value })} />
        <Input label={t('settings.company.trade_name_ar') || 'Trade Name (Arabic)'} value={form.trade_name_ar} onChange={e => setForm({ ...form, trade_name_ar: e.target.value })} />
        <Input label={t('settings.company.trade_name_en') || 'Trade Name (English)'} value={form.trade_name_en} onChange={e => setForm({ ...form, trade_name_en: e.target.value })} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Input label={t('settings.company.tax_id') || 'Tax ID (ICE)'} value={form.tax_id} onChange={e => setForm({ ...form, tax_id: e.target.value })} />
        <Input label={t('settings.company.vat_number') || 'VAT Number'} value={form.vat_number} onChange={e => setForm({ ...form, vat_number: e.target.value })} />
        <Input label={t('settings.company.rc_number') || 'RC Number'} value={form.rc_number} onChange={e => setForm({ ...form, rc_number: e.target.value })} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <Input label={t('settings.company.address') || 'Address'} value={form.address} onChange={e => setForm({ ...form, address: e.target.value })} className="md:col-span-2" />
        <Input label={t('settings.company.city') || 'City'} value={form.city} onChange={e => setForm({ ...form, city: e.target.value })} />
        <Input label={t('settings.company.state') || 'State/Region'} value={form.state} onChange={e => setForm({ ...form, state: e.target.value })} />
        <Input label={t('settings.company.postal_code') || 'Postal Code'} value={form.postal_code} onChange={e => setForm({ ...form, postal_code: e.target.value })} />
        <Select label={t('settings.company.country') || 'Country'} value={form.country} onChange={v => setForm({ ...form, country: v })} options={[{ value: 'Morocco', label: 'Morocco' }, { value: 'France', label: 'France' }, { value: 'Spain', label: 'Spain' }]} />
        <Input label={t('settings.company.phone') || 'Phone'} value={form.phone} onChange={e => setForm({ ...form, phone: e.target.value })} />
        <Input label={t('settings.company.email') || 'Email'} type="email" value={form.email} onChange={e => setForm({ ...form, email: e.target.value })} />
        <Input label={t('settings.company.website') || 'Website'} value={form.website} onChange={e => setForm({ ...form, website: e.target.value })} />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Select label={t('settings.company.currency') || 'Currency'} value={form.currency} onChange={v => setForm({ ...form, currency: v })} options={[{ value: 'MAD', label: 'MAD' }, { value: 'EUR', label: 'EUR' }, { value: 'USD', label: 'USD' }]} />
        <Select label={t('settings.company.timezone') || 'Timezone'} value={form.timezone} onChange={v => setForm({ ...form, timezone: v })} options={[{ value: 'Africa/Casablanca', label: 'Africa/Casablanca' }, { value: 'Europe/Paris', label: 'Europe/Paris' }]} />
        <Select label={t('settings.company.fiscal_year_start') || 'Fiscal Year Start'} value={form.fiscal_year_start} onChange={v => setForm({ ...form, fiscal_year_start: Number(v) })} options={[{ value: '1', label: 'January' }, { value: '4', label: 'April' }, { value: '7', label: 'July' }, { value: '10', label: 'October' }]} />
      </div>

      <Button onClick={onSave} loading={saving} leftIcon={<Save className="w-4 h-4" />} className="mt-4">
        {t('common.save') || 'Save Changes'}
      </Button>
    </CardContent>
  </Card>
)

// Users Tab
const UsersTab = ({ users, loading, onUpdate, onDelete, t }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('settings.users.title') || 'User Management'}</CardTitle>
      <Button leftIcon={<Plus className="w-4 h-4" />}>{t('settings.users.add') || 'Add User'}</Button>
    </CardHeader>
    <CardContent>
      {loading ? (
        <div className="text-center py-8">Loading...</div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('settings.users.name')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('settings.users.email')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('settings.users.role')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('settings.users.status')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('settings.users.last_login')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {users.map((user: any) => (
                <tr key={user.id}>
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-3">
                      <Avatar name={user.full_name} size="sm" />
                      <div>
                        <p className="font-medium">{user.full_name}</p>
                        <p className="text-sm text-neutral-500">@{user.username}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3">{user.email}</td>
                  <td className="px-4 py-3">
                    <Badge variant={getRoleBadgeVariant(user.role)}>
                      {t(`roles.${user.role}`) || user.role}
                    </Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={user.is_active ? 'success' : 'default'} dot>
                      {user.is_active ? t('common.active') : t('common.inactive')}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-sm text-neutral-500">
                    {user.last_login ? formatDate(user.last_login) : t('common.never')}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <Dropdown
                      trigger={
                        <button className="p-2 rounded-lg text-neutral-400 hover:text-neutral-600 hover:bg-neutral-100">
                          <MoreHorizontal className="w-5 h-5" />
                        </button>
                      }
                      items={[
                        { label: t('common.edit'), icon: <Edit className="w-4 h-4" />, onClick: () => {} },
                        { label: user.is_active ? t('common.deactivate') : t('common.activate'), icon: user.is_active ? <AlertCircle className="w-4 h-4" /> : <CheckCircle className="w-4 h-4" />, onClick: () => onUpdate.mutate({ id: user.id, data: { is_active: !user.is_active } }) },
                        { divider: true },
                        { label: t('common.delete'), icon: <Trash2 className="w-4 h-4" />, danger: true, onClick: () => onDelete.mutate(user.id) },
                      ]}
                      align="right"
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </CardContent>
  </Card>
)

function getRoleBadgeVariant(role: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (role) {
    case 'super_admin': return 'danger'
    case 'admin': return 'warning'
    case 'manager': return 'primary'
    case 'sales': return 'info'
    case 'warehouse': return 'success'
    case 'accounting': return 'secondary'
    case 'driver': return 'default'
    case 'viewer': return 'default'
    default: return 'default'
  }
}

// Placeholder tabs
const RolesTab = ({ t }: any) => (
  <Card>
    <CardContent className="py-12 text-center">
      <Shield className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
      <p className="text-neutral-500 dark:text-neutral-400">Roles & Permissions - to be implemented</p>
    </CardContent>
  </Card>
)

const LocalizationTab = ({ t }: any) => (
  <Card>
    <CardContent className="py-12 text-center">
      <Globe className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
      <p className="text-neutral-500 dark:text-neutral-400">Localization settings - to be implemented</p>
    </CardContent>
  </Card>
)

const IntegrationsTab = ({ t }: any) => (
  <Card>
    <CardContent className="py-12 text-center">
      <Plug className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
      <p className="text-neutral-500 dark:text-neutral-400">Integrations - to be implemented</p>
    </CardContent>
  </Card>
)

const BackupTab = ({ t }: any) => (
  <Card>
    <CardContent className="py-12 text-center">
      <Database className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
      <p className="text-neutral-500 dark:text-neutral-400">Backup & Restore - to be implemented</p>
    </CardContent>
  </Card>
)

const AccessDenied = ({ t }: any) => (
  <Card>
    <CardContent className="py-12 text-center">
      <AlertCircle className="w-12 h-12 mx-auto text-amber-500 mb-4" />
      <h3 className="text-lg font-medium text-neutral-900 dark:text-neutral-100 mb-2">
        {t('settings.access_denied') || 'Access Denied'}
      </h3>
      <p className="text-neutral-500 dark:text-neutral-400">
        {t('settings.access_denied_desc') || 'You do not have permission to view this page.'}
      </p>
    </CardContent>
  </Card>
)