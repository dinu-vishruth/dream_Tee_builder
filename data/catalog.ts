export type MaterialId = "cotton" | "organic" | "heavy" | "sport";

export interface MaterialOption {
  id: MaterialId;
  label: string;
  description: string;
  costFactor: number;
}

export const MATERIALS: MaterialOption[] = [
  {
    id: "cotton",
    label: "Soft Cotton",
    description: "Everyday comfort with a classic soft handfeel.",
    costFactor: 1
  },
  {
    id: "organic",
    label: "Organic Cotton",
    description: "Premium organic cotton with a smoother, cooler touch.",
    costFactor: 1.2
  },
  {
    id: "heavy",
    label: "Heavyweight",
    description: "Thicker fabric with structure for an elevated streetwear fit.",
    costFactor: 1.35
  },
  {
    id: "sport",
    label: "Sport Dry",
    description: "Lightweight, breathable blend for active days.",
    costFactor: 1.15
  }
];

export type StyleId = "regular" | "oversized" | "slim" | "longsleeve";

export interface StyleOption {
  id: StyleId;
  label: string;
  description: string;
  costFactor: number;
}

export const STYLES: StyleOption[] = [
  {
    id: "regular",
    label: "Regular Fit",
    description: "Classic fit that works for most body types.",
    costFactor: 1
  },
  {
    id: "oversized",
    label: "Oversized",
    description: "Relaxed shoulders and a drapey streetwear silhouette.",
    costFactor: 1.1
  },
  {
    id: "slim",
    label: "Slim",
    description: "Closer to the body for a sharp, modern look.",
    costFactor: 1.05
  },
  {
    id: "longsleeve",
    label: "Long Sleeve",
    description: "Extra coverage with ribbed cuffs for cooler days.",
    costFactor: 1.15
  }
];

export type ColorId = "black" | "white" | "cream" | "navy" | "sage" | "rose";

export interface ColorOption {
  id: ColorId;
  label: string;
  hex: string;
}

export const COLORS: ColorOption[] = [
  { id: "black", label: "Night Black", hex: "#020617" },
  { id: "white", label: "Pure White", hex: "#f9fafb" },
  { id: "cream", label: "Soft Cream", hex: "#f5f5dc" },
  { id: "navy", label: "Midnight Navy", hex: "#0f172a" },
  { id: "sage", label: "Sage Green", hex: "#a3b18a" },
  { id: "rose", label: "Muted Rose", hex: "#f4a3b4" }
];

export type SizeId = "XS" | "S" | "M" | "L" | "XL";

export const SIZES: SizeId[] = ["XS", "S", "M", "L", "XL"];

export interface Product {
  id: string;
  name: string;
  description: string;
  materialId: MaterialId;
  styleId: StyleId;
  baseColorId: ColorId;
  price: number;
  tags: string[];
  imageUrl: string;
}

export const READY_PRODUCTS: Product[] = [
  {
    id: "city-minimal",
    name: "City Minimal Tee",
    description:
      "Soft cotton regular-fit tee with a minimal chest print for everyday wear.",
    materialId: "cotton",
    styleId: "regular",
    baseColorId: "black",
    price: 22,
    tags: ["bestseller", "minimal"],
    imageUrl:
      "https://images.pexels.com/photos/7691088/pexels-photo-7691088.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "oversized-dream",
    name: "Oversized Dream Tee",
    description:
      "Heavyweight oversized tee designed to feel like your favorite hoodie without the bulk.",
    materialId: "heavy",
    styleId: "oversized",
    baseColorId: "cream",
    price: 32,
    tags: ["streetwear"],
    imageUrl:
      "https://images.pexels.com/photos/6311579/pexels-photo-6311579.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "sport-active",
    name: "Sport Active Tee",
    description:
      "Sport dry blend with breathable fabric and subtle reflective print.",
    materialId: "sport",
    styleId: "regular",
    baseColorId: "navy",
    price: 28,
    tags: ["sport"],
    imageUrl:
      "https://images.pexels.com/photos/8388463/pexels-photo-8388463.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "organic-basic",
    name: "Organic Everyday Tee",
    description:
      "Organic cotton tee with a clean fit, perfect for daily wear or as a base for your own print.",
    materialId: "organic",
    styleId: "regular",
    baseColorId: "white",
    price: 26,
    tags: ["organic", "essential"],
    imageUrl:
      "https://images.pexels.com/photos/8472676/pexels-photo-8472676.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "sage-street",
    name: "Sage Street Tee",
    description:
      "Muted sage heavyweight tee inspired by modern streetwear palettes.",
    materialId: "heavy",
    styleId: "oversized",
    baseColorId: "sage",
    price: 34,
    tags: ["streetwear", "limited"],
    imageUrl:
      "https://images.pexels.com/photos/7671166/pexels-photo-7671166.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "rose-drop",
    name: "Rose Drop Tee",
    description:
      "Soft cotton tee in a muted rose shade, designed to stand out without shouting.",
    materialId: "cotton",
    styleId: "slim",
    baseColorId: "rose",
    price: 24,
    tags: ["minimal", "color-pop"],
    imageUrl:
      "https://images.pexels.com/photos/7691062/pexels-photo-7691062.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "midnight-long",
    name: "Midnight Long Sleeve",
    description:
      "Long sleeve navy tee with a premium finish – ideal for cooler evenings.",
    materialId: "organic",
    styleId: "longsleeve",
    baseColorId: "navy",
    price: 30,
    tags: ["long-sleeve", "premium"],
    imageUrl:
      "https://images.pexels.com/photos/6311577/pexels-photo-6311577.jpeg?auto=compress&cs=tinysrgb&w=800"
  }
];

export function calculateCustomPrice(options: {
  materialId: MaterialId;
  styleId: StyleId;
  designComplexity: "simple" | "medium" | "complex";
  quantity: number;
}) {
  const material = MATERIALS.find((m) => m.id === options.materialId)!;
  const style = STYLES.find((s) => s.id === options.styleId)!;

  const base = 18; // base blank tee price
  const materialCost = base * (material.costFactor - 1);
  const styleCost = base * (style.costFactor - 1);

  const designMultiplier =
    options.designComplexity === "simple"
      ? 1
      : options.designComplexity === "medium"
      ? 1.15
      : 1.3;

  let unitPrice = (base + materialCost + styleCost) * designMultiplier;

  if (options.quantity >= 5 && options.quantity < 10) {
    unitPrice *= 0.95;
  } else if (options.quantity >= 10) {
    unitPrice *= 0.9;
  }

  return Math.round(unitPrice * 100) / 100;
}


