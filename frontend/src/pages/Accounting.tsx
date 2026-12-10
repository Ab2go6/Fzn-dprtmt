import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { useQuery } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { cn, formatCurrency, formatDate } from '@/utils/helpers'
import { api } from '@/services/api'
import { Button, Card, CardHeader, CardTitle, CardContent, Badge, Tabs, TabPanel } from '@/components/ui'
import {
  Plus,
  CreditCard,
  FileText,
  BarChart2,
  DollarSign,
  Receipt,
  RefreshCw,
  Eye,
  Edit,
  MoreHorizontal,
  Download,
  Filter,
  Search,
  ChevronLeft,
  ChevronRight,
} from 'lucide-react'

interface Account {
  id: string
  code: string
  name_fr: string
  name_ar: string
  name_en: string
  account_type: string
  parent_id: string | null
  currency: string
  current_balance: number
  is_active: boolean
}

interface JournalEntry {
  id: string
  code: string
  date: string
  reference: string
  description_fr: string | null
  description_ar: string | null
  description_en: string | null
  status: string
  total_debit: number
  total_credit: number
  lines_count: number
  created_by: string
  created_at: string
}

interface Invoice {
  id: string
  code: string
  customer_id: string
  customer?: { name_fr: string }
  invoice_date: string
  due_date: string
  status: string
  subtotal: number
  tax_amount: number
  total_amount: number
  currency: string
  created_at: string
}

interface Payment {
  id: string
  code: string
  customer_id: string | null
  supplier_id: string | null
  customer?: { name_fr: string }
  supplier?: { name_fr: string }
  payment_date: string
  amount: number
  currency: string
  payment_method: string
  status: string
  reference: string | null
  created_at: string
}

export const Accounting = () => {
  const { t, i18n } = useTranslation()
  const navigate = useNavigate()
  const isRTL = i18n.language === 'ar'
  const [activeTab, setActiveTab] = useState<'accounts' | 'journals' | 'invoices' | 'payments' | 'reports' | 'tax'>('accounts')

  const { data: accountsData } = useQuery({
    queryKey: ['accounts'],
    queryFn: () => api.get('/accounting/accounts', { params: { page_size: 500 } }),
    select: data => data.items,
  })

  const { data: journalsData } = useQuery({
    queryKey: ['journal-entries'],
    queryFn: () => api.get('/accounting/journals', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: invoicesData } = useQuery({
    queryKey: ['accounting-invoices'],
    queryFn: () => api.get('/accounting/invoices', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  const { data: paymentsData } = useQuery({
    queryKey: ['accounting-payments'],
    queryFn: () => api.get('/accounting/payments', { params: { page_size: 100 } }),
    select: data => data.items,
  })

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-neutral-900 dark:text-neutral-100">
            {t('accounting.title') || 'Accounting & Finance'}
          </h1>
          <p className="text-neutral-500 dark:text-neutral-400 mt-1">
            {t('accounting.subtitle') || 'Manage your finances, accounts, and reporting'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Button variant="outline" leftIcon={<RefreshCw className="w-4 h-4" />}>Refresh</Button>
          <Button variant="outline" leftIcon={<Download className="w-4 h-4" />}>Export</Button>
          {activeTab === 'accounts' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/accounts/new')}>
              {t('accounting.new_account') || 'New Account'}
            </Button>
          )}
          {activeTab === 'journals' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/journals/new')}>
              {t('accounting.new_journal') || 'New Journal Entry'}
            </Button>
          )}
          {activeTab === 'invoices' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/invoices/new')}>
              {t('accounting.new_invoice') || 'New Invoice'}
            </Button>
          )}
          {activeTab === 'payments' && (
            <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/payments/new')}>
              {t('accounting.new_payment') || 'Record Payment'}
            </Button>
          )}
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <SummaryCard
          title={t('accounting.total_assets') || 'Total Assets'}
          value={formatCurrency(1250000)}
          icon={DollarSign}
          color="bg-green-500"
          trend={{ value: 12.5, positive: true }}
        />
        <SummaryCard
          title={t('accounting.total_liabilities') || 'Total Liabilities'}
          value={formatCurrency(450000)}
          icon={CreditCard}
          color="bg-red-500"
          trend={{ value: 3.2, positive: false }}
        />
        <SummaryCard
          title={t('accounting.equity') || 'Equity'}
          value={formatCurrency(800000)}
          icon={BarChart2}
          color="bg-blue-500"
          trend={{ value: 8.7, positive: true }}
        />
        <SummaryCard
          title={t('accounting.cash_flow') || 'Cash Flow (MTD)'}
          value={formatCurrency(125000)}
          icon={Receipt}
          color="bg-purple-500"
          trend={{ value: 15.3, positive: true }}
        />
      </div>

      {/* Tabs */}
      <Tabs
        tabs={[
          { id: 'accounts', label: t('accounting.tab.accounts') || 'Chart of Accounts', icon: BarChart2 },
          { id: 'journals', label: t('accounting.tab.journals') || 'Journal Entries', icon: FileText },
          { id: 'invoices', label: t('accounting.tab.invoices') || 'Invoices', icon: Receipt },
          { id: 'payments', label: t('accounting.tab.payments') || 'Payments', icon: CreditCard },
          { id: 'reports', label: t('accounting.tab.reports') || 'Reports', icon: BarChart2 },
          { id: 'tax', label: t('accounting.tab.tax') || 'Tax', icon: Filter },
        ]}
        activeTab={activeTab}
        onChange={setActiveTab}
      />

      {activeTab === 'accounts' && (
        <AccountsTab accounts={accountsData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'journals' && (
        <JournalsTab journals={journalsData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'invoices' && (
        <InvoicesTab invoices={invoicesData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'payments' && (
        <PaymentsTab payments={paymentsData || []} t={t} navigate={navigate} />
      )}

      {activeTab === 'reports' && (
        <ReportsTab t={t} />
      )}

      {activeTab === 'tax' && (
        <TaxTab t={t} />
      )}
    </div>
  )
}

const SummaryCard = ({ title, value, icon: Icon, color, trend }: any) => (
  <Card>
    <CardContent className="p-6">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-neutral-500 dark:text-neutral-400">{title}</p>
          <p className="mt-2 text-2xl font-bold text-neutral-900 dark:text-neutral-100">{value}</p>
          {trend && (
            <div className="mt-2 flex items-center gap-1 text-sm">
              {trend.positive ? (
                <ChevronRight className="w-4 h-4 text-green-500" />
              ) : (
                <ChevronLeft className="w-4 h-4 text-red-500" />
              )}
              <span className={cn('font-medium', trend.positive ? 'text-green-600 dark:text-green-400' : 'text-red-600 dark:text-red-400')}>
                {trend.value > 0 ? '+' : ''}{trend.value}%
              </span>
              <span className="text-neutral-500 dark:text-neutral-400">{t('common.vs_last_month') || 'vs last month'}</span>
            </div>
          )}
        </div>
        <div className={cn('p-3 rounded-xl', color)}>
          <Icon className="w-6 h-6 text-white" />
        </div>
      </div>
    </CardContent>
  </Card>
)

const AccountsTab = ({ accounts, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('accounting.chart_of_accounts') || 'Chart of Accounts'}</CardTitle>
    </CardHeader>
    <CardContent>
      {accounts.length === 0 ? (
        <div className="text-center py-12">
          <BarChart2 className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('accounting.no_accounts') || 'No accounts found'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/accounts/new')}>
            {t('accounting.create_first_account') || 'Create your first account'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.name')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.type')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.parent')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('accounting.balance')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {accounts.map((account: any) => (
                <tr key={account.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{account.code}</td>
                  <td className="px-4 py-3">
                    <p className="font-medium">{i18n.language === 'ar' ? account.name_ar : account.name_fr}</p>
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={getAccountTypeBadgeVariant(account.account_type)}>
                      {t(`accounting.types.${account.account_type}`) || account.account_type}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-sm text-neutral-500">-</td>
                  <td className="px-4 py-3 text-right font-medium">
                    {formatCurrency(account.current_balance, account.currency)}
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={account.is_active ? 'success' : 'default'} dot>
                      {account.is_active ? t('common.active') : t('common.inactive')}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Eye className="w-4 h-4" />
                    </button>
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Edit className="w-4 h-4" />
                    </button>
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

const JournalsTab = ({ journals, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('accounting.journal_entries') || 'Journal Entries'}</CardTitle>
    </CardHeader>
    <CardContent>
      {journals.length === 0 ? (
        <div className="text-center py-12">
          <FileText className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('accounting.no_journals') || 'No journal entries'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/journals/new')}>
            {t('accounting.create_first_journal') || 'Create your first entry'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.date')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.reference')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.description')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('accounting.debit')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('accounting.credit')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {journals.map((journal: any) => (
                <tr key={journal.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{journal.code}</td>
                  <td className="px-4 py-3">{formatDate(journal.date)}</td>
                  <td className="px-4 py-3">{journal.reference || '-'}</td>
                  <td className="px-4 py-3 max-w-xs truncate">
                    {i18n.language === 'ar' ? journal.description_ar : journal.description_fr}
                  </td>
                  <td className="px-4 py-3 text-right font-medium text-green-600">
                    {formatCurrency(journal.total_debit)}
                  </td>
                  <td className="px-4 py-3 text-right font-medium text-red-600">
                    {formatCurrency(journal.total_credit)}
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={getJournalStatusBadgeVariant(journal.status)}>
                      {t(`accounting.journal_status.${journal.status}`) || journal.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Eye className="w-4 h-4" />
                    </button>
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

const InvoicesTab = ({ invoices, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('accounting.invoices') || 'Invoices'}</CardTitle>
    </CardHeader>
    <CardContent>
      {invoices.length === 0 ? (
        <div className="text-center py-12">
          <Receipt className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('accounting.no_invoices') || 'No invoices'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/invoices/new')}>
            {t('accounting.create_first_invoice') || 'Create your first invoice'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.customer')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.invoice_date')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.due_date')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('accounting.amount')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {invoices.map((invoice: any) => (
                <tr key={invoice.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{invoice.code}</td>
                  <td className="px-4 py-3">{invoice.customer?.name_fr || '-'}</td>
                  <td className="px-4 py-3">{formatDate(invoice.invoice_date)}</td>
                  <td className="px-4 py-3">{formatDate(invoice.due_date)}</td>
                  <td className="px-4 py-3 text-right font-medium">
                    {formatCurrency(invoice.total_amount, invoice.currency)}
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={getInvoiceStatusBadgeVariant(invoice.status)}>
                      {t(`accounting.invoice_status.${invoice.status}`) || invoice.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Eye className="w-4 h-4" />
                    </button>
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

const PaymentsTab = ({ payments, t, navigate }: any) => (
  <Card>
    <CardHeader className="flex flex-row items-center justify-between">
      <CardTitle>{t('accounting.payments') || 'Payments'}</CardTitle>
    </CardHeader>
    <CardContent>
      {payments.length === 0 ? (
        <div className="text-center py-12">
          <CreditCard className="w-12 h-12 mx-auto text-neutral-300 dark:text-neutral-600 mb-4" />
          <p className="text-neutral-500 dark:text-neutral-400 mb-4">{t('accounting.no_payments') || 'No payments recorded'}</p>
          <Button leftIcon={<Plus className="w-4 h-4" />} onClick={() => navigate('/accounting/payments/new')}>
            {t('accounting.record_first_payment') || 'Record your first payment'}
          </Button>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-neutral-200 dark:border-neutral-700">
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.code')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.party')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.date')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('accounting.amount')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.method')}</th>
                <th className="px-4 py-3 text-left text-sm font-medium text-neutral-500">{t('accounting.status')}</th>
                <th className="px-4 py-3 text-right text-sm font-medium text-neutral-500">{t('common.actions')}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-neutral-200 dark:divide-neutral-700">
              {payments.map((payment: any) => (
                <tr key={payment.id} className="hover:bg-neutral-50 dark:hover:bg-neutral-800/50">
                  <td className="px-4 py-3 font-mono text-sm">{payment.code}</td>
                  <td className="px-4 py-3">
                    {payment.customer?.name_fr || payment.supplier?.name_fr || '-'}
                  </td>
                  <td className="px-4 py-3">{formatDate(payment.payment_date)}</td>
                  <td className="px-4 py-3 text-right font-medium">
                    {formatCurrency(payment.amount, payment.currency)}
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant="secondary">{t(`accounting.payment_method.${payment.payment_method}`) || payment.payment_method}</Badge>
                  </td>
                  <td className="px-4 py-3">
                    <Badge variant={getPaymentStatusBadgeVariant(payment.status)}>
                      {t(`accounting.payment_status.${payment.status}`) || payment.status}
                    </Badge>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <button className="p-2 rounded-lg hover:bg-neutral-100 dark:hover:bg-neutral-800">
                      <Eye className="w-4 h-4" />
                    </button>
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

const ReportsTab = ({ t }: any) => (
  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
    {[
      { id: 'balance_sheet', title: t('accounting.reports.balance_sheet') || 'Balance Sheet', icon: BarChart2 },
      { id: 'income_statement', title: t('accounting.reports.income_statement') || 'Income Statement', icon: DollarSign },
      { id: 'cash_flow', title: t('accounting.reports.cash_flow') || 'Cash Flow Statement', icon: CreditCard },
      { id: 'trial_balance', title: t('accounting.reports.trial_balance') || 'Trial Balance', icon: FileText },
      { id: 'aged_receivables', title: t('accounting.reports.aged_receivables') || 'Aged Receivables', icon: Receipt },
      { id: 'aged_payables', title: t('accounting.reports.aged_payables') || 'Aged Payables', icon: CreditCard },
      { id: 'general_ledger', title: t('accounting.reports.general_ledger') || 'General Ledger', icon: BarChart2 },
      { id: 'tax_report', title: t('accounting.reports.tax_report') || 'Tax Report', icon: Filter },
    ].map((report) => (
      <Card key={report.id} className="hover:border-primary-300 dark:hover:border-primary-700 cursor-pointer transition-colors">
        <CardContent className="p-6 text-center">
          <div className="p-3 rounded-xl bg-primary-100 dark:bg-primary-900/30 inline-flex mb-4">
            <report.icon className="w-8 h-8 text-primary-600 dark:text-primary-400" />
          </div>
          <h3 className="font-semibold text-neutral-900 dark:text-neutral-100">{report.title}</h3>
          <p className="text-sm text-neutral-500 dark:text-neutral-400 mt-2">
            {t('accounting.reports.view_report') || 'View report'}
          </p>
        </CardContent>
      </Card>
    ))}
  </div>
)

const TaxTab = ({ t }: any) => (
  <Card>
    <CardHeader>
      <CardTitle>{t('accounting.tax_management') || 'Tax Management'}</CardTitle>
    </CardHeader>
    <CardContent className="space-y-6">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <TaxRateCard label={t('accounting.vat') || 'VAT'} rate="20%" period="Monthly" due="15th of next month" />
        <TaxRateCard label={t('accounting.is') || 'IS (Corporate Tax)'} rate="31%" period="Quarterly" due="End of following month" />
        <TaxRateCard label={t('accounting.cnss') || 'CNSS'} rate="Variable" period="Monthly" due="15th of next month" />
      </div>
      <div className="pt-6 border-t border-neutral-200 dark:border-neutral-700">
        <h3 className="text-lg font-medium mb-4">{t('accounting.tax_returns') || 'Tax Returns'}</h3>
        <div className="space-y-2">
          <TaxReturnRow period="Q1 2024" type="VAT" amount="45,200 MAD" status="submitted" dueDate="2024-04-20" />
          <TaxReturnRow period="Q1 2024" type="IS" amount="125,000 MAD" status="draft" dueDate="2024-04-30" />
          <TaxReturnRow period="Mar 2024" type="CNSS" amount="18,500 MAD" status="paid" dueDate="2024-04-15" />
        </div>
      </div>
    </CardContent>
  </Card>
)

const TaxRateCard = ({ label, rate, period, due }: any) => (
  <div className="p-4 rounded-xl border border-neutral-200 dark:border-neutral-700 bg-neutral-50 dark:bg-neutral-800/50">
    <p className="text-sm text-neutral-500 dark:text-neutral-400 mb-1">{label}</p>
    <p className="text-3xl font-bold text-neutral-900 dark:text-neutral-100 mb-2">{rate}</p>
    <p className="text-sm text-neutral-500 dark:text-neutral-400">{period} filing</p>
    <p className="text-xs text-neutral-400 dark:text-neutral-500 mt-1">Due: {due}</p>
  </div>
)

const TaxReturnRow = ({ period, type, amount, status, dueDate }: any) => (
  <div className="flex items-center justify-between p-4 rounded-lg border border-neutral-200 dark:border-neutral-700">
    <div>
      <p className="font-medium">{period} - {type}</p>
      <p className="text-sm text-neutral-500">Due: {formatDate(dueDate)}</p>
    </div>
    <div className="text-right">
      <p className="font-semibold text-neutral-900 dark:text-neutral-100">{amount}</p>
      <Badge variant={status === 'paid' ? 'success' : status === 'submitted' ? 'info' : status === 'draft' ? 'warning' : 'danger'}>
        {status}
      </Badge>
    </div>
  </div>
)

function getAccountTypeBadgeVariant(type: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (type) {
    case 'asset': return 'success'
    case 'liability': return 'danger'
    case 'equity': return 'primary'
    case 'revenue': return 'info'
    case 'expense': return 'warning'
    default: return 'default'
  }
}

function getJournalStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'draft': return 'warning'
    case 'posted': return 'success'
    case 'reversed': return 'danger'
    default: return 'default'
  }
}

function getInvoiceStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'draft': return 'default'
    case 'sent': return 'info'
    case 'paid': return 'success'
    case 'partial': return 'warning'
    case 'overdue': return 'danger'
    case 'cancelled': return 'danger'
    default: return 'default'
  }
}

function getPaymentStatusBadgeVariant(status: string): 'default' | 'success' | 'warning' | 'danger' | 'info' | 'primary' | 'secondary' {
  switch (status) {
    case 'pending': return 'warning'
    case 'completed': return 'success'
    case 'failed': return 'danger'
    case 'refunded': return 'info'
    default: return 'default'
  }
}