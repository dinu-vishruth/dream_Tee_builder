import "./globals.css";
import type { ReactNode } from "react";
import { Inter } from "next/font/google";
import { Navbar } from "@/components/Navbar";
import { ClientProviders } from "@/components/ClientProviders";
import { ConditionalAuthGuard } from "@/components/ConditionalAuthGuard";

const inter = Inter({ subsets: ["latin"] });

export const metadata = {
  title: "Dream Tee Builder",
  description: "Build your dream t-shirt or shop our bestsellers."
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body className={inter.className}>
        <ClientProviders>
          <ConditionalAuthGuard>
            <div className="min-h-screen flex flex-col">
              <Navbar />
              <main className="flex-1 max-w-6xl mx-auto w-full px-4 py-8">
                {children}
              </main>
              <footer className="border-t border-slate-800 py-4 text-center text-sm text-slate-400">
                © {new Date().getFullYear()} Dream Tee. Build what you wear.
              </footer>
            </div>
          </ConditionalAuthGuard>
        </ClientProviders>
      </body>
    </html>
  );
}

