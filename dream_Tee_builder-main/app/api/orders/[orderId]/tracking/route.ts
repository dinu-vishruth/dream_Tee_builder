import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";

// Get order tracking
export async function GET(
  request: NextRequest,
  { params }: { params: { orderId: string } }
) {
  try {
    const userId = request.headers.get("x-user-id");
    if (!userId) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const { orderId } = params;

    // Verify order belongs to user
    const order = await prisma.order.findFirst({
      where: { id: orderId, userId }
    });

    if (!order) {
      return NextResponse.json(
        { error: "Order not found" },
        { status: 404 }
      );
    }

    const tracking = await prisma.orderTracking.findMany({
      where: { orderId },
      orderBy: { createdAt: "desc" }
    });

    return NextResponse.json({ tracking, order });
  } catch (error) {
    console.error("Get tracking error:", error);
    return NextResponse.json(
      { error: "Failed to fetch tracking" },
      { status: 500 }
    );
  }
}

