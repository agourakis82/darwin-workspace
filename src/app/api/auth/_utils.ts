import { getServerEnv } from '@/lib/env.server'

type AuthRole = 'admin' | 'researcher' | 'guest'

export const AUTH_COOKIE = 'darwin_token'
export const USERNAME_COOKIE = 'agourakis_auth'

export interface AuthenticatedUser {
  id: string
  username: string
  name: string
  email: string
  role: AuthRole
  permissions: string[]
}

const DEFAULT_PERMISSIONS = ['research', 'chat', 'analytics', 'admin', 'all']

function getConfiguredPermissions(): string[] {
  const raw = process.env.DARWIN_ADMIN_PERMISSIONS
  if (!raw) {
    return DEFAULT_PERMISSIONS
  }
  const parsed = raw
    .split(',')
    .map((permission) => permission.trim())
    .filter(Boolean)
  return parsed.length > 0 ? parsed : DEFAULT_PERMISSIONS
}

export function buildUserProfile(username: string): AuthenticatedUser {
  const name =
    process.env.DARWIN_ADMIN_NAME?.trim() ||
    'Dr. Demetrios Chiuratto Agourakis'
  const email =
    process.env.DARWIN_ADMIN_EMAIL?.trim() ||
    'agourakis@medresearch.com'
  const role =
    (process.env.DARWIN_ADMIN_ROLE?.trim() as AuthRole | undefined) || 'admin'

  return {
    id: username,
    username,
    name,
    email,
    role,
    permissions: getConfiguredPermissions(),
  }
}

export function getBackendAuthUrl(path: string): string {
  const { API_BASE_URL } = getServerEnv()
  const base = API_BASE_URL.replace(/\/$/, '')
  const cleanPath = path.startsWith('/') ? path : `/${path}`
  // Ensure all auth calls hit versioned API prefix
  const withPrefix = cleanPath.startsWith('/api/v1') ? cleanPath : `/api/v1${cleanPath}`
  return `${base}${withPrefix}`
}

export function normalizeAuthorizationHeader(value?: string | null): string | null {
  if (!value) {
    return null
  }
  const normalized = value.replace(/^Bearer\s+/i, '').trim()
  return normalized.length > 0 ? normalized : null
}

export function decodeJwtSubject(token: string): string | null {
  try {
    const [, payload] = token.split('.')
    if (!payload) {
      return null
    }

    const json = JSON.parse(Buffer.from(payload, 'base64url').toString('utf-8'))
    const subject = json?.sub
    return typeof subject === 'string' ? subject : null
  } catch {
    return null
  }
}
