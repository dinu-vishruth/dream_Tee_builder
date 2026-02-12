# Dream Tee - Custom T-Shirt Builder

A full-stack web application for building and ordering custom t-shirts. Users can design their own tees with a professional design studio or shop ready-made products.

## Features

- 🎨 **Professional Design Studio**: Canva-like interface for designing custom tees
- 🛍️ **E-commerce Shop**: Browse and purchase ready-made t-shirts
- 👤 **User Authentication**: Sign up, login, and user management
- 🛒 **Shopping Cart**: Persistent cart stored in database
- 📦 **Order Management**: Track orders with full order history
- 🔐 **Admin Dashboard**: Manage products, view orders
- 💾 **Database Integration**: PostgreSQL with Prisma ORM

## Tech Stack

- **Frontend**: Next.js 14, React, TypeScript, Tailwind CSS
- **Backend**: Next.js API Routes
- **Database**: PostgreSQL with Prisma ORM
- **State Management**: Zustand
- **Design Canvas**: Konva.js / React-Konva
- **Authentication**: bcryptjs for password hashing

## Setup Instructions

### 1. Install Dependencies

```bash
npm install
```

### 2. Set Up Database

1. **Install PostgreSQL** (if not already installed)
   - Download from [postgresql.org](https://www.postgresql.org/download/)
   - Or use a cloud service like [Supabase](https://supabase.com) or [Railway](https://railway.app)

2. **Create a `.env` file** in the root directory:

```env
DATABASE_URL="postgresql://username:password@localhost:5432/dreamtee?schema=public"
```

Replace `username`, `password`, and `dreamtee` with your PostgreSQL credentials and database name.

3. **Set up the database schema**:

```bash
# Generate Prisma Client
npm run db:generate

# Push schema to database (creates tables)
npm run db:push

# Or use migrations for production
npm run db:migrate
```

### 3. Run the Development Server

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Database Schema

The application uses the following main models:

- **User**: User accounts with authentication
- **Product**: Ready-made t-shirt products
- **CartItem**: Items in user shopping carts
- **CustomDesign**: User-created custom tee designs
- **Order**: Customer orders
- **OrderItem**: Items within an order
- **OrderTracking**: Order status tracking history

## API Routes

### Authentication
- `POST /api/auth/signup` - Create new user account
- `POST /api/auth/login` - User login

### Cart
- `GET /api/cart` - Get user's cart items
- `POST /api/cart` - Add item to cart
- `PUT /api/cart` - Update cart item quantity
- `DELETE /api/cart?itemId=xxx` - Remove item from cart

### Orders
- `GET /api/orders` - Get user's orders
- `POST /api/orders` - Create new order
- `GET /api/orders/[orderId]/tracking` - Get order tracking info

## Default Admin Account

After setting up the database, you can create an admin user:

1. Sign up normally through `/signup`
2. Manually update the user's role in the database:

```sql
UPDATE "User" SET role = 'ADMIN' WHERE email = 'your-email@example.com';
```

Or use Prisma Studio:

```bash
npm run db:studio
```

## Development Commands

```bash
# Development server
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Database commands
npm run db:generate  # Generate Prisma Client
npm run db:push      # Push schema changes to database
npm run db:migrate   # Create migration
npm run db:studio    # Open Prisma Studio (database GUI)
```

## Project Structure

```
├── app/
│   ├── api/              # API routes
│   │   ├── auth/         # Authentication endpoints
│   │   ├── cart/         # Cart management
│   │   └── orders/       # Order management
│   ├── admin/            # Admin dashboard
│   ├── builder/           # Design studio
│   ├── shop/              # Product catalog
│   ├── login/             # Login page
│   └── signup/            # Signup page
├── components/            # React components
├── lib/                   # Utility functions
│   ├── prisma.ts         # Prisma client
│   └── auth.ts           # Auth helpers
├── prisma/
│   └── schema.prisma     # Database schema
├── state/                # Zustand stores
└── data/                 # Static data
```

## Features in Detail

### Design Studio
- Upload custom images
- Add and style text
- Choose materials, styles, colors
- Real-time preview with Konva.js
- Layer management
- Professional design tools

### Shopping Experience
- Browse products
- Add to cart
- Persistent cart (database-backed)
- Checkout process
- Order tracking

### Admin Features
- Product management (CRUD)
- View orders
- Order status updates

## Production Deployment

1. Set up a production PostgreSQL database
2. Update `DATABASE_URL` in your hosting environment
3. Run migrations: `npm run db:migrate`
4. Build: `npm run build`
5. Start: `npm start`

## Security Notes

- Passwords are hashed using bcryptjs
- API routes validate user authentication
- Admin routes are protected
- Consider adding rate limiting and CSRF protection for production

## License

MIT

