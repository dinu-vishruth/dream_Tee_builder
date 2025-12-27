import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";
import { getSessionByToken } from "@/lib/auth";

// Helper to get user from session
async function getUserFromSession(request: NextRequest) {
  const token = request.cookies.get("session-token")?.value;
  if (!token) return null;

  const session = await getSessionByToken(token);
  return session?.user || null;
}

// Get user orders
export async function GET(request: NextRequest) {
  try {
    const user = await getUserFromSession(request);
    if (!user) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const orders = await prisma.order.findMany({
      where: { userId: user.id },
      include: {
        items: {
          include: {
            product: true,
            customDesign: true
          }
        },
        tracking: {
          orderBy: { createdAt: "desc" }
        }
      },
      orderBy: { createdAt: "desc" }
    });

    return NextResponse.json({ orders });
  } catch (error) {
    console.error("Get orders error:", error);
    return NextResponse.json(
      { error: "Failed to fetch orders" },
      { status: 500 }
    );
  }
}

// Create order
export async function POST(request: NextRequest) {
  try {
    const user = await getUserFromSession(request);
    if (!user) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }

    const body = await request.json();
    const {
      items,
      shippingName,
      shippingEmail,
      shippingPhone,
      shippingAddress,
      shippingCity,
      shippingState,
      shippingZip,
      shippingCountry,
      paymentMethod
    } = body;

    if (
      !items ||
      !Array.isArray(items) ||
      items.length === 0 ||
      !shippingName ||
      !shippingEmail ||
      !shippingAddress ||
      !shippingCity ||
      !shippingZip ||
      !paymentMethod
    ) {
      return NextResponse.json(
        { error: "Missing required order information" },
        { status: 400 }
      );
    }

    // Validate payment method
    if (!["CASH_ON_DELIVERY", "ONLINE_PAYMENT"].includes(paymentMethod)) {
      return NextResponse.json(
        { error: "Invalid payment method" },
        { status: 400 }
      );
    }

    // Calculate total
    const totalAmount = items.reduce(
      (sum: number, item: any) => sum + item.unitPrice * item.quantity,
      0
    );

    // Process items - find or create products in database
    const orderItemsData = await Promise.all(
      items.map(async (item: any) => {
        let productId = null;
        let customDesignId = null;

        if (item.isCustom) {
          // For custom designs, create a CustomDesign record
          const customDesign = await prisma.customDesign.create({
            data: {
              userId: user.id,
              name: item.name,
              materialId: "cotton", // Default, can be enhanced later
              styleId: "regular", // Default
              colorId: item.color || "black",
              size: item.size || "M",
              quantity: item.quantity,
              unitPrice: item.unitPrice
            }
          });
          customDesignId = customDesign.id;
        } else if (item.productName) {
          // For ready products, find or create product
          let product = await prisma.product.findFirst({
            where: {
              name: {
                contains: item.productName,
                mode: "insensitive"
              }
            }
          });

          if (!product) {
            // Create product if it doesn't exist
            product = await prisma.product.create({
              data: {
                name: item.productName,
                description: item.name,
                price: item.unitPrice,
                imageUrl: null
              }
            });
          }
          productId = product.id;
        }

        return {
          productId,
          customDesignId,
          name: item.name,
          quantity: item.quantity,
          unitPrice: item.unitPrice,
          size: item.size || null,
          color: item.color || null
        };
      })
    );

    // Create order with items
    const order = await prisma.order.create({
      data: {
        userId: user.id,
        totalAmount,
        paymentMethod,
        shippingName,
        shippingEmail,
        shippingPhone: shippingPhone || null,
        shippingAddress,
        shippingCity,
        shippingState: shippingState || null,
        shippingZip,
        shippingCountry: shippingCountry || "US",
        status: "PENDING",
        items: {
          create: orderItemsData
        },
        tracking: {
          create: {
            status: "PENDING",
            message: "Order placed successfully"
          }
        }
      },
      include: {
        items: {
          include: {
            product: true,
            customDesign: true
          }
        },
        tracking: {
          orderBy: { createdAt: "desc" }
        }
      }
    });

    // Clear user's cart after order is created
    await prisma.cartItem.deleteMany({
      where: { userId: user.id }
    });

    return NextResponse.json({ order }, { status: 201 });
  } catch (error: any) {
    console.error("Create order error:", error);
    console.error("Error details:", {
      message: error.message,
      code: error.code,
      meta: error.meta
    });
    return NextResponse.json(
      { 
        error: "Failed to create order",
        details: process.env.NODE_ENV === "development" ? error.message : undefined
      },
      { status: 500 }
    );
  }
}

