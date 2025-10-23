import { NextResponse } from "next/server"
import type { NextRequest } from "next/server"
import { jwtVerify } from "jose"

const PUBLIC_PATHS = ["/login", "/api/auth/login", "/api/auth/logout", "/api/auth/session"]
const SECRET_KEY = process.env.AUTH_SECRET_KEY || "your-secret-key-change-in-production"

export async function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl

  // Development: Bypass auth if NEXT_PUBLIC_DISABLE_AUTH is true
  const disableAuth = process.env.NEXT_PUBLIC_DISABLE_AUTH === "true"
  if (disableAuth) {
    return NextResponse.next()
  }

  const isLoginPage = pathname === "/login"
  const isPublicPath = PUBLIC_PATHS.some((path) => pathname.startsWith(path))
  const isStaticAsset =
    pathname.startsWith("/_next") ||
    pathname.startsWith("/assets") ||
    pathname.endsWith(".ico") ||
    pathname.endsWith(".png") ||
    pathname.endsWith(".jpg") ||
    pathname.endsWith(".svg") ||
    pathname.endsWith(".json") ||
    pathname.startsWith("/manifest")

  if (isStaticAsset || isPublicPath) {
    return NextResponse.next()
  }

  // Check for token in Authorization header or cookie
  const authHeader = request.headers.get("Authorization")
  const tokenCookie = request.cookies.get("darwin_token")
  
  let token = null
  if (authHeader && authHeader.startsWith("Bearer ")) {
    token = authHeader.substring(7)
  } else if (tokenCookie) {
    token = tokenCookie.value
  }

  // Accept JWT tokens from backend or mock tokens for demo
  const hasValidToken = token && (token.includes("mock_token") || token.startsWith("eyJ") || token.length > 10)

  if (isLoginPage) {
    if (hasValidToken) {
      const redirectUrl = request.nextUrl.searchParams.get("from") ?? "/"
      return NextResponse.redirect(new URL(redirectUrl, request.url))
    }
    return NextResponse.next()
  }

  if (!hasValidToken) {
    const loginUrl = new URL("/login", request.url)
    loginUrl.searchParams.set("from", pathname)
    return NextResponse.redirect(loginUrl)
  }

  return NextResponse.next()
}

export const config = {
  matcher: ["/((?!_next|assets|favicon.ico).*)"],
}
