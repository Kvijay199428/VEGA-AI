# GitHub Setup Guide for VEGA SOL

## Prerequisites

Before pushing to GitHub, you need:
1. **Git installed** - Download from https://git-scm.com/download/win
2. **GitHub account** - Create at https://github.com
3. **GitHub repository created** - Create new repo on GitHub

---

## Step 1: Install Git (If Not Installed)

1. Download Git for Windows: https://git-scm.com/download/win
2. Run the installer with default settings
3. Restart your terminal/PowerShell
4. Verify installation:
   ```bash
   git --version
   ```

---

## Step 2: Configure Git

```bash
# Set your name and email
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Verify configuration
git config --list
```

---

## Step 3: Initialize Repository

```bash
# Navigate to project directory
cd C:\Users\Vijay Kumar Sharma\OneDrive\Desktop\AI-AGENT

# Initialize git repository
git init

# Check status
git status
```

---

## Step 4: Stage and Commit Files

```bash
# Add all files (respects .gitignore)
git add .

# Check what will be committed
git status

# Create initial commit
git commit -m "Initial commit: VEGA SOL - Multi-Model Code Generator"
```

---

## Step 5: Create GitHub Repository

1. Go to https://github.com/new
2. Repository name: `VEGA-SOL` (or your preferred name)
3. Description: "Multi-Model Code Generator powered by AI"
4. Choose **Public** or **Private**
5. **DO NOT** initialize with README (we already have one)
6. Click **Create repository**

---

## Step 6: Link Local Repository to GitHub

GitHub will show you commands like these:

```bash
# Add remote origin (replace with YOUR repository URL)
git remote add origin https://github.com/YOUR_USERNAME/VEGA-SOL.git

# Verify remote
git remote -v

# Rename branch to main (if needed)
git branch -M main

# Push code to GitHub
git push -u origin main
```

**Example with actual URL:**
```bash
git remote add origin https://github.com/yourusername/VEGA-SOL.git
git branch -M main
git push -u origin main
```

---

## Step 7: Enter GitHub Credentials

When prompted:
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (not your GitHub password)

### Creating a Personal Access Token:

1. Go to GitHub Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Click "Generate new token (classic)"
3. Give it a name: "VEGA SOL Deployment"
4. Select scopes: `repo` (full control of private repositories)
5. Click "Generate token"
6. **COPY THE TOKEN** (you won't see it again!)
7. Use this token as your password when pushing

---

## Step 8: Verify Upload

1. Go to your repository on GitHub
2. Refresh the page
3. You should see all your files!

---

## Future Updates

After the initial push, update your repository with:

```bash
# Check status
git status

# Add changed files
git add .

# Commit changes
git commit -m "Description of changes"

# Push to GitHub
git push
```

---

## Common Commands

```bash
# Check repository status
git status

# View commit history
git log --oneline

# See what changed
git diff

# Discard changes in a file
git checkout -- filename

# Pull latest changes (when working with others)
git pull

# Create a new branch
git checkout -b feature-name

# Switch branches
git checkout main
```

---

## Troubleshooting

### "Git is not recognized"
- Git not installed or not in PATH
- Install Git and restart terminal

### "Permission denied"
- Use Personal Access Token instead of password
- Or set up SSH keys: https://docs.github.com/en/authentication/connecting-to-github-with-ssh

### "Remote already exists"
```bash
git remote remove origin
git remote add origin YOUR_REPO_URL
```

### Large files error
- Files > 100MB need Git LFS
- Or add them to .gitignore

---

## What's Included in Repository

✅ **Included:**
- Source code (frontend & backend)
- Docker configuration
- Documentation (README, guides)
- Configuration files

❌ **Excluded (.gitignore):**
- `node_modules/` - npm dependencies
- `venv/`, `__pycache__/` - Python virtual env
- `build/` - Build outputs
- `.env` - Environment variables  
- `*.db` - Database files
- IDE settings

---

## Repository Structure on GitHub

```
VEGA-SOL/
├── README.md              ← Main documentation
├── LICENSE                ← MIT License
├── .gitignore            ← Ignored files
├── docker-compose.yml    ← Docker setup
├── Dockerfile.backend    ← Backend container
├── Dockerfile.frontend   ← Frontend container
├── DOCKER_DEPLOY.md      ← Docker guide
├── app/
│   ├── backend/          ← Python API
│   └── frontend/         ← React app
└── docker/               ← Docker configs
```

---

## Next Steps

1. ✅ Install Git
2. ✅ Configure Git user
3. ✅ Initialize repository
4. ✅ Create GitHub repository
5. ✅ Push code to GitHub
6. ✅ Add repository description and topics
7. ✅ Share repository URL!

---

## Badges for README (Optional)

Once published, add to README.md:

```markdown
![GitHub Stars](https://img.shields.io/github/stars/yourusername/VEGA-SOL)
![GitHub Forks](https://img.shields.io/github/forks/yourusername/VEGA-SOL)
![GitHub Issues](https://img.shields.io/github/issues/yourusername/VEGA-SOL)
```

---

**Need Help?**
- GitHub Docs: https://docs.github.com
- Git Docs: https://git-scm.com/doc
- VEGA SOL Support: Open an issue on GitHub

**Happy Coding! 🚀**
