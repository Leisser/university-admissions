# 🔒 Credentials Protection Guide

## ⚠️ CRITICAL: Protecting Your Credentials

This guide ensures your sensitive credentials never get committed to GitHub.

---

## ✅ Files Already Protected

The following files are now in `.gitignore` and **WILL NOT** be committed:

### Environment Files
- ✅ `.env` - Development environment variables
- ✅ `production.env` - Production environment variables
- ✅ `.env.*` - All environment file variations
- ✅ `*.env.local` - Local overrides

### SSL Certificates
- ✅ `nginx/ssl/*.pem` - SSL certificates
- ✅ `nginx/ssl/*.key` - Private keys
- ✅ `*.crt`, `*.cert` - Certificate files

### Database Files
- ✅ `*.sql` - Database dumps
- ✅ `dump.rdb` - Redis dumps
- ✅ `*.db`, `*.sqlite` - Database files

### Secrets & Credentials
- ✅ `secrets/` - Secrets directory
- ✅ `credentials/` - Credentials directory
- ✅ `*.key`, `*.pem` - Key files

---

## 🚨 Before Your First Commit

### Step 1: Verify .gitignore is Working

```bash
cd /Users/mc/flutterProjects/admission

# Check if sensitive files are ignored
git status --ignored | grep -E "\.env|production\.env|\.pem|ssl/"

# Should show these files as ignored
```

### Step 2: Check if Files Are Already Tracked

```bash
# Check if any sensitive files are already in git
git ls-files | grep -E "\.env$|production\.env|\.pem$|ssl/"

# If any files appear, they need to be removed from git (see below)
```

### Step 3: Remove Already-Tracked Sensitive Files (if needed)

**⚠️ If you find sensitive files already tracked, remove them immediately:**

```bash
# Remove from git (but keep local file)
git rm --cached university/production.env
git rm --cached university/.env
git rm --cached university/nginx/ssl/*.pem

# Commit the removal
git commit -m "Remove sensitive files from version control"
```

**⚠️ WARNING:** If you've already pushed to GitHub, you MUST:
1. Rotate all credentials immediately
2. Change all passwords
3. Regenerate SSL certificates
4. See "Emergency: Credentials Already on GitHub" below

---

## 📋 Pre-Commit Checklist

Before every commit, verify:

```bash
# 1. Check what will be committed
git status

# 2. Verify no sensitive files
git diff --cached --name-only | grep -E "\.env|production\.env|\.pem|ssl/|secrets/|credentials/"

# 3. If any appear, STOP and add to .gitignore
```

### ✅ Safe to Commit:
- ✅ `env_example.txt` - Example file (no real credentials)
- ✅ `.gitignore` - Ignore rules
- ✅ `docker-compose.yml` - Uses environment variables
- ✅ `settings.py` - Uses `config()` function

### ❌ NEVER Commit:
- ❌ `.env` - Real credentials
- ❌ `production.env` - Production credentials
- ❌ `nginx/ssl/*.pem` - SSL certificates
- ❌ `*.key` - Private keys
- ❌ Any file with passwords, API keys, or secrets

---

## 🔐 Best Practices

### 1. Use Environment Variables

**✅ Good:**
```python
# settings.py
SECRET_KEY = config('SECRET_KEY')  # From environment
DATABASE_URL = config('DATABASE_URL')  # From environment
```

**❌ Bad:**
```python
# settings.py
SECRET_KEY = 'hardcoded-secret-key'  # NEVER DO THIS
DATABASE_PASSWORD = 'mypassword123'  # NEVER DO THIS
```

### 2. Use .env.example Files

Create example files that show structure without real values:

```bash
# .env.example (safe to commit)
SECRET_KEY=your-secret-key-here
DATABASE_PASSWORD=your-password-here
REDIS_PASSWORD=your-redis-password
```

### 3. Use Docker Secrets (Production)

For production, use Docker secrets or environment variables:

```yaml
# docker-compose.prod.yml
services:
  db:
    environment:
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}  # From environment
```

### 4. Use GitHub Secrets (CI/CD)

If using GitHub Actions, use GitHub Secrets:

```yaml
# .github/workflows/deploy.yml
env:
  SECRET_KEY: ${{ secrets.SECRET_KEY }}
  DATABASE_PASSWORD: ${{ secrets.DATABASE_PASSWORD }}
```

---

## 🚨 Emergency: Credentials Already on GitHub

If you've already committed sensitive files:

### Immediate Actions:

1. **Rotate All Credentials:**
   ```bash
   # Generate new passwords
   openssl rand -base64 32  # For each service
   
   # Update in production.env
   POSTGRES_PASSWORD=<new_password>
   REDIS_PASSWORD=<new_password>
   SECRET_KEY=<new_secret_key>
   ```

2. **Remove from Git History:**
   ```bash
   # Remove file from all commits
   git filter-branch --force --index-filter \
     "git rm --cached --ignore-unmatch university/production.env" \
     --prune-empty --tag-name-filter cat -- --all
   
   # Force push (WARNING: This rewrites history)
   git push origin --force --all
   ```

3. **Use git-secret or BFG Repo-Cleaner:**
   ```bash
   # Install BFG
   brew install bfg  # macOS
   
   # Remove sensitive files
   bfg --delete-files production.env
   git reflog expire --expire=now --all
   git gc --prune=now --aggressive
   ```

4. **Notify Team:**
   - Inform all team members
   - Change all shared credentials
   - Review access logs

---

## 🛡️ Additional Protection

### 1. Pre-commit Hooks

Install pre-commit hooks to prevent accidental commits:

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml
cat > .pre-commit-config.yaml << EOF
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.4.0
    hooks:
      - id: detect-private-key
      - id: detect-aws-credentials
      - id: detect-secrets
EOF

# Install hooks
pre-commit install
```

### 2. GitHub Secret Scanning

GitHub automatically scans for secrets. If detected:
- You'll receive an alert
- The secret will be revoked
- You must rotate credentials immediately

### 3. Use git-secret

Encrypt sensitive files before committing:

```bash
# Install git-secret
brew install git-secret  # macOS

# Initialize
git secret init

# Add users
git secret tell user@example.com

# Encrypt file
git secret add production.env
git secret hide

# Commit encrypted file
git add production.env.secret
git commit -m "Add encrypted production.env"
```

---

## 📝 Template Files

### Create Safe Template Files

**university/.env.example:**
```bash
# Copy this file to .env and fill in real values
# DO NOT commit .env to git

SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
POSTGRES_DB=university_management
POSTGRES_USER=university_user
POSTGRES_PASSWORD=your-password-here
DATABASE_URL=postgresql://university_user:your-password-here@localhost:5432/university_management

# Redis
REDIS_PASSWORD=your-redis-password-here
REDIS_URL=redis://:your-redis-password-here@localhost:6379/0

# Email
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password-here
```

---

## ✅ Verification Commands

### Check Before Every Push:

```bash
# 1. See what will be pushed
git log origin/main..HEAD --name-only

# 2. Check for sensitive files
git log origin/main..HEAD --name-only | grep -E "\.env|production\.env|\.pem|ssl/"

# 3. If any appear, STOP and fix
```

### Regular Audit:

```bash
# Search entire git history for potential secrets
git log --all --full-history --source -- "*production.env*"
git log --all --full-history --source -- "*\.pem*"
git log --all --full-history --source -- "*password*"
```

---

## 🎯 Quick Reference

| File Type | Safe to Commit? | Action |
|-----------|----------------|--------|
| `.env` | ❌ NO | Add to .gitignore |
| `production.env` | ❌ NO | Add to .gitignore |
| `env_example.txt` | ✅ YES | Safe template |
| `*.pem` | ❌ NO | Add to .gitignore |
| `nginx/ssl/*` | ❌ NO | Add to .gitignore |
| `docker-compose.yml` | ✅ YES | Uses env vars |
| `settings.py` | ✅ YES | Uses config() |

---

## 📞 Need Help?

If you accidentally committed credentials:

1. **Immediately rotate all credentials**
2. **Remove from git history** (see above)
3. **Notify your team**
4. **Review GitHub security alerts**

---

**Remember: When in doubt, DON'T commit!**


