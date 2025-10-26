export type JwtClaims = { sub?: string; name?: string; email?: string; [k: string]: any }

export function getToken(): string | null {
  return typeof window !== 'undefined' ? localStorage.getItem('token') : null
}

export function decodeJwt(token: string | null): JwtClaims | null {
  if (!token) return null
  const parts = token.split('.')
  if (parts.length < 2) return null
  try {
    const payload = JSON.parse(atob(parts[1].replace(/-/g, '+').replace(/_/g, '/')))
    return payload
  } catch {
    return null
  }
}

export function getLoggedInDisplayName(): string | null {
  const claims = decodeJwt(getToken())
  if (!claims) return null
  return claims.name || claims.email || claims.sub || null
}
