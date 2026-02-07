import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

// Routes that require authentication (reserved for future cookie-based auth)
// const protectedRoutes = ["/dashboard"];

// Routes that should redirect to dashboard if already authenticated (reserved for future)
// const authRoutes = ["/login", "/register"];

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Check for auth token in cookies (for SSR) or rely on client-side check
  // Since we're using localStorage, we'll handle auth redirects on the client side
  // This middleware primarily handles route protection at the edge

  // For now, we'll allow all requests and handle auth state on the client
  // This is because localStorage is not accessible in middleware

  // However, we can still do some basic routing logic
  if (pathname === "/") {
    // Redirect root to login page
    return NextResponse.redirect(new URL("/login", request.url));
  }

  return NextResponse.next();
}

export const config = {
  matcher: [
    /*
     * Match all request paths except for the ones starting with:
     * - api (API routes)
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     */
    "/((?!api|_next/static|_next/image|favicon.ico).*)",
  ],
};
