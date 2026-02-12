import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url);
    const name = searchParams.get("name");

    if (!name) {
      return NextResponse.json(
        { error: "Name parameter is required" },
        { status: 400 }
      );
    }

    const product = await prisma.product.findFirst({
      where: {
        name: {
          contains: name,
          mode: "insensitive"
        }
      }
    });

    return NextResponse.json({ product });
  } catch (error) {
    console.error("Get product by name error:", error);
    return NextResponse.json(
      { error: "Failed to fetch product" },
      { status: 500 }
    );
  }
}

