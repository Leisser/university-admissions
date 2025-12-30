# Deployment Plan - Authentication Fixes

## 📦 Changes to Deploy

### Authentication Fix Files (Priority 1 - Critical)
1. **Dashboard**:
   - `dashboard/src/stores/auth.js` - Session-based auth handling
   - `dashboard/src/services/api.js` - API interceptor updates
   - `dashboard/src/views/Login.vue` - Login component updates

2. **Student Portal**:
   - `studentportal/src/stores/auth.js` - Updated to use sessionless endpoints
   - `studentportal/src/services/api.js` - Updated API endpoints and interceptors
   
3. **Faculty Portal**:
   - `facultyportal/src/stores/auth.js` - Updated to use sessionless endpoints
   - `facultyportal/src/views/Login.vue` - Updated login endpoint

4. **Backend**:
   - `core/middleware.py` - CSRF exemption for sessionless login

### Documentation Files (Optional)
- `AUTHENTICATION_FIX_SUMMARY.md` - Summary of fixes
- `PROJECT_ANALYSIS.md` - Project analysis

---

## 🚀 Deployment Options

### Option 1: GitHub Actions (Recommended)
**Automated deployment when code is pushed to `main` branch**

**Steps**:
1. Commit the authentication fix files
2. Push to GitHub (`git push origin main`)
3. GitHub Actions will automatically deploy to production server

**Pros**:
- ✅ Automated and reliable
- ✅ Runs tests and health checks
- ✅ Rollback capability via Git

**Cons**:
- ⚠️ Requires GitHub access
- ⚠️ May take 5-10 minutes

### Option 2: Direct SSH Deployment
**Manual deployment using SSH script**

**Steps**:
1. Commit the authentication fix files
2. Run: `./deploy_to_server.sh`
3. Script will upload and deploy to server

**Pros**:
- ✅ Fast deployment
- ✅ Full control over process
- ✅ Can see real-time logs

**Cons**:
- ⚠️ Requires SSH access to server
- ⚠️ Manual process

### Option 3: Manual Server Deployment
**SSH into server and deploy manually**

**Steps**:
1. Commit the authentication fix files
2. Push to GitHub
3. SSH into production server
4. Run deployment commands manually

---

## 📋 Pre-Deployment Checklist

- [ ] All authentication fixes are committed
- [ ] Code has been tested locally
- [ ] Backup database (recommended)
- [ ] Check production.env file is correct
- [ ] Verify server has enough disk space
- [ ] Ensure Docker is running on server

---

## 🔄 Deployment Steps (If Using Option 1 - GitHub Actions)

```bash
# 1. Stage authentication fix files
git add dashboard/src/stores/auth.js
git add dashboard/src/services/api.js  
git add dashboard/src/views/Login.vue
git add studentportal/src/stores/auth.js
git add studentportal/src/services/api.js
git add facultyportal/src/stores/auth.js
git add facultyportal/src/views/Login.vue
git add core/middleware.py

# 2. Commit changes
git commit -m "Fix: Update all frontends to use sessionless authentication endpoints

- Dashboard: Already using sessionless endpoints (verified)
- Student Portal: Changed from /api/auth/login/ to /api/sessionless/login/
- Faculty Portal: Changed from /api/auth/login/ to /api/sessionless/login/
- Updated API interceptors to handle session-based auth correctly
- Fixed isAuthenticated computed properties to handle session-based tokens
- All three portals now use consistent authentication flow"

# 3. Push to trigger deployment
git push origin main
```

---

## 🔄 Deployment Steps (If Using Option 2 - Direct SSH)

```bash
# 1. Stage and commit files (same as above)
# 2. Run deployment script
./deploy_to_server.sh
```

---

## ✅ Post-Deployment Verification

After deployment, verify:

1. **Dashboard** (`http://admissions-admin.cloudandpillar.tech/`):
   - [ ] Can login with credentials
   - [ ] Redirects to account-selection
   - [ ] Can access dashboard

2. **Student Portal** (`http://students.cloudandpillar.tech/`):
   - [ ] Can login with credentials
   - [ ] Redirects to dashboard
   - [ ] Session persists

3. **Faculty Portal** (`http://faculty.cloudandpillar.tech/` or similar):
   - [ ] Can login with credentials
   - [ ] Redirects to dashboard
   - [ ] Faculty profile check works

4. **Check Logs**:
   ```bash
   # On server, check for errors
   docker-compose -f docker-compose.prod.yml logs web --tail=100 | grep -i error
   ```

---

## ⚠️ Rollback Plan (If Needed)

If deployment causes issues:

1. **Quick Rollback via Git**:
   ```bash
   git revert <commit-hash>
   git push origin main
   ```

2. **Manual Rollback**:
   ```bash
   # SSH into server
   cd /opt/university-management
   git reset --hard HEAD~1
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

---

## 📞 Support

If deployment fails:
1. Check GitHub Actions logs (if using Option 1)
2. Check server logs: `docker-compose -f docker-compose.prod.yml logs`
3. Check server disk space: `df -h`
4. Verify Docker is running: `docker ps`

---

**Ready to deploy?** Choose an option and proceed!

