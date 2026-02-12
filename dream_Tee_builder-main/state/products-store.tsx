"use client";

import { create } from "zustand";
import { persist } from "zustand/middleware";
import { Product, MaterialId, StyleId, ColorId } from "@/data/catalog";

// Extended Product interface for admin (simplified for easier management)
export interface AdminProduct {
  id: string;
  name: string;
  description: string;
  price: number;
  imageUrl: string;
  availableColors: ColorId[];
  availableSizes: string[];
  materialId?: MaterialId;
  styleId?: StyleId;
  baseColorId?: ColorId;
  tags?: string[];
}

interface ProductsState {
  products: AdminProduct[];
  initializeProducts: (products: AdminProduct[]) => void;
  addProduct: (product: AdminProduct) => void;
  updateProduct: (id: string, updates: Partial<AdminProduct>) => void;
  deleteProduct: (id: string) => void;
  getProduct: (id: string) => AdminProduct | undefined;
}

export const useProductsStore = create<ProductsState>()(
  persist(
    (set, get) => ({
      products: [],

      initializeProducts: (products: AdminProduct[]) => {
        // Only initialize if products array is empty
        if (get().products.length === 0) {
          set({ products });
        }
      },

      addProduct: (product: AdminProduct) => {
        set((state) => ({
          products: [...state.products, product]
        }));
      },

      updateProduct: (id: string, updates: Partial<AdminProduct>) => {
        set((state) => ({
          products: state.products.map((p) =>
            p.id === id ? { ...p, ...updates } : p
          )
        }));
      },

      deleteProduct: (id: string) => {
        set((state) => ({
          products: state.products.filter((p) => p.id !== id)
        }));
      },

      getProduct: (id: string) => {
        return get().products.find((p) => p.id === id);
      }
    }),
    {
      name: "products-storage"
    }
  )
);
