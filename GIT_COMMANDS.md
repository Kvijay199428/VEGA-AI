# VEGA-AI GitHub Repository Setup - Execute These Commands

## Step 1: Configure Git (Run in your PowerShell)

```powershell
# Set your Git username
git config user.name "kvijay199428"

# Set your Git email
git config user.email "kvijay199428@gmail.com"

# Verify configuration
git config --list
```

## Step 2: Initialize Repository

```powershell
# Initialize git repository
git init

# Check status
git status
```

## Step 3: Stage All Files

```powershell
# Add all files (respects .gitignore)
git add .

# Check what will be committed
git status
```

## Step 4: Create Initial Commit

```powershell
# Create initial commit
git commit -m "Initial commit: VEGA-AI Multi-Model Code Generator"
```

## Step 5: Create GitHub Repository

**DO THIS BEFORE STEP 6:**

1. Go to: https://github.com/new
2. **Repository name:** `VEGA-AI`
3. **Description:** `Multi-Model Code Generator powered by AI`
4. Choose **Public** or **Private**
5. **DO NOT** check "Initialize this repository with a README"
6. Click **Create repository**

## Step 6: Link to GitHub and Push

**IMPORTANT:** Replace `kvijay199428` with your GitHub username if different

```powershell
# Add remote repository
git branch -M main
git remote add origin https://github.com/kvijay199428/VEGA-AI.git

# Verify remote
git remote -v

# Push to GitHub
git push -u origin main
```

### When Prompted for Credentials:

- **Username:** kvijay199428
- **Password:** Use a **Personal Access Token** (NOT your GitHub password)

### Don't have a Personal Access Token?

1. Go to: https://github.com/settings/tokens
2. Click "Generate new token (classic)"
3. Token name: `VEGA-AI Deployment`
4. Select scope: ✅ `repo` (Full control of private repositories)
5. Click "Generate token"
6. **COPY THE TOKEN** (you won't see it again!)
7. Use this token as your password when pushing

---

## Verification

After pushing, check your repository:
**https://github.com/kvijay199428/VEGA-AI**

---

## Quick Reference - All Commands in Order

```powershell
# Configure
git config user.name "kvijay199428"
git config user.email "kvijay199428@gmail.com"

# Initialize
git init

# Stage files
git add .

# Commit
git commit -m "Initial commit: VEGA-AI Multi-Model Code Generator"

# Create GitHub repo first! Then:
git branch -M main
git remote add origin https://github.com/kvijay199428/VEGA-AI.git
git push -u origin main
```

---

**Status:** Ready to execute! 🚀

Copy and paste these commands one by one into your PowerShell terminal.
