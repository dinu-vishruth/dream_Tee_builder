"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useCartStore } from "@/state/cart-store";
import { useAuthStore } from "@/state/auth-store";

const navItems = [
  { href: "/", label: "Home" },
  { href: "/shop", label: "Shop" },
  { href: "/builder", label: "Build your tee" },
  { href: "/dashboard", label: "Dashboard" }
];

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const itemCount = useCartStore((s) =>
    s.items.reduce((sum, item) => sum + item.quantity, 0)
  );
  const user = useAuthStore((s) => s.user);
  const isAuthenticated = useAuthStore((s) => s.isAuthenticated);
  const isAdmin = useAuthStore((s) => s.isAdmin());
  const logout = useAuthStore((s) => s.logout);

  const handleLogout = async () => {
    await logout();
    router.push("/login");
    router.refresh();
  };

  return (
    <header className="border-b border-slate-800 bg-slate-950/80 backdrop-blur">
      <nav className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between gap-6">
        <Link href="/" className="flex items-center gap-2">
          <div className="h-8 w-8 rounded-full bg-brand-500 flex items-center justify-center text-xs font-bold text-white">
            DT
          </div>
          <div className="flex flex-col leading-tight">
            <span className="text-sm font-semibold text-slate-50">
              Dream Tee
            </span>
            <span className="text-[10px] text-slate-400">
              Build your own t‑shirt
            </span>
          </div>
        </Link>

        <div className="flex items-center gap-6">
          <div className="hidden md:flex items-center gap-4 text-xs font-medium">
            {navItems.map((item) => {
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={
                    "px-3 py-1 rounded-full transition " +
                    (active
                      ? "bg-slate-900 text-slate-50 border border-slate-700"
                      : "text-slate-300 hover:bg-slate-900/60")
                  }
                >
                  {item.label}
                </Link>
              );
            })}
          </div>

          <div className="flex items-center gap-3">
            {isAuthenticated ? (
              <>
                {isAdmin && (
                  <Link
                    href="/admin"
                    className="rounded-full border border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-100 hover:bg-slate-900 transition"
                  >
                    Admin
                  </Link>
                )}
                <button
                  onClick={handleLogout}
                  className="rounded-full border border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-100 hover:bg-slate-900 transition"
                >
                  Logout
                </button>
              </>
            ) : (
              <Link
                href="/login"
                className="rounded-full border border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-100 hover:bg-slate-900 transition"
              >
                Login
              </Link>
            )}
            <Link
              href="/cart"
              className="relative rounded-full border border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-100 hover:bg-slate-900 transition"
            >
              Cart
              {itemCount > 0 && (
                <span className="absolute -top-2 -right-2 h-5 min-w-[20px] rounded-full bg-brand-500 text-[10px] font-bold text-white flex items-center justify-center px-1">
                  {itemCount}
                </span>
              )}
            </Link>
          </div>
        </div>
      </nav>
    </header>
  );
}


