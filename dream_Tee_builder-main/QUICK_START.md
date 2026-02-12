# Quick Start - Database Setup

## 🚀 Fastest Way: Use Supabase (Free Cloud Database)

### Step 1: Create Free Database (2 minutes)

1. Go to [https://supabase.com](https://supabase.com)
2. Click "Start your project" → Sign up
3. Click "New Project"
4. Fill in:
   - **Name:** `dreamtee` (or any name)
   - **Database Password:** Create a strong password (SAVE THIS!)
   - **Region:** Choose closest
5. Click "Create new project"
6. Wait 2-3 minutes

### Step 2: Get Connection String (1 minute)

1. In Supabase dashboard, go to **Settings** (gear icon) → **Database**
2. Scroll to **Connection string** section
3. Find **URI** tab
4. Copy the connection string
   - Looks like: `postgresql://postgres.xxxxx:[YOUR-PASSWORD]@aws-0-us-east-1.pooler.supabase.com:6543/postgres`

### Step 3: Configure Project (1 minute)

1. **Create `.env` file** in your project root:
   ```powershell
   # In PowerShell, run:
   Copy-Item .env.template .env
   ```

2. **Edit `.env` file:**
   - Open `.env` in a text editor
   - Replace the `DATABASE_URL` with your Supabase connection string
   - Make sure to replace `[YOUR-PASSWORD]` with your actual password

   Example:
   ```env
   DATABASE_URL="postgresql://postgres.xxxxx:myactualpassword123@aws-0-us-east-1.pooler.supabase.com:6543/postgres"
   ```

### Step 4: Initialize Database (2 minutes)

```powershell
# Install dependencies (if not done)
npm install

# Generate Prisma Client
npm run db:generate

# Create all tables
npm run db:push
```

You should see: `✔ Your database is now in sync with your Prisma schema.`

### Step 5: Test It! (1 minute)

```powershell
# Open database viewer
npm run db:studio
```

Browser opens at `http://localhost:5555` - you should see empty tables!

### ✅ Done!

Now you can:
- Go to `/signup` and create an account
- Login at `/login`
- Everything is saved in your database!

---

## 🖥️ Alternative: Local PostgreSQL (Windows)

### Step 1: Install PostgreSQL

1. Download: [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/)
2. Run installer
3. **Remember the password** you set for `postgres` user
4. Complete installation

### Step 2: Create Database

1. Open **pgAdmin** (from Start menu)
2. Enter your password
3. Right-click **Databases** → **Create** → **Database**
4. Name: `dreamtee`
5. Click **Save**

### Step 3: Configure

1. Create `.env` file:
   ```powershell
   Copy-Item .env.template .env
   ```

2. Edit `.env`:
   ```env
   DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/dreamtee?schema=public"
   ```
   Replace `YOUR_PASSWORD` with your PostgreSQL password

### Step 4: Initialize

```powershell
npm install
npm run db:generate
npm run db:push
```

---

## ❓ Troubleshooting

### "Can't reach database server"
- **Supabase:** Check connection string is correct
- **Local:** Make sure PostgreSQL service is running
  - Win+R → `services.msc` → Find "postgresql" → Start

### "password authentication failed"
- Wrong password in `.env`
- Double-check your password

### "database does not exist"
- Create database first (see Step 2 for local)
- Or use `postgres` database temporarily

### Still stuck?
- Check `DATABASE_SETUP.md` for detailed guide
- Make sure `.env` file is in project root
- Verify connection string format is correct

---

## 📝 What Gets Created?

After `npm run db:push`, these tables are created:
- ✅ User (for accounts)
- ✅ Product (for shop items)
- ✅ CartItem (for shopping cart)
- ✅ CustomDesign (for custom tees)
- ✅ Order (for customer orders)
- ✅ OrderItem (items in orders)
- ✅ OrderTracking (order status history)

---

## 🎯 Next Steps

1. ✅ Database connected
2. ✅ Tables created
3. Go to `/signup` and create your first account!
4. Login and start using the app

