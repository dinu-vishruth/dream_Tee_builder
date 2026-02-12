"use client";

const mockOrders = [
  {
    id: "ORD-1001",
    status: "Printing",
    total: 54,
    itemSummary: "Custom Dream Tee · 2 pcs",
    eta: "3–4 days"
  },
  {
    id: "ORD-0994",
    status: "Delivered",
    total: 32,
    itemSummary: "Oversized Dream Tee · 1 pc",
    eta: "Delivered"
  }
];

const mockDesigns = [
  {
    id: "DES-1",
    name: "Launch Day Tee",
    meta: "Organic · Oversized · Midnight Navy"
  },
  {
    id: "DES-2",
    name: "Founders Club",
    meta: "Heavyweight · Regular · Night Black"
  }
];

export default function DashboardPage() {
  return (
    <div className="space-y-8">
      <header className="space-y-2">
        <h1 className="text-2xl font-semibold text-slate-50">Your dashboard</h1>
        <p className="text-sm text-slate-400 max-w-xl">
          A simple view of orders and saved designs. In production, connect this to
          real user accounts and your backend.
        </p>
      </header>

      <section className="grid md:grid-cols-[minmax(0,1.5fr)_minmax(0,1.5fr)] gap-6">
        <div className="glass rounded-2xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-xs font-semibold text-slate-100">Recent orders</p>
            <p className="text-[11px] text-slate-500">
              Mock data – replace with real orders.
            </p>
          </div>
          <ul className="space-y-3 text-xs">
            {mockOrders.map((order) => (
              <li
                key={order.id}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950 px-3 py-2"
              >
                <div>
                  <p className="font-semibold text-slate-100">{order.itemSummary}</p>
                  <p className="text-slate-500">
                    {order.id} · ETA: {order.eta}
                  </p>
                </div>
                <div className="text-right">
                  <p className="font-semibold text-slate-100">
                    ${order.total.toFixed(2)}
                  </p>
                  <p className="text-[11px] text-brand-200">{order.status}</p>
                </div>
              </li>
            ))}
          </ul>
        </div>

        <div className="glass rounded-2xl p-4 space-y-3">
          <div className="flex items-center justify-between">
            <p className="text-xs font-semibold text-slate-100">Saved designs</p>
            <p className="text-[11px] text-slate-500">
              Show the tees they&apos;ve built and can reorder.
            </p>
          </div>
          <ul className="space-y-3 text-xs">
            {mockDesigns.map((d) => (
              <li
                key={d.id}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950 px-3 py-2"
              >
                <div>
                  <p className="font-semibold text-slate-100">{d.name}</p>
                  <p className="text-slate-500">{d.meta}</p>
                </div>
                <button className="rounded-full border border-slate-700 px-3 py-1 text-[11px] text-slate-100 hover:bg-slate-900">
                  Reorder
                </button>
              </li>
            ))}
          </ul>
        </div>
      </section>
    </div>
  );
}


