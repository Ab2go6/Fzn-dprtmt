import { Suspense, lazy } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Layout } from '@/components/layout/Layout'
import { useAuth } from '@/contexts/AuthContext'

// Pages
const Login = lazy(() => import('@/pages/Login').then(m => ({ default: m.Login })))
const Dashboard = lazy(() => import('@/pages/Dashboard').then(m => ({ default: m.Dashboard })))
const Products = lazy(() => import('@/pages/Products').then(m => ({ default: m.Products })))
const Suppliers = lazy(() => import('@/pages/Suppliers').then(m => ({ default: m.Suppliers })))
const Customers = lazy(() => import('@/pages/Customers').then(m => ({ default: m.Customers })))
const Accounting = lazy(() => import('@/pages/Accounting').then(m => ({ default: m.Accounting })))
const Packaging = lazy(() => import('@/pages/Packaging').then(m => ({ default: m.Packaging })))
const Deliveries = lazy(() => import('@/pages/Deliveries').then(m => ({ default: m.Deliveries })))
const Settings = lazy(() => import('@/pages/Settings').then(m => ({ default: m.Settings })))
const WarehousePicking = lazy(() => import('@/pages/WarehousePicking').then(m => ({ default: m.WarehousePicking })))

// Skeleton loader
const PageSkeleton = () => (
  <div className="space-y-6 animate-pulse">
    <div className="h-8 bg-neutral-200 dark:bg-neutral-700 rounded w-1/4" />
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
      {[1, 2, 3, 4].map(i => (
        <div key={i} className="h-24 bg-neutral-200 dark:bg-neutral-700 rounded-xl" />
      ))}
    </div>
    <div className="h-64 bg-neutral-200 dark:bg-neutral-700 rounded-xl" />
  </div>
)

const ProtectedRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <Suspense fallback={<PageSkeleton />}>
        <div className="min-h-screen flex items-center justify-center">
          <div className="w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full animate-spin" />
        </div>
      </Suspense>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

const PublicRoute = ({ children }: { children: React.ReactNode }) => {
  const { isAuthenticated, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-primary-500 border-t-transparent rounded-full animate-spin" />
      </div>
    )
  }

  if (isAuthenticated) {
    return <Navigate to="/" replace />
  }

  return <>{children}</>
}

const AppRoutes = () => {
  const { t } = useTranslation()

  return (
    <Routes>
      {/* Public routes */}
      <Route
        path="/login"
        element={
          <PublicRoute>
            <Suspense fallback={<PageSkeleton />}>
              <Login />
            </Suspense>
          </PublicRoute>
        }
      />

      {/* Protected routes with Layout */}
      <Route
        element={
          <ProtectedRoute>
            <Suspense fallback={<PageSkeleton />}>
              <Layout />
            </Suspense>
          </ProtectedRoute>
        }
      >
        <Route index element={<Navigate to="/dashboard" replace />} />
        <Route
          path="dashboard"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Dashboard />
            </Suspense>
          }
        />
        <Route
          path="products"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Products />
            </Suspense>
          }
        />
        <Route
          path="suppliers"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Suppliers />
            </Suspense>
          }
        />
        <Route
          path="customers"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Customers />
            </Suspense>
          }
        />
        <Route
          path="accounting"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Accounting />
            </Suspense>
          }
        />
        <Route
          path="packaging"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Packaging />
            </Suspense>
          }
        />
        <Route
          path="deliveries"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Deliveries />
            </Suspense>
          }
        />
        <Route
          path="warehouse/picking"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <WarehousePicking />
            </Suspense>
          }
        />
        <Route
          path="settings"
          element={
            <Suspense fallback={<PageSkeleton />}>
              <Settings />
            </Suspense>
          }
        />
      </Route>

      {/* Catch-all */}
      <Route path="*" element={<Navigate to="/dashboard" replace />} />
    </Routes>
  )
}

export const App = () => {
  const { t } = useTranslation()

  return (
    <div className="min-h-screen bg-neutral-50 dark:bg-neutral-950" dir={t('dir') || 'ltr'}>
      <AppRoutes />
    </div>
  )
}

export default App