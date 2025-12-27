"use client";

import { ReactNode, createContext, useContext } from "react";
import { create } from "zustand";

export type CartItemType = "ready" | "custom";

export interface CartItem {
  id: string;
  type: CartItemType;
  name: string;
  thumbnailColor: string;
  size: string;
  quantity: number;
  unitPrice: number;
}

interface CartState {
  items: CartItem[];
  addItem: (item: CartItem) => void;
  clear: () => void;
}

export const useCartStore = create<CartState>((set) => ({
  items: [],
  addItem: (item) =>
    set((state) => {
      const existingIndex = state.items.findIndex(
        (i) =>
          i.id === item.id &&
          i.type === item.type &&
          i.size === item.size &&
          i.thumbnailColor === item.thumbnailColor
      );
      if (existingIndex >= 0) {
        const copy = [...state.items];
        copy[existingIndex] = {
          ...copy[existingIndex],
          quantity: copy[existingIndex].quantity + item.quantity
        };
        return { items: copy };
      }
      return { items: [...state.items, item] };
    }),
  clear: () => set({ items: [] })
}));

const CartContext = createContext(null);

export function CartProvider({ children }: { children: ReactNode }) {
  // wrapper for potential future hydration / persistence
  return <CartContext.Provider value={null}>{children}</CartContext.Provider>;
}


