export interface User {
  id: string
  email: string
  username: string
  full_name: string
  phone: string | null
  avatar_url: string | null
  role: UserRole
  status: UserStatus
  language: string
  timezone: string
  is_superuser: boolean
  is_verified: boolean
  last_login_at: string | null
  failed_login_attempts: number
  locked_until: string | null
  created_at: string
  updated_at: string
}

export interface UserProfile {
  id: string
  email: string
  username: string
  full_name: string
  phone: string | null
  avatar_url: string | null
  role: UserRole
  status: UserStatus
  language: string
  timezone: string
  is_superuser: boolean
  is_verified: boolean
  last_login_at: string | null
  created_at: string
  updated_at: string
  permissions: string[]
}

export type UserRole =
  | 'super_admin'
  | 'admin'
  | 'manager'
  | 'sales'
  | 'warehouse'
  | 'accounting'
  | 'driver'
  | 'viewer'

export type UserStatus =
  | 'active'
  | 'inactive'
  | 'pending'
  | 'locked'

export interface Token {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface LoginRequest {
  email: string
  password: string
  remember_me?: boolean
}

export interface RegisterRequest {
  email: string
  username: string
  full_name: string
  password: string
  confirm_password: string
  phone?: string
  language?: 'fr' | 'ar' | 'en'
}

export interface RefreshRequest {
  refresh_token: string
}

export interface PasswordChangeRequest {
  current_password: string
  new_password: string
  confirm_password: string
}

export interface PasswordResetRequest {
  email: string
}

export interface PasswordResetConfirm {
  token: string
  new_password: string
  confirm_password: string
}

export interface UserCreate {
  email: string
  username: string
  full_name: string
  phone?: string
  password: string
  confirm_password: string
  role?: UserRole
  language?: 'fr' | 'ar' | 'en'
  timezone?: string
  is_active?: boolean
}

export interface UserUpdate {
  email?: string
  username?: string
  full_name?: string
  phone?: string
  role?: UserRole
  language?: 'fr' | 'ar' | 'en'
  timezone?: string
  is_active?: boolean
  status?: UserStatus
  avatar_url?: string
}

export interface UserListResponse {
  id: string
  email: string
  username: string
  full_name: string
  phone: string | null
  role: UserRole
  status: UserStatus
  language: string
  is_superuser: boolean
  last_login_at: string | null
  created_at: string
}

export interface Permission {
  value: string
  label: string
  category: string
}

export const ROLE_PERMISSIONS: Record<UserRole, string[]> = {
  super_admin: ['*'],
  admin: [
    'user:create', 'user:read', 'user:update', 'user:delete',
    'product:create', 'product:read', 'product:update', 'product:delete',
    'supplier:create', 'supplier:read', 'supplier:update', 'supplier:delete',
    'customer:create', 'customer:read', 'customer:update', 'customer:delete',
    'inventory:read', 'inventory:adjust', 'inventory:transfer',
    'purchase:create', 'purchase:read', 'purchase:approve',
    'sale:create', 'sale:read', 'sale:approve',
    'accounting:read', 'accounting:write', 'accounting:approve',
    'report:view', 'report:export',
    'settings:read', 'settings:write',
  ],
  manager: [
    'user:read',
    'product:create', 'product:read', 'product:update',
    'supplier:create', 'supplier:read', 'supplier:update',
    'customer:create', 'customer:read', 'customer:update',
    'inventory:read', 'inventory:adjust', 'inventory:transfer',
    'purchase:create', 'purchase:read', 'purchase:approve',
    'sale:create', 'sale:read', 'sale:approve',
    'accounting:read', 'report:view', 'report:export',
  ],
  sales: [
    'product:read',
    'customer:create', 'customer:read', 'customer:update',
    'inventory:read',
    'sale:create', 'sale:read',
    'report:view',
  ],
  warehouse: [
    'product:read',
    'supplier:read',
    'inventory:read', 'inventory:adjust', 'inventory:transfer',
    'purchase:read',
    'sale:read',
  ],
  accounting: [
    'product:read',
    'supplier:read',
    'customer:read',
    'purchase:read',
    'sale:read',
    'accounting:read', 'accounting:write', 'accounting:approve',
    'report:view', 'report:export',
  ],
  driver: [
    'sale:read',
  ],
  viewer: [
    'product:read',
    'supplier:read',
    'customer:read',
    'inventory:read',
    'purchase:read',
    'sale:read',
    'report:view',
  ],
}

export function getPermissionsForRole(role: UserRole): string[] {
  return ROLE_PERMISSIONS[role] || []
}

export function userHasPermission(userRole: UserRole, permission: string): boolean {
  const permissions = getPermissionsForRole(userRole)
  return permissions.includes('*') || permissions.includes(permission)
}