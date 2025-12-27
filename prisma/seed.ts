import { PrismaClient } from "@prisma/client";

const prisma = new PrismaClient();

const products = [
  {
    id: "city-minimal",
    name: "City Minimal Tee",
    description: "Soft cotton regular-fit tee with a minimal chest print for everyday wear.",
    price: 22,
    imageUrl: "https://images.pexels.com/photos/7691088/pexels-photo-7691088.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "oversized-dream",
    name: "Oversized Dream Tee",
    description: "Heavyweight oversized tee designed to feel like your favorite hoodie without the bulk.",
    price: 32,
    imageUrl: "https://images.pexels.com/photos/6311579/pexels-photo-6311579.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "sport-active",
    name: "Sport Active Tee",
    description: "Sport dry blend with breathable fabric and subtle reflective print.",
    price: 28,
    imageUrl: "https://images.pexels.com/photos/8388463/pexels-photo-8388463.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "organic-basic",
    name: "Organic Everyday Tee",
    description: "Organic cotton tee with a clean fit, perfect for daily wear or as a base for your own print.",
    price: 26,
    imageUrl: "https://images.pexels.com/photos/8472676/pexels-photo-8472676.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "sage-street",
    name: "Sage Street Tee",
    description: "Muted sage heavyweight tee inspired by modern streetwear palettes.",
    price: 34,
    imageUrl: "https://images.pexels.com/photos/7671166/pexels-photo-7671166.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "rose-drop",
    name: "Rose Drop Tee",
    description: "Soft cotton tee in a muted rose shade, designed to stand out without shouting.",
    price: 24,
    imageUrl: "https://images.pexels.com/photos/7691062/pexels-photo-7691062.jpeg?auto=compress&cs=tinysrgb&w=800"
  },
  {
    id: "midnight-long",
    name: "Midnight Long Sleeve",
    description: "Long sleeve navy tee with a premium finish – ideal for cooler evenings.",
    price: 30,
    imageUrl: "https://images.pexels.com/photos/6311577/pexels-photo-6311577.jpeg?auto=compress&cs=tinysrgb&w=800"
  }
];

async function main() {
  console.log("🌱 Starting database seed...");

  // Seed products
  console.log("📦 Seeding products...");
  for (const product of products) {
    await prisma.product.upsert({
      where: { id: product.id },
      update: product,
      create: product
    });
    console.log(`  ✓ ${product.name}`);
  }

  console.log("✅ Database seeded successfully!");
}

main()
  .catch((e) => {
    console.error("❌ Error seeding database:", e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });

