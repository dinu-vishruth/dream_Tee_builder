"use client";

import { usePathname } from "next/navigation";
import { AuthGuard } from "./AuthGuard";

const publicRoutes = ["/login", "/signup"];

export function ConditionalAuthGuard({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const isPublicRoute = publicRoutes.includes(pathname);

  if (isPublicRoute) {
    return <>{children}</>;
  }

  return <AuthGuard>{children}</AuthGuard>;
}

