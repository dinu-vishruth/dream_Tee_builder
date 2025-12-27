import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";
import { getSessionByToken } from "@/lib/auth";
import { READY_PRODUCTS } from "@/data/catalog";

// Helper to get user from session
async function getUserFromSession(request: NextRequest) {
  const token = request.cookies.get("session-token")?.value;
  if (!token) return null;

  const session = await getSessionByToken(token);
  return session?.user || null;
}

// Sync catalog products to database (admin only)
export async function POST(request: NextRequest) {
  try {
    const user = await getUserFromSession(request);
    if (!user || user.role !== "ADMIN") {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const syncedProducts = [];

    for (const catalogProduct of READY_PRODUCTS) {
      // Check if product already exists
      let product = await prisma.product.findFirst({
        where: {
          name: {
            contains: catalogProduct.name,
            mode: "insensitive"
          }
        }
      });

      if (!product) {
        // Create product if it doesn't exist
        product = await prisma.product.create({
          data: {
            name: catalogProduct.name,
            description: catalogProduct.description,
            price: catalogProduct.price,
            imageUrl: catalogProduct.imageUrl
          }
        });
        syncedProducts.push(product);
      } else {
        // Update existing product
        product = await prisma.product.update({
          where: { id: product.id },
          data: {
            description: catalogProduct.description,
            price: catalogProduct.price,
            imageUrl: catalogProduct.imageUrl
          }
        });
        syncedProducts.push(product);
      }
    }

    return NextResponse.json({
      success: true,
      message: `Synced ${syncedProducts.length} products`,
      products: syncedProducts
    });
  } catch (error) {
    console.error("Sync products error:", error);
    return NextResponse.json(
      { error: "Failed to sync products" },
      { status: 500 }
    );
  }
}

