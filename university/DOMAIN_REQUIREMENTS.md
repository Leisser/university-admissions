# 🌐 Domain Requirements for University Management System

## Summary: **4-5 Domains Required**

Based on your system architecture, you need **4-5 domains** to run smoothly:

### ✅ **Minimum: 4 Domains** (Recommended)
1. **Backend API Domain** - Django API, Admin, Swagger, GraphQL
2. **Student Portal Domain** - Student-facing application
3. **Admin Dashboard Domain** - Administrative interface
4. **Database Admin Domain** - pgAdmin (optional but recommended)

### ➕ **Optional: 5th Domain**
5. **Faculty Portal Domain** - Faculty-facing application (currently missing)

---

## 📋 Domain Breakdown

### 1. **Backend API Domain** ✅ REQUIRED
**Current:** `admissions-api.cloudandpillar.tech`

**Services Hosted:**
- ✅ Django REST API (`/api/`)
- ✅ Django Admin Interface (`/admin/`)
- ✅ Swagger API Documentation (`/swagger/`)
- ✅ ReDoc API Documentation (`/redoc/`)
- ✅ GraphQL API (`/graphql/`)
- ✅ API Schema (`/api/schema/`)
- ✅ Health Check (`/health/`)
- ✅ Static Files (`/static/`)
- ✅ Media Files (`/media/`)

**Why Separate Domain:**
- Centralized API access
- Better security isolation
- Easier CORS management
- Clean API documentation access

**Nginx Configuration:**
```nginx
server_name admissions-api.cloudandpillar.tech;
```

---

### 2. **Student Portal Domain** ✅ REQUIRED
**Current:** `students.cloudandpillar.tech`

**Services Hosted:**
- ✅ Student Portal Frontend (Vue.js)
- ✅ Student login and authentication
- ✅ Application management
- ✅ Academic records
- ✅ Course enrollment
- ✅ Grades and transcripts

**Why Separate Domain:**
- Better user experience (clean URL)
- Easier branding
- Separate SSL certificate
- Independent scaling

**Nginx Configuration:**
```nginx
server_name students.cloudandpillar.tech;
```

---

### 3. **Admin Dashboard Domain** ✅ REQUIRED
**Current:** `admissions-admin.cloudandpillar.tech`

**Services Hosted:**
- ✅ Admin Dashboard Frontend (Vue.js)
- ✅ Staff/Admin login
- ✅ University management
- ✅ Application processing
- ✅ User management
- ✅ Analytics and reporting

**Why Separate Domain:**
- Security isolation from student portal
- Professional admin interface
- Separate access controls
- Better organization

**Nginx Configuration:**
```nginx
server_name admissions-admin.cloudandpillar.tech;
```

---

### 4. **Database Admin Domain** ⚠️ OPTIONAL (Recommended)
**Current:** `admissions-db.cloudandpillar.tech`

**Services Hosted:**
- ✅ pgAdmin interface
- ✅ Database management
- ✅ Query execution
- ✅ Database monitoring

**Why Separate Domain:**
- Security (not publicly accessible)
- Internal tool access
- Better organization
- Can be restricted by IP

**Nginx Configuration:**
```nginx
server_name admissions-db.cloudandpillar.tech;
```

**⚠️ Security Note:** This should be restricted to internal IPs only in production!

---

### 5. **Faculty Portal Domain** ❌ MISSING (Recommended)
**Current:** Not configured

**Services Hosted:**
- ✅ Faculty Portal Frontend (Vue.js)
- ✅ Faculty login
- ✅ Course management
- ✅ Grade submission
- ✅ Student roster management
- ✅ Academic calendar

**Why Separate Domain:**
- Better user experience for faculty
- Separate from admin dashboard
- Independent authentication
- Clean URL structure

**Recommended Domain:** `faculty.cloudandpillar.tech` or `faculty-portal.cloudandpillar.tech`

**Nginx Configuration Needed:**
```nginx
server {
    listen 443 ssl http2;
    server_name faculty.cloudandpillar.tech;
    
    location / {
        proxy_pass http://faculty_portal_frontend;
        # ... proxy settings
    }
}
```

---

## 🎯 Current Configuration Status

### ✅ Configured Domains (4)
1. ✅ `admissions-api.cloudandpillar.tech` - Backend API
2. ✅ `students.cloudandpillar.tech` - Student Portal
3. ✅ `admissions-admin.cloudandpillar.tech` - Admin Dashboard
4. ✅ `admissions-db.cloudandpillar.tech` - Database Admin

### ❌ Missing Domain (1)
5. ❌ Faculty Portal - **NOT CONFIGURED**

---

## 📊 Domain Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    DNS Configuration                     │
└─────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐    ┌──────────────┐    ┌──────────────┐
│   Student    │    │    Admin     │    │    Faculty   │
│   Portal     │    │   Dashboard  │    │    Portal    │
│              │    │              │    │              │
│ students.    │    │admissions-   │    │ faculty.     │
│ cloudand...  │    │admin.cloud...│    │ cloudand...  │
└──────┬───────┘    └──────┬───────┘    └──────┬───────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
                           ▼
              ┌──────────────────────┐
              │   Backend API       │
              │   admissions-api.    │
              │   cloudandpillar... │
              │                      │
              │  • REST API          │
              │  • GraphQL           │
              │  • Django Admin      │
              │  • Swagger/ReDoc     │
              └──────────────────────┘
```

---

## 🔧 Configuration Updates Needed

### 1. Add Faculty Portal Domain

**Update `production.env`:**
```bash
# Add to ALLOWED_HOSTS
ALLOWED_HOSTS=admissions-api.cloudandpillar.tech,students.cloudandpillar.tech,admissions-admin.cloudandpillar.tech,admissions-db.cloudandpillar.tech,faculty.cloudandpillar.tech,159.89.147.185,localhost

# Add to CORS_ALLOWED_ORIGINS
CORS_ALLOWED_ORIGINS=https://students.cloudandpillar.tech,https://admissions-admin.cloudandpillar.tech,https://admissions-api.cloudandpillar.tech,https://faculty.cloudandpillar.tech
```

**Update `nginx/nginx.prod.conf`:**
Add new server block for faculty portal (see example below)

**Update `docker-compose.prod.yml`:**
Ensure faculty_portal service is included

---

## 📝 Complete Domain List

### Production Domains (Recommended)

| # | Domain | Service | Required | Status |
|---|--------|---------|----------|--------|
| 1 | `admissions-api.cloudandpillar.tech` | Backend API, Admin, Swagger, GraphQL | ✅ Yes | ✅ Configured |
| 2 | `students.cloudandpillar.tech` | Student Portal | ✅ Yes | ✅ Configured |
| 3 | `admissions-admin.cloudandpillar.tech` | Admin Dashboard | ✅ Yes | ✅ Configured |
| 4 | `admissions-db.cloudandpillar.tech` | Database Admin (pgAdmin) | ⚠️ Optional | ✅ Configured |
| 5 | `faculty.cloudandpillar.tech` | Faculty Portal | ⚠️ Recommended | ❌ Missing |

---

## 🎯 Minimum vs Recommended

### **Minimum Setup (3 Domains)**
If you want to minimize domains, you can combine:

1. **Backend API** - `admissions-api.cloudandpillar.tech`
   - API, Admin, Swagger, GraphQL

2. **Student Portal** - `students.cloudandpillar.tech`
   - Student application

3. **Admin Dashboard** - `admissions-admin.cloudandpillar.tech`
   - Admin interface (can also serve faculty portal at `/faculty/`)

**⚠️ Not Recommended:** Combining student and admin portals on same domain for security reasons.

### **Recommended Setup (4-5 Domains)**
1. Backend API
2. Student Portal
3. Admin Dashboard
4. Faculty Portal (separate)
5. Database Admin (optional, can be IP-restricted)

---

## 🔐 Security Considerations

### Domain Isolation Benefits:
- ✅ Separate SSL certificates
- ✅ Independent CORS policies
- ✅ Better access control
- ✅ Easier to restrict access
- ✅ Cleaner security boundaries

### Recommended Restrictions:
- **Database Admin** (`admissions-db`): Restrict to internal IPs only
- **Backend API**: Rate limit public endpoints
- **Admin Dashboard**: Consider IP whitelisting
- **Faculty Portal**: Can be IP-restricted if needed

---

## 📋 DNS Configuration Checklist

For each domain, you need:

- [ ] A record pointing to your server IP
- [ ] SSL certificate (Let's Encrypt recommended)
- [ ] Nginx server block configuration
- [ ] CORS configuration in Django settings
- [ ] ALLOWED_HOSTS in Django settings
- [ ] Frontend environment variables (VITE_API_URL)

---

## 🚀 Quick Setup Guide

### Step 1: Configure DNS
```bash
# Add DNS A records for all domains
admissions-api.cloudandpillar.tech    A   159.89.147.185
students.cloudandpillar.tech          A   159.89.147.185
admissions-admin.cloudandpillar.tech  A   159.89.147.185
admissions-db.cloudandpillar.tech     A   159.89.147.185
faculty.cloudandpillar.tech           A   159.89.147.185  # Add this
```

### Step 2: Generate SSL Certificates
```bash
# Using Let's Encrypt
certbot certonly --nginx -d admissions-api.cloudandpillar.tech
certbot certonly --nginx -d students.cloudandpillar.tech
certbot certonly --nginx -d admissions-admin.cloudandpillar.tech
certbot certonly --nginx -d admissions-db.cloudandpillar.tech
certbot certonly --nginx -d faculty.cloudandpillar.tech
```

### Step 3: Update Configuration Files
- Update `production.env` with new domain
- Update `nginx/nginx.prod.conf` with faculty portal server block
- Update CORS settings

---

## ✅ Summary

**Answer: You need 4-5 domains:**

1. ✅ **Backend API** - Required (handles API, Admin, Swagger, GraphQL)
2. ✅ **Student Portal** - Required
3. ✅ **Admin Dashboard** - Required
4. ⚠️ **Database Admin** - Optional (can be IP-restricted)
5. ❌ **Faculty Portal** - Recommended (currently missing)

**GraphQL does NOT need a separate domain** - it's served from the backend API domain at `/graphql/`

**Current Status:** 4 domains configured, 1 missing (Faculty Portal)

---

## 🔧 Next Steps

1. **Add Faculty Portal Domain** (if you have faculty users)
2. **Configure DNS** for all domains
3. **Set up SSL certificates** for all domains
4. **Update nginx configuration** to include faculty portal
5. **Update Django settings** with new domain in ALLOWED_HOSTS and CORS


