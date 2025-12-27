"use client";

import { useEffect, useState } from "react";
import { COLORS, SIZES, READY_PRODUCTS } from "@/data/catalog";
import { ProductCard } from "@/components/ProductCard";

interface Product {
  id: string;
  name: string;
  description: string | null;
  price: number;
  imageUrl: string | null;
}

export default function ShopPage() {
  const [products, setProducts] = useState<Product[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await fetch("/api/products");
      const data = await response.json();
      if (data.products && data.products.length > 0) {
        setProducts(data.products);
      } else {
        // Fallback to catalog if no DB products
        setProducts(READY_PRODUCTS.map(p => ({
          id: p.id,
          name: p.name,
          description: p.description,
          price: p.price,
          imageUrl: p.imageUrl
        })));
      }
    } catch (error) {
      console.error("Failed to fetch products:", error);
      // Fallback to catalog on error
      setProducts(READY_PRODUCTS.map(p => ({
        id: p.id,
        name: p.name,
        description: p.description,
        price: p.price,
        imageUrl: p.imageUrl
      })));
    } finally {
      setLoading(false);
    }
  };

  const displayProducts = products;

  return (
    <div className="space-y-8">
      <header className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-slate-50">Shop tees</h1>
          <p className="text-sm text-slate-400 max-w-xl">
            Ready-made designs for when you want something beautiful, fast. You
            can still tweak colors and size in the cart.
          </p>
        </div>
      </header>

      {loading ? (
        <div className="text-center text-slate-400 py-12">Loading products...</div>
      ) : displayProducts.length === 0 ? (
        <div className="text-center text-slate-400 py-12">
          No products available. Check back soon!
        </div>
      ) : (
        <section className="grid gap-6 md:grid-cols-3">
          {displayProducts.map((product) => {
            const color = COLORS.find((c) => c.id === "black") || COLORS[0];
            return (
              <ProductCard
                key={product.id}
                product={{
                  id: product.id,
                  name: product.name,
                  description: product.description || "",
                  price: product.price,
                  imageUrl: product.imageUrl || ""
                }}
                color={color}
                defaultSize={SIZES[2]}
              />
            );
          })}
        </section>
      )}
    </div>
  );
}
