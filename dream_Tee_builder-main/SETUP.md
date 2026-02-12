# Database Setup Guide

## Quick Start

### 1. Install Dependencies

```bash
npm install
```

This will install:
- Prisma ORM
- PostgreSQL client
- bcryptjs for password hashing
- All other dependencies

### 2. Set Up PostgreSQL Database

**Option A: Local PostgreSQL**

1. Install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/)
2. Create a database:
   ```sql
   CREATE DATABASE dreamtee;
   ```

**Option B: Cloud Database (Recommended for Development)**

1. Sign up for a free PostgreSQL database:
   - [Supabase](https://supabase.com) - Free tier available
   - [Railway](https://railway.app) - Free tier available
   - [Neon](https://neon.tech) - Free tier available

2. Copy your database connection string

### 3. Configure Environment Variables

Create a `.env` file in the root directory:

```env
DATABASE_URL="postgresql://username:password@host:port/database?schema=public"
```

**Example for Supabase:**
```env
DATABASE_URL="postgresql://postgres:yourpassword@db.xxxxx.supabase.co:5432/postgres"
```

**Example for Local:**
```env
DATABASE_URL="postgresql://postgres:postgres@localhost:5432/dreamtee?schema=public"
```

### 4. Initialize Database

```bash
# Generate Prisma Client
npm run db:generate

# Push schema to database (creates all tables)
npm run db:push
```

This will create all the necessary tables:
- User
- Product
- CartItem
- CustomDesign
- Order
- OrderItem
- OrderTracking

### 5. Start Development Server

```bash
npm run dev
```

### 6. Create Your First Admin User

1. Go to `/signup` and create an account
2. Open Prisma Studio to make yourself admin:
   ```bash
   npm run db:studio
   ```
3. Find your user and change `role` from `USER` to `ADMIN`

Or use SQL:
```sql
UPDATE "User" SET role = 'ADMIN' WHERE email = 'your-email@example.com';
```

## Database Schema Overview

### User
- Stores user accounts with email, password (hashed), name, role
- Relations: cartItems, orders

### Product
- Ready-made t-shirt products
- Relations: cartItems, orderItems

### CartItem
- Items in user shopping carts
- Can be linked to Product or CustomDesign
- Relations: user, product, customDesign

### CustomDesign
- User-created custom tee designs
- Stores design data as JSON
- Relations: cartItems, orderItems

### Order
- Customer orders with shipping info
- Relations: user, items, tracking

### OrderItem
- Individual items within an order
- Can be Product or CustomDesign
- Relations: order, product, customDesign

### OrderTracking
- Order status history
- Tracks: PENDING → PROCESSING → PRINTED → SHIPPED → DELIVERED
- Relations: order

## API Authentication

Currently, API routes use the `x-user-id` header. In production, you should:

1. Use JWT tokens or session cookies
2. Add middleware to verify authentication
3. Extract user ID from token/session

For now, the frontend sends the user ID from the auth store.

## Troubleshooting

### "Can't reach database server"
- Check your DATABASE_URL is correct
- Ensure PostgreSQL is running (if local)
- Check firewall/network settings (if cloud)

### "Table does not exist"
- Run `npm run db:push` to create tables
- Check DATABASE_URL points to the right database

### "Prisma Client not generated"
- Run `npm run db:generate`
- Restart your dev server

### Password hashing errors
- Ensure bcryptjs is installed: `npm install bcryptjs @types/bcryptjs`

## Next Steps

1. Set up authentication middleware for API routes
2. Add JWT token generation
3. Implement session management
4. Add email verification
5. Set up order status webhooks
6. Add payment integration (Stripe, PayPal)

