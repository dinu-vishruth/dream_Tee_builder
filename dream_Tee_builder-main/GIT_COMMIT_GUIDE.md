# How to Commit Changes to GitHub

This guide will help you commit your changes and push them to GitHub.

## Prerequisites

1. **Install Git** (if not already installed):
   - Download from: https://git-scm.com/download/win
   - During installation, make sure to select "Add Git to PATH"
   - Restart your terminal/VS Code after installation

2. **Create a GitHub Account** (if you don't have one):
   - Sign up at: https://github.com

## Step-by-Step Instructions

### Step 1: Open Terminal in Project Directory

Open PowerShell or Command Prompt in the `dream_Tee_builder-main` folder.

### Step 2: Initialize Git Repository (if not already initialized)

```powershell
git init
```

### Step 3: Check Git Status

```powershell
git status
```

You should see all the files that have been modified or are new.

### Step 4: Add All Changes

```powershell
git add .
```

This stages all your changes for commit.

### Step 5: Commit Changes

```powershell
git commit -m "Fix deployment issues and add requirements.txt

- Added .env.example for environment variables
- Fixed Prisma client configuration for production
- Updated next.config.mjs for better deployment
- Enhanced vercel.json configuration
- Added Node.js version requirements (requirements.txt, .nvmrc, package.json engines)
- Improved Prisma logging in production"
```


### Step 6: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `dream-tee-builder` (or any name you prefer)
3. Choose **Public** or **Private**
4. **DO NOT** initialize with README, .gitignore, or license (we already have these)
5. Click **Create repository**

### Step 7: Add Remote Repository

Copy the repository URL from GitHub (it will look like: `https://github.com/yourusername/dream-tee-builder.git`)

Then run:

```powershell
git remote add origin https://github.com/yourusername/dream-tee-builder.git
```

Replace `yourusername` and `dream-tee-builder` with your actual GitHub username and repository name.

### Step 8: Push to GitHub

```powershell
git branch -M main
git push -u origin main
```

If prompted for credentials:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (not your GitHub password)
  - Create one at: https://github.com/settings/tokens
  - Select "repo" scope
  - Copy the token and use it as your password

## Quick Command Summary

```powershell
# Navigate to project folder
cd dream_Tee_builder-main

# Initialize git (if needed)
git init

# Check status
git status

# Add all changes
git add .

# Commit changes
git commit -m "Fix deployment issues and add requirements.txt"

# Add remote (replace with your repo URL)
git remote add origin https://github.com/yourusername/dream-tee-builder.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Troubleshooting

### "git is not recognized"
- Install Git from https://git-scm.com/download/win
- Restart your terminal after installation

### "Authentication failed"
- Use a Personal Access Token instead of password
- Create token at: https://github.com/settings/tokens

### "Repository already exists"
- If you already have a remote, check with: `git remote -v`
- Update remote with: `git remote set-url origin https://github.com/yourusername/repo.git`

### "Nothing to commit"
- Make sure you're in the correct directory
- Check `git status` to see what files are tracked

## Next Steps After Pushing

1. **Deploy to Vercel**:
   - Go to https://vercel.com
   - Import your GitHub repository
   - Add `DATABASE_URL` environment variable
   - Deploy!

2. **Or deploy to Railway/Render**:
   - Connect your GitHub repository
   - Add PostgreSQL database
   - Set environment variables
   - Deploy!
