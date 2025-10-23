import { NextRequest, NextResponse } from 'next/server'

import {
  AUTH_COOKIE,
  buildUserProfile,
  decodeJwtSubject,
  getBackendAuthUrl,
  normalizeAuthorizationHeader,
} from '../_utils'

export async function GET(request: NextRequest) {
  try {
    const cookieToken = request.cookies.get(AUTH_COOKIE)?.value
    const headerToken = normalizeAuthorizationHeader(
      request.headers.get('authorization')
    )
    const token = headerToken || cookieToken

    if (!token) {
      return NextResponse.json(
        { detail: 'Token não fornecido' },
        { status: 401 }
      )
    }

    const verifyResponse = await fetch(getBackendAuthUrl('/auth/tokens'), {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    })

    if (!verifyResponse.ok) {
      return NextResponse.json(
        { detail: 'Sessão inválida ou expirada' },
        { status: 401 }
      )
    }

    const username = decodeJwtSubject(token) || 'admin'
    const user = buildUserProfile(username)

    return NextResponse.json({
      user,
      message: 'Usuário autenticado',
    })
  } catch (error) {
    console.error('Auth check error:', error)
    return NextResponse.json(
      { detail: 'Erro interno do servidor' },
      { status: 500 }
    )
  }
}
