"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/state/auth-store";
import Link from "next/link";
import { Package, Users, Settings, LogOut, Plus } from "lucide-react";

export default function AdminDashboard() {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const isAdmin = useAuthStore((s) => s.isAdmin);
  const logout = useAuthStore((s) => s.logout);

  useEffect(() => {
    if (!user || !isAdmin()) {
      router.push("/login");
    }
  }, [user, isAdmin, router]);

  const handleLogout = () => {
    logout();
    router.push("/");
  };

  if (!user || !isAdmin()) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-slate-50">Admin Dashboard</h1>
            <p className="text-sm text-slate-400 mt-1">
              Manage your Dream Tee store
            </p>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-slate-300">{user.name}</span>
            <button
              onClick={handleLogout}
              className="flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-300 hover:bg-slate-900 transition"
            >
              <LogOut size={16} />
              Logout
            </button>
          </div>
        </div>

        {/* Quick Stats */}
        <div className="grid md:grid-cols-3 gap-4">
          <div className="glass rounded-2xl p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-400">Total Products</p>
                <p className="text-2xl font-bold text-slate-50 mt-1">-</p>
              </div>
              <Package className="text-brand-400" size={32} />
            </div>
          </div>
          <div className="glass rounded-2xl p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-400">Total Users</p>
                <p className="text-2xl font-bold text-slate-50 mt-1">-</p>
              </div>
              <Users className="text-brand-400" size={32} />
            </div>
          </div>
          <div className="glass rounded-2xl p-6">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-400">Settings</p>
                <p className="text-2xl font-bold text-slate-50 mt-1">-</p>
              </div>
              <Settings className="text-brand-400" size={32} />
            </div>
          </div>
        </div>

        {/* Navigation Cards */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Link
            href="/admin/products"
            className="glass rounded-2xl p-6 hover:bg-slate-900/50 transition group"
          >
            <div className="flex items-center gap-4">
              <div className="rounded-xl bg-brand-500/20 p-3 group-hover:bg-brand-500/30 transition">
                <Package className="text-brand-400" size={24} />
              </div>
              <div>
                <h3 className="font-semibold text-slate-100">Manage Products</h3>
                <p className="text-xs text-slate-400 mt-1">
                  Add, edit, or remove products
                </p>
              </div>
            </div>
          </Link>

          <Link
            href="/admin/orders"
            className="glass rounded-2xl p-6 hover:bg-slate-900/50 transition group"
          >
            <div className="flex items-center gap-4">
              <div className="rounded-xl bg-brand-500/20 p-3 group-hover:bg-brand-500/30 transition">
                <Package className="text-brand-400" size={24} />
              </div>
              <div>
                <h3 className="font-semibold text-slate-100">View Orders</h3>
                <p className="text-xs text-slate-400 mt-1">
                  Track and manage orders
                </p>
              </div>
            </div>
          </Link>

          <Link
            href="/"
            className="glass rounded-2xl p-6 hover:bg-slate-900/50 transition group"
          >
            <div className="flex items-center gap-4">
              <div className="rounded-xl bg-brand-500/20 p-3 group-hover:bg-brand-500/30 transition">
                <Settings className="text-brand-400" size={24} />
              </div>
              <div>
                <h3 className="font-semibold text-slate-100">View Store</h3>
                <p className="text-xs text-slate-400 mt-1">
                  See your storefront
                </p>
              </div>
            </div>
          </Link>
        </div>
      </div>
    </div>
  );
}

