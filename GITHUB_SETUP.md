# How to Push Code to GitHub

## Step 1: Create a GitHub Repository

1. Go to [GitHub.com](https://github.com) and sign in
2. Click the **"+"** icon in the top right → **"New repository"**
3. Fill in:
   - **Repository name**: `dream-tee-builder` (or any name you like)
   - **Description**: "Full-stack e-commerce t-shirt builder with Next.js"
   - **Visibility**: Choose Public or Private
   - **DO NOT** initialize with README, .gitignore, or license (we already have these)
4. Click **"Create repository"**

## Step 2: Push Your Code

After creating the repository, GitHub will show you commands. Use these:

### Option A: If you haven't committed yet (First time)

```bash
# Add all files
git add .

# Commit
git commit -m "Initial commit: Dream Tee Builder - Full stack e-commerce app"

# Add your GitHub repository (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/dream-tee-builder.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Option B: If you already have commits

```bash
# Add your GitHub repository
git remote add origin https://github.com/YOUR_USERNAME/dream-tee-builder.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Step 3: Authentication

If GitHub asks for authentication:

### Option 1: Personal Access Token (Recommended)
1. Go to GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token
3. Give it `repo` permissions
4. Copy the token
5. Use it as password when pushing

### Option 2: GitHub CLI
```bash
# Install GitHub CLI, then:
gh auth login
```

### Option 3: SSH Key
1. Generate SSH key: `ssh-keygen -t ed25519 -C "your_email@example.com"`
2. Add to GitHub → Settings → SSH and GPG keys
3. Use SSH URL: `git@github.com:YOUR_USERNAME/dream-tee-builder.git`

## Quick Commands Reference

```bash
# Check status
git status

# Add files
git add .

# Commit changes
git commit -m "Your commit message"

# Push to GitHub
git push

# Pull latest changes
git pull

# View remote
git remote -v
```

## Important Notes

⚠️ **Never commit these files:**
- `.env` file (contains database passwords)
- `node_modules/` folder
- `.next/` build folder

✅ **These are already in .gitignore:**
- Environment files
- Node modules
- Build files
- Prisma migrations

## After Pushing

1. Your code is now on GitHub!
2. You can share the repository URL
3. You can deploy to Vercel/Railway directly from GitHub
4. Others can clone and contribute

## Deploying from GitHub

### Vercel
1. Import project from GitHub
2. Add `DATABASE_URL` environment variable
3. Deploy!

### Railway
1. New Project → Deploy from GitHub
2. Add PostgreSQL service
3. Set `DATABASE_URL`
4. Deploy!

