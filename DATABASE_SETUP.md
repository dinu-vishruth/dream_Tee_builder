# PostgreSQL Database Setup Guide

This guide will help you set up PostgreSQL for your Dream Tee application.

## Option 1: Local PostgreSQL Installation (Windows)

### Step 1: Download and Install PostgreSQL

1. **Download PostgreSQL:**
   - Go to [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/)
   - Click "Download the installer"
   - Download PostgreSQL 15 or 16 (latest stable version)

2. **Run the Installer:**
   - Double-click the downloaded `.exe` file
   - Click "Next" through the setup wizard
   - **Important:** Remember the password you set for the `postgres` user (you'll need it later)
   - Keep the default port `5432` (unless you have a conflict)
   - Complete the installation

3. **Verify Installation:**
   - Open **Command Prompt** or **PowerShell**
   - Type: `psql --version`
   - You should see the version number

### Step 2: Create Database

1. **Open pgAdmin** (installed with PostgreSQL):
   - Search for "pgAdmin" in Windows Start menu
   - Enter the password you set during installation

2. **Create Database:**
   - Right-click on "Databases" → "Create" → "Database"
   - Name: `dreamtee`
   - Click "Save"

**OR use Command Line:**

```bash
# Open Command Prompt and run:
psql -U postgres

# Enter your password when prompted
# Then run:
CREATE DATABASE dreamtee;

# Exit:
\q
```

### Step 3: Configure Your Project

1. **Create `.env` file** in your project root (`C:\Users\Admin\Documents\tees`):

```env
DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@localhost:5432/dreamtee?schema=public"
```

**Replace `YOUR_PASSWORD`** with the password you set during PostgreSQL installation.

**Example:**
```env
DATABASE_URL="postgresql://postgres:mypassword123@localhost:5432/dreamtee?schema=public"
```

### Step 4: Initialize Database Schema

Open PowerShell in your project folder and run:

```powershell
# Install dependencies (if not done)
npm install

# Generate Prisma Client
npm run db:generate

# Create tables in database
npm run db:push
```

You should see: `✔ Your database is now in sync with your Prisma schema.`

### Step 5: Verify Setup

```powershell
# Open Prisma Studio to see your database
npm run db:studio
```

This opens a web interface at `http://localhost:5555` where you can view and edit your database.

---

## Option 2: Cloud Database (Easier - Recommended)

If you don't want to install PostgreSQL locally, use a free cloud database:

### Using Supabase (Recommended - Free Tier)

1. **Sign Up:**
   - Go to [https://supabase.com](https://supabase.com)
   - Click "Start your project"
   - Sign up with GitHub or email

2. **Create Project:**
   - Click "New Project"
   - Name: `dreamtee` (or any name)
   - Database Password: Create a strong password (save it!)
   - Region: Choose closest to you
   - Click "Create new project"
   - Wait 2-3 minutes for setup

3. **Get Connection String:**
   - Go to Project Settings → Database
   - Scroll to "Connection string"
   - Copy the "URI" connection string
   - It looks like: `postgresql://postgres:[YOUR-PASSWORD]@db.xxxxx.supabase.co:5432/postgres`

4. **Update `.env` file:**
   ```env
   DATABASE_URL="postgresql://postgres:YOUR_PASSWORD@db.xxxxx.supabase.co:5432/postgres"
   ```
   Replace `YOUR_PASSWORD` with your actual password

5. **Initialize Database:**
   ```powershell
   npm run db:generate
   npm run db:push
   ```

### Using Railway (Alternative)

1. **Sign Up:**
   - Go to [https://railway.app](https://railway.app)
   - Sign up with GitHub

2. **Create Database:**
   - Click "New Project"
   - Click "Provision PostgreSQL"
   - Click on the PostgreSQL service
   - Go to "Variables" tab
   - Copy the `DATABASE_URL`

3. **Update `.env` file** with the copied URL

4. **Initialize:**
   ```powershell
   npm run db:generate
   npm run db:push
   ```

### Using Neon (Alternative)

1. **Sign Up:**
   - Go to [https://neon.tech](https://neon.tech)
   - Sign up with GitHub or email

2. **Create Project:**
   - Click "Create a project"
   - Name it and create
   - Copy the connection string

3. **Update `.env`** and initialize as above

---

## Troubleshooting

### "psql: command not found"
- PostgreSQL is not in your PATH
- Use pgAdmin instead, or add PostgreSQL to PATH:
  - Find PostgreSQL installation (usually `C:\Program Files\PostgreSQL\15\bin`)
  - Add to Windows PATH environment variable

### "password authentication failed"
- Wrong password in DATABASE_URL
- Check your `.env` file
- For local: Use the password you set during installation
- For cloud: Use the password from your cloud provider

### "database does not exist"
- Create the database first (see Step 2)
- Or use the default `postgres` database temporarily

### "Can't reach database server"
- **Local:** Make sure PostgreSQL service is running
  - Open Services (Win+R → `services.msc`)
  - Find "postgresql-x64-15" (or similar)
  - Right-click → Start (if stopped)
- **Cloud:** Check your connection string is correct

### Connection timeout
- Check firewall settings
- For cloud: Ensure your IP is allowed (usually auto-allowed)
- Try ping the database host

---

## Quick Test

After setup, test your connection:

```powershell
# In your project folder
npm run db:studio
```

If Prisma Studio opens, your database is connected! 🎉

---

## Next Steps

1. ✅ Database is set up
2. ✅ Tables are created
3. Now you can:
   - Sign up at `/signup`
   - Login at `/login`
   - Add products in admin panel
   - Create orders
   - Track everything in the database!

---

## Useful Commands

```powershell
# View database in browser
npm run db:studio

# Reset database (WARNING: Deletes all data!)
# First, delete .env, then:
npm run db:push -- --force-reset

# Generate Prisma Client after schema changes
npm run db:generate

# Create migration (for production)
npm run db:migrate
```

---

## Security Notes

- **Never commit `.env` file to Git** (it's already in `.gitignore`)
- Use strong passwords
- In production, use environment variables from your hosting provider
- Consider using connection pooling for production

---

## Need Help?

- **Prisma Docs:** [https://www.prisma.io/docs](https://www.prisma.io/docs)
- **PostgreSQL Docs:** [https://www.postgresql.org/docs/](https://www.postgresql.org/docs/)
- **Supabase Docs:** [https://supabase.com/docs](https://supabase.com/docs)

