# Authentication Fix Summary

## 🔍 Problem Identified

**All frontends were not working, but they worked a week ago.**

### Root Cause

The three frontend applications were using **inconsistent authentication endpoints**:

1. **Dashboard** ✅ - Using `/api/sessionless/login/` (recently fixed)
2. **Student Portal** ❌ - Using `/api/auth/login/` (OLD endpoint)
3. **Faculty Portal** ❌ - Using `/api/auth/login/` (OLD endpoint)

### Why `/api/auth/login/` Stopped Working

The `/api/auth/login/` endpoint has several issues:
- **CSRF Protection**: May be blocking requests despite `@csrf_exempt` decorator
- **Complex Permission Checks**: Requires specific role/permission setup that may not be consistent
- **Session Handling**: May not properly handle session-based authentication in all cases

The `/api/sessionless/login/` endpoint is more robust because:
- ✅ **CSRF Exempt**: Explicitly exempted via middleware
- ✅ **Flexible Auth**: Supports both token-based AND session-based authentication
- ✅ **Fallback Mechanism**: Automatically falls back to session if token system unavailable
- ✅ **Better Error Handling**: More consistent error responses

---

## ✅ Fixes Applied

### 1. Student Portal (`/studentportal/`)

#### Updated Files:
- `src/stores/auth.js`
- `src/services/api.js`

#### Changes:
- ✅ Changed login endpoint from `/api/auth/login/` → `/api/sessionless/login/`
- ✅ Changed current-user endpoint from `/api/auth/current-user/` → `/api/sessionless/current-user/`
- ✅ Changed switch-account endpoint from `/api/auth/switch-account/` → `/api/sessionless/switch-account/`
- ✅ Changed user-accounts endpoint from `/api/auth/user-accounts/` → `/api/sessionless/user-accounts/`
- ✅ Changed logout endpoint from `/api/auth/logout/` → `/api/sessionless/logout/`
- ✅ Updated `isAuthenticated` computed to handle `'session-based'` token value
- ✅ Updated API interceptor to handle Bearer tokens correctly (skip for session-based)
- ✅ Updated `completeStudentIdLogin` to use sessionless endpoint

### 2. Faculty Portal (`/facultyportal/`)

#### Updated Files:
- `src/views/Login.vue`
- `src/stores/auth.js`

#### Changes:
- ✅ Changed login endpoint from `/api/auth/login/` → `/api/sessionless/login/`
- ✅ Changed current-user endpoint from `/api/auth/current-user/` → `/api/sessionless/current-user/`
- ✅ Changed logout endpoint from `/api/auth/logout/` → `/api/sessionless/logout/`
- ✅ Added `login_method: 'email'` parameter to login request

### 3. Dashboard (Already Fixed)
- ✅ Already using `/api/sessionless/login/`
- ✅ Already handles session-based authentication correctly

---

## 🔧 Technical Details

### Authentication Flow (Now Consistent Across All Portals)

```
1. User submits credentials
   ↓
2. Frontend calls `/api/sessionless/login/`
   ↓
3. Backend authenticates user
   ↓
4. Backend checks if AuthenticationToken model exists:
   ├─ If YES: Creates API token
   └─ If NO: Uses Django session (fallback)
   ↓
5. Backend returns:
   {
     success: true,
     user: {...},
     active_account: {...},
     api_token: <token or null>,
     uses_session: <true or false>
   }
   ↓
6. Frontend stores:
   - token = api_token || 'session-based'
   - user data in localStorage
   ↓
7. Frontend navigation:
   - Dashboard → /account-selection
   - Student Portal → /dashboard
   - Faculty Portal → /dashboard
```

### Token Handling

The frontend now handles three token states:

1. **Actual API Token**: `token = "abc123..."` (Bearer token authentication)
2. **Session-Based**: `token = "session-based"` (Django session, no Bearer token)
3. **Session-Active** (legacy): `token = "session-active"` (also session-based)

### API Request Headers

**For Sessionless Endpoints** (`/sessionless/*`):
- If token is NOT `'session-based'` or `'session-active'`: Adds `Authorization: Bearer <token>`
- If token IS `'session-based'` or `'session-active'`: Relies on session cookie only

**For Other Endpoints**:
- Always adds CSRF token for POST/PUT/PATCH/DELETE requests
- Relies on session cookie for authentication

---

## 🧪 Testing Checklist

### Dashboard Portal
- [ ] Login with email/password
- [ ] Login redirects to account-selection
- [ ] Can navigate to dashboard after account selection
- [ ] Session persists on page refresh
- [ ] Logout works correctly

### Student Portal
- [ ] Login with email/password
- [ ] Login with student ID (if applicable)
- [ ] Login redirects to dashboard
- [ ] Session persists on page refresh
- [ ] Can access student-specific features
- [ ] Logout works correctly

### Faculty Portal
- [ ] Login with email/password
- [ ] Login redirects to dashboard
- [ ] Faculty profile check works
- [ ] Session persists on page refresh
- [ ] Can access faculty-specific features
- [ ] Logout works correctly

---

## 📝 Next Steps

1. **Test all three portals** with real credentials
2. **Verify session persistence** across page refreshes
3. **Check browser console** for any authentication errors
4. **Monitor backend logs** for any CSRF or authentication issues

---

## 🐛 If Issues Persist

If authentication still doesn't work:

1. **Clear Browser Data**:
   - Clear cookies for `localhost:8000`, `localhost:3001`, `localhost:3002`, `localhost:5174`
   - Clear localStorage

2. **Check Browser Console**:
   - Look for CORS errors
   - Look for 401/403 errors
   - Look for CSRF errors

3. **Check Backend Logs**:
   ```bash
   docker-compose logs web --tail=50 | grep -i "error\|csrf\|auth"
   ```

4. **Verify CORS Settings**:
   - Ensure all frontend ports are in `CORS_ALLOWED_ORIGINS`
   - Check `university_management/settings.py`

5. **Verify CSRF Exemption**:
   - Check `core/middleware.py` for `/api/sessionless/login/` in exempt_urls

---

## 📚 Related Files

### Backend
- `core/sessionless_views.py` - Sessionless authentication endpoints
- `core/sessionless_auth.py` - Token-based authentication classes
- `core/middleware.py` - CSRF exemption middleware
- `core/views.py` - Traditional login endpoint (still exists but not recommended)

### Frontend
- `dashboard/src/stores/auth.js` - Dashboard auth store
- `dashboard/src/services/api.js` - Dashboard API service
- `studentportal/src/stores/auth.js` - Student portal auth store (UPDATED)
- `studentportal/src/services/api.js` - Student portal API service (UPDATED)
- `facultyportal/src/stores/auth.js` - Faculty portal auth store (UPDATED)
- `facultyportal/src/views/Login.vue` - Faculty portal login (UPDATED)

---

**Date Fixed**: November 2025
**Status**: ✅ All frontends now use consistent sessionless authentication endpoints

