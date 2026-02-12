"use client";

import { useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { useCartStore } from "@/state/cart-store";
import { useAuthStore } from "@/state/auth-store";
import Link from "next/link";

type PaymentMethod = "CASH_ON_DELIVERY" | "ONLINE_PAYMENT";

export default function CheckoutPage() {
  const router = useRouter();
  const items = useCartStore((s) => s.items);
  const clear = useCartStore((s) => s.clear);
  const user = useAuthStore((s) => s.user);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Shipping form state
  const [shippingName, setShippingName] = useState("");
  const [shippingEmail, setShippingEmail] = useState("");
  const [shippingPhone, setShippingPhone] = useState("");
  const [shippingAddress, setShippingAddress] = useState("");
  const [shippingCity, setShippingCity] = useState("");
  const [shippingState, setShippingState] = useState("");
  const [shippingZip, setShippingZip] = useState("");
  const [shippingCountry, setShippingCountry] = useState("US");
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("CASH_ON_DELIVERY");

  useEffect(() => {
    // Pre-fill with user data if available
    if (user) {
      setShippingName(user.name || "");
      setShippingEmail(user.email || "");
    }
  }, [user]);

  useEffect(() => {
    // Redirect to cart if empty
    if (items.length === 0) {
      router.push("/cart");
    }
  }, [items.length, router]);

  const subtotal = items.reduce(
    (sum, item) => sum + item.unitPrice * item.quantity,
    0
  );

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);

    try {
      // Prepare order items - just send the cart items, API will handle product lookup
      const orderItems = items.map((item) => ({
        name: item.name,
        quantity: item.quantity,
        unitPrice: item.unitPrice,
        size: item.size || null,
        color: item.thumbnailColor || null,
        productName: item.type === "ready" ? item.name : null,
        isCustom: item.type === "custom"
      }));

      // Create order
      const response = await fetch("/api/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          items: orderItems,
          shippingName,
          shippingEmail,
          shippingPhone,
          shippingAddress,
          shippingCity,
          shippingState,
          shippingZip,
          shippingCountry,
          paymentMethod
        })
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.error || "Failed to place order");
        setLoading(false);
        return;
      }

      // Clear cart
      clear();

      // Redirect to order confirmation
      router.push(`/dashboard?order=${data.order.id}`);
    } catch (err) {
      setError("Something went wrong. Please try again.");
      setLoading(false);
    }
  };

  if (items.length === 0) {
    return null; // Will redirect
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <header>
        <h1 className="text-2xl font-semibold text-slate-50">Checkout</h1>
        <p className="text-sm text-slate-400">Complete your order</p>
      </header>

      {error && (
        <div className="rounded-lg border border-red-800 bg-red-950/20 px-4 py-3 text-sm text-red-300">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="grid md:grid-cols-2 gap-6">
        {/* Left Column - Shipping & Payment */}
        <div className="space-y-6">
          {/* Shipping Information */}
          <div className="glass rounded-xl p-5 space-y-4">
            <h2 className="text-lg font-semibold text-slate-50">
              Shipping Information
            </h2>

            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Full Name *
                </label>
                <input
                  type="text"
                  value={shippingName}
                  onChange={(e) => setShippingName(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Email *
                </label>
                <input
                  type="email"
                  value={shippingEmail}
                  onChange={(e) => setShippingEmail(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Phone
                </label>
                <input
                  type="tel"
                  value={shippingPhone}
                  onChange={(e) => setShippingPhone(e.target.value)}
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Address *
                </label>
                <input
                  type="text"
                  value={shippingAddress}
                  onChange={(e) => setShippingAddress(e.target.value)}
                  required
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-sm font-medium text-slate-200 mb-1">
                    City *
                  </label>
                  <input
                    type="text"
                    value={shippingCity}
                    onChange={(e) => setShippingCity(e.target.value)}
                    required
                    className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-slate-200 mb-1">
                    ZIP Code *
                  </label>
                  <input
                    type="text"
                    value={shippingZip}
                    onChange={(e) => setShippingZip(e.target.value)}
                    required
                    className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  State
                </label>
                <input
                  type="text"
                  value={shippingState}
                  onChange={(e) => setShippingState(e.target.value)}
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-200 mb-1">
                  Country
                </label>
                <input
                  type="text"
                  value={shippingCountry}
                  onChange={(e) => setShippingCountry(e.target.value)}
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-100 outline-none focus:border-brand-400 transition"
                />
              </div>
            </div>
          </div>

          {/* Payment Method */}
          <div className="glass rounded-xl p-5 space-y-4">
            <h2 className="text-lg font-semibold text-slate-50">
              Payment Method
            </h2>

            <div className="space-y-3">
              <label className="flex items-center gap-3 p-4 rounded-lg border cursor-pointer transition hover:bg-slate-900/50"
                style={{
                  borderColor: paymentMethod === "CASH_ON_DELIVERY" ? "rgb(34, 197, 94)" : "rgb(30, 41, 59)",
                  backgroundColor: paymentMethod === "CASH_ON_DELIVERY" ? "rgba(15, 23, 42, 0.5)" : "transparent"
                }}
              >
                <input
                  type="radio"
                  name="paymentMethod"
                  value="CASH_ON_DELIVERY"
                  checked={paymentMethod === "CASH_ON_DELIVERY"}
                  onChange={(e) => setPaymentMethod(e.target.value as PaymentMethod)}
                  className="w-4 h-4 text-brand-500"
                />
                <div className="flex-1">
                  <div className="font-semibold text-slate-50">Cash on Delivery</div>
                  <div className="text-xs text-slate-400">Pay when you receive your order</div>
                </div>
              </label>

              <label className="flex items-center gap-3 p-4 rounded-lg border cursor-pointer transition hover:bg-slate-900/50"
                style={{
                  borderColor: paymentMethod === "ONLINE_PAYMENT" ? "rgb(34, 197, 94)" : "rgb(30, 41, 59)",
                  backgroundColor: paymentMethod === "ONLINE_PAYMENT" ? "rgba(15, 23, 42, 0.5)" : "transparent"
                }}
              >
                <input
                  type="radio"
                  name="paymentMethod"
                  value="ONLINE_PAYMENT"
                  checked={paymentMethod === "ONLINE_PAYMENT"}
                  onChange={(e) => setPaymentMethod(e.target.value as PaymentMethod)}
                  className="w-4 h-4 text-brand-500"
                />
                <div className="flex-1">
                  <div className="font-semibold text-slate-50">Pay Online</div>
                  <div className="text-xs text-slate-400">Pay securely with card or digital wallet</div>
                </div>
              </label>
            </div>

            {paymentMethod === "ONLINE_PAYMENT" && (
              <div className="mt-4 p-4 rounded-lg border border-slate-800 bg-slate-950/50">
                <p className="text-xs text-slate-400">
                  Note: Online payment integration will be implemented here. For now, this is a demo.
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Right Column - Order Summary */}
        <div className="space-y-6">
          <div className="glass rounded-xl p-5 space-y-4 sticky top-4">
            <h2 className="text-lg font-semibold text-slate-50">Order Summary</h2>

            <div className="space-y-3">
              {items.map((item) => (
                <div
                  key={`${item.id}-${item.type}-${item.size}-${item.thumbnailColor}`}
                  className="flex items-center gap-3 pb-3 border-b border-slate-800"
                >
                  <div
                    className="h-12 w-8 rounded border border-slate-800"
                    style={{ backgroundColor: item.thumbnailColor }}
                  />
                  <div className="flex-1">
                    <p className="text-sm text-slate-100">{item.name}</p>
                    <p className="text-xs text-slate-400">
                      Size {item.size} · Qty {item.quantity}
                    </p>
                  </div>
                  <p className="text-sm font-semibold text-slate-50">
                    ${(item.unitPrice * item.quantity).toFixed(2)}
                  </p>
                </div>
              ))}
            </div>

            <div className="pt-4 border-t border-slate-800 space-y-2">
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-400">Subtotal</span>
                <span className="text-slate-50">${subtotal.toFixed(2)}</span>
              </div>
              <div className="flex items-center justify-between text-sm">
                <span className="text-slate-400">Shipping</span>
                <span className="text-slate-50">Free</span>
              </div>
              <div className="flex items-center justify-between pt-2 border-t border-slate-800">
                <span className="font-semibold text-slate-50">Total</span>
                <span className="text-lg font-bold text-slate-50">
                  ${subtotal.toFixed(2)}
                </span>
              </div>
            </div>

            <button
              type="submit"
              disabled={loading}
              className="w-full rounded-full bg-brand-500 py-3 text-sm font-semibold text-white hover:bg-brand-400 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading
                ? "Processing..."
                : paymentMethod === "CASH_ON_DELIVERY"
                ? "Place Order (Cash on Delivery)"
                : "Pay & Place Order"}
            </button>

            <Link
              href="/cart"
              className="block text-center text-xs text-slate-400 hover:text-slate-200 transition"
            >
              ← Back to cart
            </Link>
          </div>
        </div>
      </form>
    </div>
  );
}

