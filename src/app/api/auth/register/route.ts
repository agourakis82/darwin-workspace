import { NextResponse } from 'next/server'

export async function POST() {
  return NextResponse.json(
    {
      success: false,
      detail: 'Registro de novos usuários não está disponível neste ambiente',
    },
    { status: 405 }
  )
}
