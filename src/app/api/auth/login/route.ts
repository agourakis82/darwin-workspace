import { NextResponse } from 'next/server'

import {
  AUTH_COOKIE,
  USERNAME_COOKIE,
  buildUserProfile,
  getBackendAuthUrl,
} from '../_utils'

interface Credentials {
  username?: string
  email?: string
  password?: string
}

export async function POST(request: Request) {
  try {
    const body = (await request.json()) as Credentials
    const identifier = (body.username || body.email || '').trim()
    const password = body.password?.trim()

    if (!identifier || !password) {
      return NextResponse.json(
        {
          success: false,
          detail: 'Informe usuário e senha',
        },
        { status: 400 }
      )
    }

    const backendResponse = await fetch(getBackendAuthUrl('/auth/login'), {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        username: identifier,
        password,
      }),
    })

    const payload = await backendResponse.json().catch(() => ({}))

    if (!backendResponse.ok) {
      const detail = payload?.detail || 'Credenciais inválidas'
      return NextResponse.json(
        {
          success: false,
          detail,
        },
        { status: backendResponse.status }
      )
    }

    const accessToken: string | undefined = payload?.access_token
    const tokenType: string | undefined = payload?.token_type

    if (!accessToken) {
      return NextResponse.json(
        {
          success: false,
          detail: 'Token não recebido do servidor DARWIN',
        },
        { status: 502 }
      )
    }

    const user = buildUserProfile(identifier)

    const response = NextResponse.json({
      success: true,
      access_token: accessToken,
      token_type: tokenType ?? 'bearer',
      user,
      message: 'Login realizado com sucesso',
    })

    const maxAgeSeconds = 60 * 60 * 24 // 24 horas

    response.cookies.set({
      name: AUTH_COOKIE,
      value: accessToken,
      httpOnly: true,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      path: '/',
      maxAge: maxAgeSeconds,
    })

    response.cookies.set({
      name: USERNAME_COOKIE,
      value: user.username,
      httpOnly: false,
      secure: process.env.NODE_ENV === 'production',
      sameSite: 'lax',
      path: '/',
      maxAge: maxAgeSeconds,
    })

    return response
  } catch (error) {
    console.error('Login error:', error)
    return NextResponse.json(
      {
        success: false,
        detail: 'Erro interno do servidor',
      },
      { status: 500 }
    )
  }
}
