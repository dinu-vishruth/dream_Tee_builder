"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";

export type UserRole = "user" | "admin";

export interface User {
  id: string;
  email: string;
  name: string;
  role: UserRole;
}

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<{ success: boolean; error?: string }>;
  logout: () => Promise<void>;
  checkSession: () => Promise<void>;
  isAdmin: () => boolean;
}

// Demo credentials (in production, this would be handled by a backend)
const DEMO_USERS = [
  {
    email: "admin@dreamtee.com",
    password: "admin123",
    user: {
      id: "admin-1",
      email: "admin@dreamtee.com",
      name: "Admin User",
      role: "admin" as UserRole
    }
  },
  {
    email: "user@dreamtee.com",
    password: "user123",
    user: {
      id: "user-1",
      email: "user@dreamtee.com",
      name: "Regular User",
      role: "user" as UserRole
    }
  }
];

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: true,

      checkSession: async () => {
        set({ isLoading: true });
        try {
          const response = await fetch("/api/auth/session");
          const data = await response.json();

          if (data.authenticated && data.user) {
            set({
              user: data.user,
              isAuthenticated: true,
              isLoading: false
            });
          } else {
            set({
              user: null,
              isAuthenticated: false,
              isLoading: false
            });
          }
        } catch (error) {
          console.error("Session check error:", error);
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false
          });
        }
      },

      login: async (email: string, password: string) => {
        try {
          // Try API login
          const response = await fetch("/api/auth/login", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
          });

          const data = await response.json();

          if (response.ok && data.user) {
            set({
              user: data.user,
              isAuthenticated: true
            });
            return { success: true };
          }

          return {
            success: false,
            error: data.error || "Invalid email or password"
          };
        } catch (error) {
          return {
            success: false,
            error: "Failed to connect to server"
          };
        }
      },

      logout: async () => {
        try {
          await fetch("/api/auth/logout", { method: "POST" });
        } catch (error) {
          console.error("Logout error:", error);
        }
        set({
          user: null,
          isAuthenticated: false
        });
      },

      isAdmin: () => {
        const { user } = get();
        return user?.role === "admin";
      }
    }),
    {
      name: "auth-storage"
    }
  )
);

