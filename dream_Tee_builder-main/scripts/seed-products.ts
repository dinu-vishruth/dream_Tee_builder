import { PrismaClient } from "@prisma/client";
import { READY_PRODUCTS } from "../data/catalog";

const prisma = new PrismaClient();

async function main() {
  console.log("Seeding products...");

  for (const product of READY_PRODUCTS) {
    // Check if product exists
    const existing = await prisma.product.findFirst({
      where: {
        name: {
          contains: product.name,
          mode: "insensitive"
        }
      }
    });

    if (existing) {
      console.log(`Product "${product.name}" already exists, skipping...`);
      continue;
    }

    // Create product
    await prisma.product.create({
      data: {
        name: product.name,
        description: product.description,
        price: product.price,
        imageUrl: product.imageUrl
      }
    });

    console.log(`Created product: ${product.name}`);
  }

  console.log("Seeding completed!");
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });

