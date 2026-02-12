"use client";

import { useCartStore } from "@/state/cart-store";
import Link from "next/link";

export default function CartPage() {
  const items = useCartStore((s) => s.items);
  const clear = useCartStore((s) => s.clear);

  const subtotal = items.reduce(
    (sum, item) => sum + item.unitPrice * item.quantity,
    0
  );

  return (
    <div className="space-y-6">
      <header className="flex items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-50">Your cart</h1>
          <p className="text-sm text-slate-400">
            Simple mock checkout – connect this to your payment provider later.
          </p>
        </div>
        {items.length > 0 && (
          <button
            onClick={clear}
            className="text-xs text-slate-400 hover:text-slate-200"
          >
            Clear cart
          </button>
        )}
      </header>

      {items.length === 0 ? (
        <p className="text-sm text-slate-400">
          Your cart is empty. Add a ready-made tee or build your own first.
        </p>
      ) : (
        <>
          <ul className="space-y-3">
            {items.map((item) => (
              <li
                key={`${item.id}-${item.type}-${item.size}-${item.thumbnailColor}`}
                className="glass rounded-xl p-3 flex items-center gap-3"
              >
                <div
                  className="h-16 w-12 rounded-2xl border border-slate-800"
                  style={{ backgroundColor: item.thumbnailColor }}
                />
                <div className="flex-1">
                  <p className="text-sm text-slate-100">{item.name}</p>
                  <p className="text-xs text-slate-400">
                    {item.type === "custom" ? "Custom tee" : "Ready-made"} · Size{" "}
                    {item.size} · Qty {item.quantity}
                  </p>
                </div>
                <p className="text-sm font-semibold text-slate-50">
                  ${(item.unitPrice * item.quantity).toFixed(2)}
                </p>
              </li>
            ))}
          </ul>
          <div className="glass rounded-xl p-4 flex items-center justify-between">
            <div>
              <p className="text-xs text-slate-400">Subtotal</p>
              <p className="text-lg font-semibold text-slate-50">
                ${subtotal.toFixed(2)}
              </p>
            </div>
            <Link
              href="/checkout"
              className="block text-center rounded-full bg-brand-500 px-5 py-2 text-xs font-semibold text-white hover:bg-brand-400 transition"
            >
              Proceed to Checkout
            </Link>
          </div>
        </>
      )}
    </div>
  );
}


