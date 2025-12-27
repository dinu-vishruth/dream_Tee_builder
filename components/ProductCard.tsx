"use client";

import { useCartStore } from "@/state/cart-store";
import { ColorOption, SizeId } from "@/data/catalog";

interface ProductCardProduct {
  id: string;
  name: string;
  description: string;
  price: number;
  imageUrl: string;
}

interface Props {
  product: ProductCardProduct;
  color: ColorOption;
  defaultSize: SizeId;
}

export function ProductCard({ product, color, defaultSize }: Props) {
  const addItem = useCartStore((s) => s.addItem);

  const handleAdd = () => {
    addItem({
      id: product.id,
      type: "ready",
      name: product.name,
      thumbnailColor: color.hex,
      size: defaultSize,
      quantity: 1,
      unitPrice: product.price
    });
  };

  return (
    <article className="glass rounded-2xl p-4 flex flex-col gap-3 overflow-hidden">
      <div className="aspect-[3/4] rounded-xl border border-slate-800 bg-slate-950 overflow-hidden">
        <img
          src={product.imageUrl}
          alt={product.name}
          className="h-full w-full object-cover"
        />
        <div className="pointer-events-none absolute inset-0 rounded-xl bg-gradient-to-t from-slate-950/40 via-transparent" />
      </div>
      <div className="flex-1 space-y-2">
        <div className="flex items-start justify-between gap-2">
          <h2 className="text-sm font-semibold text-slate-100">
            {product.name}
          </h2>
          <p className="text-sm font-semibold text-brand-300">
            ${product.price.toFixed(2)}
          </p>
        </div>
        <p className="text-xs text-slate-400 line-clamp-3">
          {product.description}
        </p>
      </div>
      <button
        onClick={handleAdd}
        className="mt-2 w-full rounded-full bg-slate-100 text-slate-950 text-xs font-semibold py-2 hover:bg-white transition"
      >
        Add to cart
      </button>
    </article>
  );
}


