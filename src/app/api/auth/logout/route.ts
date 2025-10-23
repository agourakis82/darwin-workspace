import { cookies } from 'next/headers'
import { NextResponse } from 'next/server'

import {
  AUTH_COOKIE,
  USERNAME_COOKIE,
  getBackendAuthUrl,
  normalizeAuthorizationHeader,
} from '../_utils'

export async function POST(request: Request) {
  try {
    const cookieStore = cookies()
    const tokenFromCookie = cookieStore.get(AUTH_COOKIE)?.value
    const tokenFromHeader = normalizeAuthorizationHeader(
      request.headers.get('authorization')
    )
    const token = tokenFromHeader || tokenFromCookie

    if (token) {
      try {
        await fetch(getBackendAuthUrl('/auth/logout'), {
          method: 'POST',
          headers: {
            Authorization: `Bearer ${token}`,
          },
        })
      } catch (error) {
        console.warn('Failed to call DARWIN logout endpoint:', error)
      }
    }

    const response = NextResponse.json({
      success: true,
      message: 'Logout realizado com sucesso',
    })

    const expired = new Date(0)

    response.cookies.set({
      name: USERNAME_COOKIE,
      value: '',
      path: '/',
      expires: expired,
    })

    response.cookies.set({
      name: AUTH_COOKIE,
      value: '',
      path: '/',
      expires: expired,
      httpOnly: true,
    })

    return response
  } catch (error) {
    console.error('Logout error:', error)
    return NextResponse.json(
      {
        success: false,
        detail: 'Erro interno do servidor',
      },
      { status: 500 }
    )
  }
}
