# Faculty Management Guide

## How Faculties Are Created

There are **three main ways** to create faculty members in the system:

### 1. **Via Dashboard UI (Primary Method)**

**Location:** `dashboard/src/views/Faculty.vue`

**Steps:**
1. Navigate to **Dashboard → Academic Management → Faculty**
2. Click the **"Add Faculty Member"** button
3. Fill out the form with:
   - Personal information (first name, last name, email)
   - Academic credentials (highest degree, degree field, year)
   - Employment details (type, hire date, rank, status)
   - Office location (building, office number)
4. **Assign to Department(s):**
   - Select a **School**
   - Select a **Department** within that school
   - Choose appointment type (Primary, Joint, Courtesy, Affiliate)
   - Set percentage (default 100%)
   - Set start date
5. Click **"Create Faculty"**

**What Happens:**
- The system automatically creates a **User account** if one doesn't exist with that email
- Creates the **Faculty profile** linked to the user
- Auto-generates a **Faculty ID** (format: `FAC####`) if not provided
- Creates **FacultyAppointment(s)** linking the faculty to department(s)

**API Endpoint Used:**
- `POST /api/academics/v1/faculty/`

**Backend Processing:**
The `FacultySerializer.create()` method in `academics/api/serializers_enhanced.py`:
1. Checks if user exists by email or user_id
2. Creates new user if needed (default password: `TempPassword123!`)
3. Generates unique faculty_id if not provided
4. Creates Faculty record linked to the user

---

### 2. **Via Management Command (Seed Data)**

**Location:** `academics/management/commands/seed_faculty.py`

**Command:**
```bash
python manage.py seed_faculty
# or via Docker:
docker-compose exec web python manage.py seed_faculty
```

**What It Does:**
- Creates **9 faculty ranks** (if they don't exist):
  - Instructor
  - Lecturer
  - Assistant Professor
  - Associate Professor
  - Professor
  - Distinguished Professor
  - Professor Emeritus
  - Adjunct Faculty
  - Visiting Faculty
- Creates **sample faculty members** with:
  - User accounts
  - Faculty profiles
  - Appointments to random departments

**Use Cases:**
- Initial data seeding
- Testing and development
- Bulk faculty creation

---

### 3. **Via Django Admin or Direct API**

**Django Admin:**
- Navigate to `/admin/academics/faculty/`
- Click "Add Faculty Member"
- Fill in required fields including User relationship

**Direct API Call:**
```bash
POST /api/academics/v1/faculty/
Content-Type: application/json

{
  "email_input": "new.faculty@university.edu",
  "first_name_input": "New",
  "last_name_input": "Faculty",
  "first_name": "New",
  "last_name": "Faculty",
  "email": "new.faculty@university.edu",
  "current_rank": "<rank_uuid>",
  "employment_type": "full_time",
  "hire_date": "2024-01-01",
  "status": "active",
  ...
}
```

---

## Where Faculties Are Displayed

### 1. **Main Dashboard - Faculty Management Page**

**Location:** `/dashboard/faculty`  
**File:** `dashboard/src/views/Faculty.vue`

**Features:**
- **Table View** showing all faculty members with columns:
  - Faculty ID
  - Name (with avatar initials)
  - Email
  - Current Rank
  - Assigned Departments
  - Employment Type
  - Status (Active, On Leave, etc.)
- **Actions:**
  - View faculty details
  - Edit faculty information
  - Refresh list
  - Create new faculty

**Data Loading:**
```javascript
// Fetches from:
GET /api/academics/v1/faculty/
GET /api/academics/v1/faculty/{id}/appointments/
```

**Navigation Path:**
```
Dashboard → Sidebar → Academic Management → Faculty
```

**Route Definition:**
```javascript:67:69:dashboard/src/router/index.js
path: 'faculty',
name: 'Faculty',
component: () => import('@/views/Faculty.vue')
```

---

### 2. **Academic Management Hub**

**Location:** `/dashboard/academic-hub`  
**File:** `dashboard/src/views/AcademicManagementHub.vue`

**Display:**
- Shows **total faculty count** in statistics
- Quick access card for "Faculty Management"
- Links to the main faculty page

**Statistics Shown:**
- Total Faculty: Number of active faculty members

---

### 3. **Department Details (Future Enhancement)**

**Potential Location:** `/dashboard/departments/{id}`

The `DepartmentViewSet` has an action endpoint:
```python
GET /api/academics/v1/departments/{id}/faculty/
```
This returns all faculty appointments for a specific department.

---

## Faculty Data Structure

### Core Faculty Model
**Location:** `academics/models/organization.py`

**Key Fields:**
- `user` - OneToOne link to User account
- `faculty_id` - Unique identifier (e.g., FAC1234)
- `first_name`, `last_name`, `email`
- `current_rank` - ForeignKey to FacultyRank
- `employment_type` - full_time, part_time, adjunct, etc.
- `status` - active, on_leave, sabbatical, retired, inactive
- `hire_date`, `is_tenured`
- `is_active` - Boolean flag

### Faculty Appointments
**Location:** `academics/models/organization.py` - `FacultyAppointment` model

**Purpose:** Links faculty to departments within schools

**Fields:**
- `faculty` - ForeignKey to Faculty
- `department` - ForeignKey to Department
- `appointment_type` - primary, joint, courtesy, affiliate
- `percentage` - 0-100% allocation
- `start_date`, `end_date`
- `is_active` - Boolean flag

**Relationship Hierarchy:**
```
University
  └── School
      └── Department
          └── FacultyAppointment
              └── Faculty
                  └── User
```

---

## API Endpoints

### Faculty Management
- `GET /api/academics/v1/faculty/` - List all faculty
- `POST /api/academics/v1/faculty/` - Create new faculty
- `GET /api/academics/v1/faculty/{id}/` - Get faculty details
- `PATCH /api/academics/v1/faculty/{id}/` - Update faculty
- `DELETE /api/academics/v1/faculty/{id}/` - Delete faculty

### Faculty Appointments
- `GET /api/academics/v1/faculty/{id}/appointments/` - Get faculty's appointments
- `POST /api/academics/v1/faculty-appointments/` - Create appointment
- `GET /api/academics/v1/departments/{id}/faculty/` - Get department's faculty

### Faculty Ranks
- `GET /api/academics/v1/faculty-ranks/` - List all ranks
- `POST /api/academics/v1/faculty-ranks/` - Create rank

---

## Key Files Reference

### Frontend
- **Main View:** `dashboard/src/views/Faculty.vue`
- **Router:** `dashboard/src/router/index.js` (line 67-69)
- **Navigation:** `dashboard/src/components/layout/Sidebar.vue`

### Backend
- **Models:** `academics/models/organization.py`
  - `Faculty` class (line 139-225)
  - `FacultyRank` class (line 97-136)
  - `FacultyAppointment` class (line 228-266)
  
- **Serializers:** `academics/api/serializers_enhanced.py`
  - `FacultySerializer` (line 368-475)
  - `FacultyAppointmentSerializer` (line 478-505)
  
- **ViewSets:** `academics/api/viewsets_enhanced.py`
  - `FacultyViewSet` (line 90-132)
  - `FacultyRankViewSet` (line 80-87)
  - `FacultyAppointmentViewSet` (line 135-142)
  
- **URLs:** `academics/api/urls_v1.py`
  - Faculty routes registered (line 18, 20)

### Management Commands
- **Seed Command:** `academics/management/commands/seed_faculty.py`

---

## Workflow Summary

### Creating a Faculty Member via UI:

1. **Navigate** → Dashboard → Academic Management → Faculty
2. **Click** → "Add Faculty Member" button
3. **Fill Form** → Personal info, credentials, employment details
4. **Assign Departments** → Select school → department → appointment type
5. **Submit** → System creates user account and faculty profile automatically
6. **Result** → Faculty appears in the table with department assignments

### Viewing Faculties:

1. **Navigate** → Dashboard → Academic Management → Faculty
2. **View Table** → All faculty with departments, ranks, status
3. **Click Edit** → Modify faculty information
4. **See Departments** → View which departments each faculty is assigned to

---

## Notes

- **User Account Creation:** When creating faculty via the UI, a user account is automatically created if one doesn't exist with the provided email
- **Default Password:** New user accounts get password `TempPassword123!` - should be changed
- **Faculty ID:** Auto-generated in format `FAC####` if not provided
- **Multiple Appointments:** Faculty can have multiple appointments to different departments
- **Active Status:** Both Faculty and FacultyAppointment have `is_active` flags for soft deletes


