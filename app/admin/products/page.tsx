"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useAuthStore } from "@/state/auth-store";
import { useProductsStore } from "@/state/products-store";
import { READY_PRODUCTS } from "@/data/catalog";
import { AdminProduct } from "@/state/products-store";
import Link from "next/link";
import {
  ArrowLeft,
  Plus,
  Edit,
  Trash2,
  Image as ImageIcon,
  Save,
  X
} from "lucide-react";

export default function AdminProductsPage() {
  const router = useRouter();
  const user = useAuthStore((s) => s.user);
  const isAdmin = useAuthStore((s) => s.isAdmin);
  const {
    products,
    initializeProducts,
    addProduct,
    updateProduct,
    deleteProduct
  } = useProductsStore();

  const [isAdding, setIsAdding] = useState(false);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [formData, setFormData] = useState<Partial<AdminProduct>>({
    name: "",
    description: "",
    price: 0,
    imageUrl: "",
    availableColors: [],
    availableSizes: []
  });

  useEffect(() => {
    if (!user || !isAdmin()) {
      router.push("/login");
      return;
    }
    // Convert catalog products to admin format and initialize if empty
    if (products.length === 0) {
      const catalogProducts: AdminProduct[] = READY_PRODUCTS.map((p) => ({
        id: p.id,
        name: p.name,
        description: p.description,
        price: p.price,
        imageUrl: p.imageUrl,
        availableColors: [p.baseColorId],
        availableSizes: ["S", "M", "L", "XL"],
        materialId: p.materialId,
        styleId: p.styleId,
        baseColorId: p.baseColorId,
        tags: p.tags
      }));
      initializeProducts(catalogProducts);
    }
  }, [user, isAdmin, router, products.length, initializeProducts]);

  const [dbProducts, setDbProducts] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [syncing, setSyncing] = useState(false);

  useEffect(() => {
    fetchProducts();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await fetch("/api/products");
      const data = await response.json();
      if (data.products) {
        setDbProducts(data.products);
      }
    } catch (error) {
      console.error("Failed to fetch products:", error);
    }
  };

  const handleSyncCatalog = async () => {
    setSyncing(true);
    try {
      const response = await fetch("/api/products/sync", { method: "POST" });
      const data = await response.json();
      if (response.ok) {
        alert(`Successfully synced ${data.products?.length || 0} products!`);
        fetchProducts();
      } else {
        alert("Failed to sync products: " + data.error);
      }
    } catch (error) {
      alert("Failed to sync products");
    } finally {
      setSyncing(false);
    }
  };

  const handleAdd = async () => {
    if (!formData.name || !formData.price) return;
    setLoading(true);

    try {
      const response = await fetch("/api/products", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: formData.name,
          description: formData.description || "",
          price: formData.price,
          imageUrl: formData.imageUrl || ""
        })
      });

      const data = await response.json();
      if (response.ok) {
        fetchProducts();
        setIsAdding(false);
        setFormData({
          name: "",
          description: "",
          price: 0,
          imageUrl: "",
          availableColors: [],
          availableSizes: []
        });
      } else {
        alert("Failed to add product: " + data.error);
      }
    } catch (error) {
      alert("Failed to add product");
    } finally {
      setLoading(false);
    }
  };

  const handleEdit = (product: AdminProduct) => {
    setEditingId(product.id);
    setFormData({
      name: product.name,
      description: product.description,
      price: product.price,
      imageUrl: product.imageUrl,
      availableColors: product.availableColors,
      availableSizes: product.availableSizes
    });
  };

  const handleUpdate = async () => {
    if (!editingId || !formData.name || !formData.price) return;
    setLoading(true);

    try {
      const response = await fetch(`/api/products/${editingId}`, {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: formData.name,
          description: formData.description || "",
          price: formData.price,
          imageUrl: formData.imageUrl || ""
        })
      });

      const data = await response.json();
      if (response.ok) {
        fetchProducts();
        setEditingId(null);
        setFormData({
          name: "",
          description: "",
          price: 0,
          imageUrl: "",
          availableColors: [],
          availableSizes: []
        });
      } else {
        alert("Failed to update product: " + data.error);
      }
    } catch (error) {
      alert("Failed to update product");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm("Are you sure you want to delete this product?")) return;
    setLoading(true);

    try {
      const response = await fetch(`/api/products/${id}`, {
        method: "DELETE"
      });

      if (response.ok) {
        fetchProducts();
      } else {
        const data = await response.json();
        alert("Failed to delete product: " + data.error);
      }
    } catch (error) {
      alert("Failed to delete product");
    } finally {
      setLoading(false);
    }
  };

  if (!user || !isAdmin()) {
    return null;
  }

  // Convert catalog products to admin format for display
  const catalogProducts: AdminProduct[] = READY_PRODUCTS.map((p) => ({
    id: p.id,
    name: p.name,
    description: p.description,
    price: p.price,
    imageUrl: p.imageUrl,
    availableColors: [p.baseColorId],
    availableSizes: ["S", "M", "L", "XL"],
    materialId: p.materialId,
    styleId: p.styleId,
    baseColorId: p.baseColorId,
    tags: p.tags
  }));

  // Use database products if available, otherwise fall back to store/catalog
  const displayProducts = dbProducts.length > 0 
    ? dbProducts.map(p => ({
        id: p.id,
        name: p.name,
        description: p.description || "",
        price: p.price,
        imageUrl: p.imageUrl || "",
        availableColors: [],
        availableSizes: ["S", "M", "L", "XL"]
      }))
    : products.length > 0 ? products : catalogProducts;

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950 p-6">
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Link
              href="/admin"
              className="rounded-lg border border-slate-800 bg-slate-950 p-2 hover:bg-slate-900 transition"
            >
              <ArrowLeft size={20} className="text-slate-300" />
            </Link>
            <div>
              <h1 className="text-3xl font-bold text-slate-50">
                Manage Products
              </h1>
              <p className="text-sm text-slate-400 mt-1">
                Add, edit, or remove products from your store
              </p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={handleSyncCatalog}
              disabled={syncing}
              className="flex items-center gap-2 rounded-full border border-slate-700 px-4 py-2 text-sm font-semibold text-slate-100 hover:bg-slate-900 transition disabled:opacity-50"
            >
              {syncing ? "Syncing..." : "Sync Catalog to DB"}
            </button>
            <button
              onClick={() => setIsAdding(true)}
              className="flex items-center gap-2 rounded-full bg-brand-500 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-400 transition"
            >
              <Plus size={16} />
              Add Product
            </button>
          </div>
        </div>

        {/* Add Product Form */}
        {isAdding && (
          <div className="glass rounded-2xl p-6 space-y-4">
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-semibold text-slate-100">
                Add New Product
              </h2>
              <button
                onClick={() => {
                  setIsAdding(false);
                  setFormData({
                    name: "",
                    description: "",
                    price: 0,
                    imageUrl: "",
                    availableColors: [],
                    availableSizes: []
                  });
                }}
                className="rounded-lg p-1 hover:bg-slate-900 transition"
              >
                <X size={20} className="text-slate-400" />
              </button>
            </div>

            <div className="grid md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="block text-sm font-medium text-slate-200">
                  Product Name *
                </label>
                <input
                  type="text"
                  value={formData.name}
                  onChange={(e) =>
                    setFormData({ ...formData, name: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none focus:border-brand-400"
                  placeholder="e.g., Premium Cotton Tee"
                />
              </div>

              <div className="space-y-2">
                <label className="block text-sm font-medium text-slate-200">
                  Price ($) *
                </label>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  value={formData.price || ""}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      price: Number(e.target.value)
                    })
                  }
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none focus:border-brand-400"
                  placeholder="29.99"
                />
              </div>

              <div className="space-y-2 md:col-span-2">
                <label className="block text-sm font-medium text-slate-200">
                  Description
                </label>
                <textarea
                  value={formData.description}
                  onChange={(e) =>
                    setFormData({ ...formData, description: e.target.value })
                  }
                  rows={3}
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none focus:border-brand-400"
                  placeholder="Describe your product..."
                />
              </div>

              <div className="space-y-2 md:col-span-2">
                <label className="block text-sm font-medium text-slate-200">
                  Image URL
                </label>
                <input
                  type="url"
                  value={formData.imageUrl}
                  onChange={(e) =>
                    setFormData({ ...formData, imageUrl: e.target.value })
                  }
                  className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-sm text-slate-100 outline-none focus:border-brand-400"
                  placeholder="https://example.com/image.jpg"
                />
                {formData.imageUrl && (
                  <div className="h-32 w-32 overflow-hidden rounded-lg border border-slate-800">
                    <img
                      src={formData.imageUrl}
                      alt="Preview"
                      className="h-full w-full object-cover"
                      onError={(e) => {
                        (e.target as HTMLImageElement).style.display = "none";
                      }}
                    />
                  </div>
                )}
              </div>
            </div>

            <div className="flex justify-end gap-2">
              <button
                onClick={() => setIsAdding(false)}
                className="rounded-lg border border-slate-800 bg-slate-950 px-4 py-2 text-sm text-slate-300 hover:bg-slate-900 transition"
              >
                Cancel
              </button>
              <button
                onClick={handleAdd}
                disabled={loading}
                className="flex items-center gap-2 rounded-lg bg-brand-500 px-4 py-2 text-sm font-semibold text-white hover:bg-brand-400 transition disabled:opacity-50"
              >
                <Save size={16} />
                {loading ? "Adding..." : "Add Product"}
              </button>
            </div>
          </div>
        )}

        {/* Products List */}
        <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-4">
          {displayProducts.map((product) => {
            const isEditing = editingId === product.id;

            if (isEditing) {
              return (
                <div
                  key={product.id}
                  className="glass rounded-2xl p-6 space-y-4"
                >
                  <div className="flex items-center justify-between">
                    <h3 className="font-semibold text-slate-100">Edit Product</h3>
                    <button
                      onClick={() => {
                        setEditingId(null);
                        setFormData({
                          name: "",
                          description: "",
                          price: 0,
                          imageUrl: "",
                          availableColors: [],
                          availableSizes: []
                        });
                      }}
                      className="rounded-lg p-1 hover:bg-slate-900 transition"
                    >
                      <X size={16} className="text-slate-400" />
                    </button>
                  </div>

                  <div className="space-y-3">
                    <input
                      type="text"
                      value={formData.name || ""}
                      onChange={(e) =>
                        setFormData({ ...formData, name: e.target.value })
                      }
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-100 outline-none focus:border-brand-400"
                      placeholder="Product Name"
                    />
                    <textarea
                      value={formData.description || ""}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          description: e.target.value
                        })
                      }
                      rows={2}
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-100 outline-none focus:border-brand-400"
                      placeholder="Description"
                    />
                    <input
                      type="number"
                      step="0.01"
                      value={formData.price || ""}
                      onChange={(e) =>
                        setFormData({
                          ...formData,
                          price: Number(e.target.value)
                        })
                      }
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-100 outline-none focus:border-brand-400"
                      placeholder="Price"
                    />
                    <input
                      type="url"
                      value={formData.imageUrl || ""}
                      onChange={(e) =>
                        setFormData({ ...formData, imageUrl: e.target.value })
                      }
                      className="w-full rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-100 outline-none focus:border-brand-400"
                      placeholder="Image URL"
                    />
                  </div>

                  <div className="flex gap-2">
                    <button
                      onClick={handleUpdate}
                      className="flex-1 flex items-center justify-center gap-2 rounded-lg bg-brand-500 px-3 py-2 text-xs font-semibold text-white hover:bg-brand-400 transition"
                    >
                      <Save size={14} />
                      Save
                    </button>
                    <button
                      onClick={() => setEditingId(null)}
                      className="rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-300 hover:bg-slate-900 transition"
                    >
                      Cancel
                    </button>
                  </div>
                </div>
              );
            }

            return (
              <div key={product.id} className="glass rounded-2xl p-4 space-y-3">
                <div className="aspect-[3/4] rounded-xl overflow-hidden border border-slate-800 bg-slate-950">
                  {product.imageUrl ? (
                    <img
                      src={product.imageUrl}
                      alt={product.name}
                      className="h-full w-full object-cover"
                    />
                  ) : (
                    <div className="h-full w-full flex items-center justify-center">
                      <ImageIcon size={32} className="text-slate-700" />
                    </div>
                  )}
                </div>

                <div className="space-y-1">
                  <h3 className="font-semibold text-slate-100 text-sm">
                    {product.name}
                  </h3>
                  <p className="text-xs text-slate-400 line-clamp-2">
                    {product.description}
                  </p>
                  <p className="text-sm font-semibold text-brand-300">
                    ${product.price.toFixed(2)}
                  </p>
                </div>

                <div className="flex gap-2 pt-2 border-t border-slate-800">
                  <button
                    onClick={() => handleEdit(product)}
                    className="flex-1 flex items-center justify-center gap-2 rounded-lg border border-slate-800 bg-slate-950 px-3 py-2 text-xs text-slate-300 hover:bg-slate-900 transition"
                  >
                    <Edit size={14} />
                    Edit
                  </button>
                  <button
                    onClick={() => handleDelete(product.id)}
                    className="flex items-center justify-center gap-2 rounded-lg border border-red-800 bg-red-950/20 px-3 py-2 text-xs text-red-300 hover:bg-red-950/40 transition"
                  >
                    <Trash2 size={14} />
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        {displayProducts.length === 0 && (
          <div className="text-center py-12">
            <p className="text-slate-400">No products yet. Add your first product!</p>
          </div>
        )}
      </div>
    </div>
  );
}

