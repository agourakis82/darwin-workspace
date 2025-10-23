import { cookies } from 'next/headers'
import { NextResponse } from 'next/server'

import {
  AUTH_COOKIE,
  USERNAME_COOKIE,
  decodeJwtSubject,
  getBackendAuthUrl,
  normalizeAuthorizationHeader,
} from '../_utils'

export async function GET(request: Request) {
  const cookieStore = cookies()
  const tokenFromCookie = cookieStore.get(AUTH_COOKIE)?.value
  const headerToken = normalizeAuthorizationHeader(
    request.headers.get('authorization')
  )
  const token = headerToken || tokenFromCookie

  if (!token) {
    return NextResponse.json({ authenticated: false }, { status: 401 })
  }

  try {
    const verifyResponse = await fetch(getBackendAuthUrl('/auth/tokens'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    if (!verifyResponse.ok) {
      return NextResponse.json({ authenticated: false }, { status: 401 })
    }

    const username = decodeJwtSubject(token) || 'admin'

    // Persist friendly username cookie for badge rendering
    const response = NextResponse.json({
      authenticated: true,
      username,
    })

    response.cookies.set({
      name: USERNAME_COOKIE,
      value: username,
      httpOnly: false,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      path: '/',
      maxAge: 60 * 60 * 24,
    })

    return response
  } catch (error) {
    console.error('Session validation error:', error)
    return NextResponse.json({ authenticated: false }, { status: 500 })
  }
}
