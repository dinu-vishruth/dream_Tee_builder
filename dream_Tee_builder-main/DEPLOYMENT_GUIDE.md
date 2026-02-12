# Deployment Guide - Dream Tee Builder

## Prerequisites

- Node.js 18+ installed
- PostgreSQL database (local or cloud like Supabase, Railway, etc.)
- Git repository

## Step 1: Environment Setup

Create a `.env` file in the root directory:

```env
DATABASE_URL="postgresql://username:password@host:5432/database?schema=public"
NODE_ENV=production
```

## Step 2: Install Dependencies

```bash
npm install
```

## Step 3: Database Setup

```bash
# Generate Prisma Client
npm run db:generate

# Push schema to database
npm run db:push

# (Optional) Sync catalog products to database
# Login as admin and go to /admin/products, click "Sync Catalog to DB"
```

## Step 4: Build for Production

```bash
npm run build
```

## Step 5: Start Production Server

```bash
npm start
```

## Deployment Platforms

### Vercel (Recommended)

1. Push your code to GitHub
2. Import project in Vercel
3. Add environment variable `DATABASE_URL`
4. Deploy!

### Railway

1. Connect your GitHub repo
2. Add PostgreSQL service
3. Set `DATABASE_URL` from PostgreSQL service
4. Deploy!

### Render

1. Create new Web Service
2. Connect GitHub repo
3. Add PostgreSQL database
4. Set environment variables
5. Build command: `npm run build`
6. Start command: `npm start`

## Post-Deployment Checklist

- [ ] Database is connected and schema is pushed
- [ ] Admin account created (sign up and manually set role to ADMIN in database)
- [ ] Products synced to database (use admin panel)
- [ ] Test checkout flow
- [ ] Test order creation
- [ ] Verify authentication works

## Creating Admin User

After deployment, create a user account, then run this SQL in your database:

```sql
UPDATE "User" SET role = 'ADMIN' WHERE email = 'your-admin@email.com';
```

Or use Prisma Studio:
```bash
npm run db:studio
```

## Features Included

✅ User authentication with database sessions
✅ Product management (add/edit/delete with images)
✅ Shopping cart
✅ Checkout with payment options (Cash on Delivery / Pay Online)
✅ Order management
✅ Admin dashboard
✅ Order tracking

## Troubleshooting

### Database Connection Issues
- Verify `DATABASE_URL` is correct
- Check database is accessible from deployment platform
- Ensure SSL is enabled if required

### Products Not Showing
- Go to `/admin/products` as admin
- Click "Sync Catalog to DB" button
- Or manually add products

### Orders Not Saving
- Check database connection
- Verify user is authenticated
- Check browser console for errors

