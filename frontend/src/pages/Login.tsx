import { useState } from 'react'
import { useNavigate, useLocation } from 'react-router-dom'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { useTranslation } from 'react-i18next'
import { cn } from '@/utils/helpers'
import { loginSchema, type LoginFormData } from '@/utils/validation'
import { useAuth } from '@/contexts/AuthContext'
import { Button, Input } from '@/components/ui'
import { Package, Eye, EyeOff, Loader2, AlertCircle, Mail, Lock } from 'lucide-react'

export const Login = () => {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const location = useLocation()
  const { login, isLoading } = useAuth()
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const from = (location.state as any)?.from?.pathname || '/dashboard'

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginFormData>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: '',
      password: '',
      remember_me: false,
    },
  })

  const onSubmit = async (data: LoginFormData) => {
    setError(null)
    try {
      await login(data.email, data.password, data.remember_me)
      navigate(from, { replace: true })
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || t('auth.login_failed'))
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-neutral-50 dark:bg-neutral-950 px-4">
      <div className="w-full max-w-md">
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-primary-600 mb-6">
            <Package className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-neutral-900 dark:text-neutral-100">FOUZANA ERP</h1>
          <p className="mt-2 text-neutral-500 dark:text-neutral-400">
            {t('auth.sign_in_subtitle') || 'Sign in to your account'}
          </p>
        </div>

        <div className="bg-white dark:bg-neutral-900 rounded-2xl border border-neutral-200 dark:border-neutral-700 shadow-sm p-8">
          {error && (
            <div className="mb-6 p-4 rounded-xl bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 flex items-center gap-3 text-red-700 dark:text-red-300" role="alert">
              <AlertCircle className="w-5 h-5 flex-shrink-0" />
              <p className="text-sm">{error}</p>
            </div>
          )}

          <form onSubmit={handleSubmit(onSubmit)} className="space-y-5" noValidate>
            <Input
              label={t('auth.email') || 'Email'}
              type="email"
              placeholder={t('auth.email_placeholder') || 'you@company.com'}
              error={errors.email?.message}
              leftIcon={<Mail className="w-5 h-5" />}
              {...register('email')}
              autoComplete="email"
              required
            />

            <div className="relative">
              <Input
                label={t('auth.password') || 'Password'}
                type={showPassword ? 'text' : 'password'}
                placeholder={t('auth.password_placeholder') || '••••••••'}
                error={errors.password?.message}
                leftIcon={<Lock className="w-5 h-5" />}
                rightIcon={
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="text-neutral-400 hover:text-neutral-600 dark:hover:text-neutral-300"
                    aria-label={showPassword ? t('auth.hide_password') : t('auth.show_password')}
                  >
                    {showPassword ? <EyeOff className="w-5 h-5" /> : <Eye className="w-5 h-5" />}
                  </button>
                }
                {...register('password')}
                autoComplete="current-password"
                required
              />
            </div>

            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  {...register('remember_me')}
                  className="w-4 h-4 rounded border-neutral-300 text-primary-600 focus:ring-primary-500"
                />
                <span className="text-sm text-neutral-600 dark:text-neutral-400">
                  {t('auth.remember_me') || 'Remember me'}
                </span>
              </label>
              <a href="#" className="text-sm text-primary-600 hover:text-primary-700 dark:text-primary-400">
                {t('auth.forgot_password') || 'Forgot password?'}
              </a>
            </div>

            <Button
              type="submit"
              className="w-full"
              size="lg"
              loading={isLoading}
              leftIcon={isLoading ? <Loader2 className="w-5 h-5 animate-spin" /> : undefined}
            >
              {t('auth.sign_in') || 'Sign in'}
            </Button>
          </form>

          <div className="mt-6 pt-6 border-t border-neutral-200 dark:border-neutral-700">
            <p className="text-center text-sm text-neutral-500 dark:text-neutral-400">
              {t('auth.demo_credentials') || 'Demo credentials:'}
            </p>
            <div className="mt-3 space-y-2 text-sm">
              <div className="flex justify-between text-neutral-600 dark:text-neutral-400 font-mono text-xs bg-neutral-50 dark:bg-neutral-800 p-2 rounded">
                <span>admin@fouzana.com</span>
                <span className="font-medium">admin123</span>
              </div>
              <div className="flex justify-between text-neutral-600 dark:text-neutral-400 font-mono text-xs bg-neutral-50 dark:bg-neutral-800 p-2 rounded">
                <span>manager@fouzana.com</span>
                <span className="font-medium">manager123</span>
              </div>
              <div className="flex justify-between text-neutral-600 dark:text-neutral-400 font-mono text-xs bg-neutral-50 dark:bg-neutral-800 p-2 rounded">
                <span>sales@fouzana.com</span>
                <span className="font-medium">sales123</span>
              </div>
            </div>
          </div>
        </div>

        <p className="mt-6 text-center text-sm text-neutral-500 dark:text-neutral-400">
          {t('auth.version') || 'Version'} 1.0.0
        </p>
      </div>
    </div>
  )
}