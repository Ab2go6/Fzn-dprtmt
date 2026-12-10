import { z } from 'zod'

export const emailSchema = z.string().email('Invalid email address')

export const passwordSchema = z
  .string()
  .min(8, 'Password must be at least 8 characters')
  .regex(/[A-Z]/, 'Password must contain at least one uppercase letter')
  .regex(/[a-z]/, 'Password must contain at least one lowercase letter')
  .regex(/[0-9]/, 'Password must contain at least one number')
  .regex(/[^A-Za-z0-9]/, 'Password must contain at least one special character')

export const requiredString = (fieldName: string) => z.string().min(1, `${fieldName} is required`)

export const optionalString = () => z.string().optional().nullable()

export const positiveNumber = (fieldName: string) => z.number().positive(`${fieldName} must be positive`)

export const nonNegativeNumber = (fieldName: string) => z.number().min(0, `${fieldName} must be non-negative`)

export const phoneSchema = z.string().regex(/^[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{4,6}$/, 'Invalid phone number')

export const urlSchema = z.string().url('Invalid URL')

// Common form schemas
export const loginSchema = z.object({
  email: emailSchema,
  password: z.string().min(1, 'Password is required'),
  remember_me: z.boolean().optional(),
})

export const registerSchema = z.object({
  email: emailSchema,
  username: z.string().min(3, 'Username must be at least 3 characters').regex(/^[a-zA-Z0-9_.-]+$/, 'Username can only contain letters, numbers, _, . and -'),
  full_name: requiredString('Full name'),
  password: passwordSchema,
  confirm_password: z.string(),
  phone: phoneSchema.optional().or(z.literal('')),
  language: z.enum(['fr', 'ar', 'en']).default('fr'),
}).refine(data => data.password === data.confirm_password, {
  message: 'Passwords do not match',
  path: ['confirm_password'],
})

export const changePasswordSchema = z.object({
  current_password: z.string().min(1, 'Current password is required'),
  new_password: passwordSchema,
  confirm_password: z.string(),
}).refine(data => data.new_password === data.confirm_password, {
  message: 'Passwords do not match',
  path: ['confirm_password'],
})

export const productSchema = z.object({
  sku: requiredString('SKU').max(100),
  barcode: z.string().max(100).optional().nullable(),
  name_fr: requiredString('Name (French)').max(255),
  name_ar: requiredString('Name (Arabic)').max(255),
  name_en: requiredString('Name (English)').max(255),
  description_fr: z.string().optional().nullable(),
  description_ar: z.string().optional().nullable(),
  description_en: z.string().optional().nullable(),
  product_type: z.enum(['raw_material', 'finished_good', 'packaging', 'consumable', 'service']).default('finished_good'),
  category_id: z.string().uuid().optional().nullable(),
  base_unit_id: requiredString('Base unit'),
  purchase_unit_id: z.string().uuid().optional().nullable(),
  sales_unit_id: z.string().uuid().optional().nullable(),
  purchase_to_base_rate: z.number().positive().default(1),
  sales_to_base_rate: z.number().positive().default(1),
  standard_cost: z.number().min(0).default(0),
  standard_price: z.number().min(0).default(0),
  min_sale_price: z.number().min(0).default(0),
  tax_rate: z.number().min(0).max(100).default(0),
  tax_exempt: z.boolean().default(false),
  track_lots: z.boolean().default(true),
  track_expiry: z.boolean().default(true),
  min_stock_level: z.number().min(0).default(0),
  max_stock_level: z.number().min(0).optional().nullable(),
  reorder_point: z.number().min(0).default(0),
  reorder_qty: z.number().min(0).default(0),
  weight: z.number().min(0).optional().nullable(),
  volume: z.number().min(0).optional().nullable(),
  dimensions: z.string().max(100).optional().nullable(),
  image_url: z.string().url().optional().nullable(),
  expense_account_id: z.string().uuid().optional().nullable(),
  revenue_account_id: z.string().uuid().optional().nullable(),
  inventory_account_id: z.string().uuid().optional().nullable(),
  cogs_account_id: z.string().uuid().optional().nullable(),
})

export const categorySchema = z.object({
  code: requiredString('Code').max(50).regex(/^[A-Z0-9_]+$/, 'Code must be uppercase letters, numbers, and underscores'),
  name_fr: requiredString('Name (French)').max(150),
  name_ar: requiredString('Name (Arabic)').max(150),
  name_en: requiredString('Name (English)').max(150),
  description_fr: z.string().optional().nullable(),
  description_ar: z.string().optional().nullable(),
  description_en: z.string().optional().nullable(),
  parent_id: z.string().uuid().optional().nullable(),
  sort_order: z.number().int().min(0).default(0),
  icon: z.string().max(50).optional().nullable(),
  color: z.string().regex(/^#[0-9A-Fa-f]{6}$/).optional().nullable(),
})

export const unitSchema = z.object({
  code: requiredString('Code').max(20).regex(/^[A-Z0-9_]+$/, 'Code must be uppercase letters, numbers, and underscores'),
  name_fr: requiredString('Name (French)').max(100),
  name_ar: requiredString('Name (Arabic)').max(100),
  name_en: requiredString('Name (English)').max(100),
  symbol_fr: requiredString('Symbol (French)').max(20),
  symbol_ar: requiredString('Symbol (Arabic)').max(20),
  symbol_en: requiredString('Symbol (English)').max(20),
  is_base_unit: z.boolean().default(false),
  precision: z.number().int().min(0).max(6).default(3),
})

export const supplierSchema = z.object({
  code: requiredString('Code').max(50).regex(/^[A-Z0-9_-]+$/, 'Code must be uppercase letters, numbers, _, and -'),
  name_fr: requiredString('Name (French)').max(255),
  name_ar: requiredString('Name (Arabic)').max(255),
  name_en: requiredString('Name (English)').max(255),
  trade_name_fr: z.string().max(255).optional().nullable(),
  trade_name_ar: z.string().max(255).optional().nullable(),
  trade_name_en: z.string().max(255).optional().nullable(),
  supplier_type: z.enum(['manufacturer', 'distributor', 'importer', 'local_producer', 'service_provider']).default('distributor'),
  tax_id: z.string().max(50).optional().nullable(),
  vat_number: z.string().max(50).optional().nullable(),
  rc_number: z.string().max(50).optional().nullable(),
  email: emailSchema.optional().nullable(),
  phone: phoneSchema.optional().nullable(),
  mobile: phoneSchema.optional().nullable(),
  fax: phoneSchema.optional().nullable(),
  website: urlSchema.optional().nullable(),
  address_line1: z.string().max(255).optional().nullable(),
  address_line2: z.string().max(255).optional().nullable(),
  city: z.string().max(100).optional().nullable(),
  state_province: z.string().max(100).optional().nullable(),
  postal_code: z.string().max(20).optional().nullable(),
  country: requiredString('Country').max(100).default('Morocco'),
  bank_name: z.string().max(255).optional().nullable(),
  bank_account: z.string().max(100).optional().nullable(),
  iban: z.string().max(50).optional().nullable(),
  swift_bic: z.string().max(20).optional().nullable(),
  payment_terms: z.enum(['cash', 'net_15', 'net_30', 'net_45', 'net_60', 'net_90', 'advance_30', 'advance_50', 'letter_of_credit']).default('net_30'),
  credit_limit: z.number().min(0).default(0),
  currency: z.string().length(3).default('MAD'),
  discount_percent: z.number().min(0).max(100).default(0),
  contact_person: z.string().max(255).optional().nullable(),
  contact_email: emailSchema.optional().nullable(),
  contact_phone: phoneSchema.optional().nullable(),
  notes_fr: z.string().optional().nullable(),
  notes_ar: z.string().optional().nullable(),
  notes_en: z.string().optional().nullable(),
})

export const customerSchema = z.object({
  code: requiredString('Code').max(50).regex(/^[A-Z0-9_-]+$/, 'Code must be uppercase letters, numbers, _, and -'),
  name_fr: requiredString('Name (French)').max(255),
  name_ar: requiredString('Name (Arabic)').max(255),
  name_en: requiredString('Name (English)').max(255),
  trade_name_fr: z.string().max(255).optional().nullable(),
  trade_name_ar: z.string().max(255).optional().nullable(),
  trade_name_en: z.string().max(255).optional().nullable(),
  customer_type: z.enum(['retail', 'wholesale', 'horeca', 'corporate', 'online', 'export']).default('retail'),
  tax_id: z.string().max(50).optional().nullable(),
  vat_number: z.string().max(50).optional().nullable(),
  rc_number: z.string().max(50).optional().nullable(),
  email: emailSchema.optional().nullable(),
  phone: phoneSchema.optional().nullable(),
  mobile: phoneSchema.optional().nullable(),
  fax: phoneSchema.optional().nullable(),
  website: urlSchema.optional().nullable(),
  billing_address: z.string().optional().nullable(),
  billing_city: z.string().max(100).optional().nullable(),
  billing_state: z.string().max(100).optional().nullable(),
  billing_postal_code: z.string().max(20).optional().nullable(),
  billing_country: requiredString('Billing Country').max(100).default('Morocco'),
  shipping_address: z.string().optional().nullable(),
  shipping_city: z.string().max(100).optional().nullable(),
  shipping_state: z.string().max(100).optional().nullable(),
  shipping_postal_code: z.string().max(20).optional().nullable(),
  shipping_country: requiredString('Shipping Country').max(100).default('Morocco'),
  payment_terms: z.enum(['cash', 'net_15', 'net_30', 'net_45', 'net_60', 'net_90', 'prepaid', 'cod']).default('cash'),
  credit_limit: z.number().min(0).default(0),
  currency: z.string().length(3).default('MAD'),
  discount_percent: z.number().min(0).max(100).default(0),
  price_list_id: z.string().uuid().optional().nullable(),
  sales_rep_id: z.string().uuid().optional().nullable(),
  referral_source: z.string().max(100).optional().nullable(),
  notes_fr: z.string().optional().nullable(),
  notes_ar: z.string().optional().nullable(),
  notes_en: z.string().optional().nullable(),
  internal_notes: z.string().optional().nullable(),
})

// Validation helpers
export function validateEmail(email: string): boolean {
  return emailSchema.safeParse(email).success
}

export function validatePhone(phone: string): boolean {
  return phoneSchema.safeParse(phone).success
}

export function validateRequired(value: string): boolean {
  return value.trim().length > 0
}

export function validateMinLength(value: string, min: number): boolean {
  return value.length >= min
}

export function validateMaxLength(value: string, max: number): boolean {
  return value.length <= max
}

export function validateNumeric(value: string): boolean {
  return !isNaN(Number(value)) && isFinite(Number(value))
}

export function validatePositive(value: string): boolean {
  const num = Number(value)
  return !isNaN(num) && num > 0
}

export function validateRange(value: string, min: number, max: number): boolean {
  const num = Number(value)
  return !isNaN(num) && num >= min && num <= max
}