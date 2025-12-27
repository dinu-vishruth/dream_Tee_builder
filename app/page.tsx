import Link from "next/link";

export default function HomePage() {
  return (
    <div className="space-y-12">
      <section className="flex flex-col md:flex-row items-center gap-10">
        <div className="flex-1 space-y-6">
          <p className="inline-flex items-center rounded-full border border-slate-700 bg-slate-900/60 px-3 py-1 text-xs font-medium text-slate-300">
            Build · Wear · Own
          </p>
          <h1 className="text-4xl md:text-5xl font-semibold tracking-tight">
            <span className="text-slate-50">You don&apos;t just buy a tee.</span>{" "}
            <span className="text-brand-400">You build it.</span>
          </h1>
          <p className="text-slate-300 max-w-xl">
            Dream Tee lets your customers choose material, color, style, and design
            so every t-shirt feels truly theirs — or shop curated bestsellers in a
            few clicks.
          </p>
          <div className="flex flex-wrap gap-4">
            <Link
              href="/builder"
              className="rounded-full bg-brand-500 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-brand-500/30 hover:bg-brand-400 transition"
            >
              Start building your tee
            </Link>
            <Link
              href="/shop"
              className="rounded-full border border-slate-700 px-6 py-3 text-sm font-semibold text-slate-100 hover:bg-slate-900 transition"
            >
              Shop ready-made tees
            </Link>
          </div>
          <div className="flex gap-6 text-xs text-slate-400">
            <div>
              <p className="font-semibold text-slate-200">Full control</p>
              <p>Material, style, color, print — all yours.</p>
            </div>
            <div>
              <p className="font-semibold text-slate-200">Startup ready</p>
              <p>Acts as both builder and e‑commerce store.</p>
            </div>
          </div>
        </div>
        <div className="flex-1 flex justify-center">
          <div className="relative glass rounded-3xl p-6 w-full max-w-sm">
            <div className="absolute -top-4 -right-4 rounded-full bg-brand-500 text-xs px-3 py-1 text-white shadow-lg">
              Live preview
            </div>
            <div className="aspect-[3/4] w-full rounded-2xl bg-gradient-to-b from-slate-800 to-slate-900 flex items-center justify-center">
              <div className="h-60 w-44 rounded-3xl bg-slate-950 border border-slate-800 relative">
                <div className="absolute inset-x-6 top-8 h-6 rounded-full bg-slate-900" />
                <div className="absolute inset-x-10 top-16 h-24 rounded-xl bg-brand-500/80 flex items-center justify-center text-xs font-semibold text-white text-center px-2">
                  Your dream design here
                </div>
              </div>
            </div>
            <div className="mt-4 space-y-2 text-xs text-slate-300">
              <p className="font-semibold text-slate-100">Builder preview</p>
              <p>Change fabric, fit, color, and artwork — price updates instantly.</p>
            </div>
          </div>
        </div>
      </section>

      <section className="grid md:grid-cols-3 gap-6">
        <div className="glass rounded-2xl p-5">
          <p className="text-sm font-semibold text-slate-100 mb-2">
            1. Pick material & style
          </p>
          <p className="text-xs text-slate-400">
            From everyday cotton to premium organic and oversized fits — you control
            comfort and vibe.
          </p>
        </div>
        <div className="glass rounded-2xl p-5">
          <p className="text-sm font-semibold text-slate-100 mb-2">
            2. Color & design it
          </p>
          <p className="text-xs text-slate-400">
            Choose your color, upload art, add text, or pick from curated graphics.
          </p>
        </div>
        <div className="glass rounded-2xl p-5">
          <p className="text-sm font-semibold text-slate-100 mb-2">
            3. Checkout & track
          </p>
          <p className="text-xs text-slate-400">
            Add to cart, place the order, and track everything from your dashboard.
          </p>
        </div>
      </section>
    </div>
  );
}


