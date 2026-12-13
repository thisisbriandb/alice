import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * Liste d'attente (NEXT_PUBLIC_WAITLIST=1) : connexion, tableau de bord,
 * onboarding et signature renvoient vers /liste-attente, même tapés à la
 * main ou ouverts depuis un ancien lien. L'API refuse aussi ces appels de
 * son côté (WAITLIST_MODE sur Railway).
 */
export function proxy(request: NextRequest) {
  if (process.env.NEXT_PUBLIC_WAITLIST !== "1") return NextResponse.next();
  return NextResponse.redirect(new URL("/liste-attente", request.url));
}

export const config = {
  matcher: [
    "/login/:path*",
    "/dashboard/:path*",
    "/onboarding/:path*",
    "/auth/:path*",
    "/signer/:path*",
  ],
};
