# 📋 University Application Setup Checklist

This document outlines everything that must be configured before a university can receive applications.

## ✅ Core Prerequisites (Required)

### 1. **University**
- [ ] University record exists in the system
- [ ] University has a unique code
- [ ] University has basic information (name, address, contact details)

**Model:** `core.models.University`

---

### 2. **University Season Name**
- [ ] At least one `UniversitySeasonName` exists (e.g., "2025/2026", "Fall 2025")
- [ ] Season name is active (`is_active=True`)
- [ ] Season type is specified (year, semester, trimester, etc.)

**Model:** `admissions.models.UniversitySeasonName`
**Relationship:** Many Intakes can use the same Season Name

**Example:**
```python
UniversitySeasonName.objects.create(
    name="2025/2026",
    season_type="year",
    is_active=True
)
```

---

### 3. **Program(s)**
- [ ] At least one Program exists for the University
- [ ] Program has:
  - [ ] Name
  - [ ] Code (unique within university)
  - [ ] Degree type (certificate, diploma, bachelor, master, phd, etc.)
  - [ ] Study mode (full_time, part_time, online, hybrid)
  - [ ] Duration (years)
  - [ ] Description
  - [ ] Requirements description
  - [ ] `is_active=True`
- [ ] Application fee is set (can be 0)

**Model:** `admissions.models.Program`
**Unique Constraint:** (university, code)

---

### 4. **Intake**
- [ ] Intake created for the University
- [ ] Intake has:
  - [ ] Name (e.g., "Fall 2025 Intake", "January 2026 Admission")
  - [ ] University (ForeignKey)
  - [ ] Season Name (ForeignKey)
  - [ ] **Timeline dates:**
    - [ ] `start_date` - When intake period begins
    - [ ] `end_date` - When intake period ends
    - [ ] `application_start_date` - **When applications open (DateTime)**
    - [ ] `application_end_date` - **When applications close (DateTime)**
    - [ ] (Optional) `registration_start_date`
    - [ ] (Optional) `registration_end_date`
    - [ ] (Optional) `classes_start_date`
    - [ ] (Optional) `classes_end_date`
  - [ ] Status set to `'open'` OR `is_active=True`
- [ ] **Critical Check:** `application_start_date <= now <= application_end_date` for applications to be accepted

**Model:** `admissions.models.Intake`
**Unique Constraint:** (university, season_name, start_date)

**Status Check Method:**
```python
intake.is_application_open()  # Returns True if applications are currently open
```

---

### 5. **Program Intake (Link Program to Intake)**
- [ ] At least one `ProgramIntake` exists linking Program to Intake
- [ ] ProgramIntake has:
  - [ ] Program (ForeignKey)
  - [ ] Intake (ForeignKey)
  - [ ] `is_active=True` ✅ **REQUIRED**
  - [ ] `is_accepting_applications=True` ✅ **REQUIRED**
  - [ ] (Optional) `max_capacity` - Maximum students for this program in this intake
  - [ ] (Optional) `application_fee` - Program-specific application fee (overrides Program.application_fee)
  - [ ] (Optional) `tuition_fee` - Program-specific tuition fee

**Model:** `admissions.models.ProgramIntake`
**Unique Constraint:** (program, intake)

**Application Open Check:**
```python
program_intake.is_application_open()  # Returns True if:
# - program_intake.is_active == True
# - program_intake.is_accepting_applications == True
# - intake.is_application_open() == True
```

---

## 🎯 Recommended Configuration

### 6. **Program Requirements** (Optional but Recommended)
Configure requirements that applicants must meet. This helps with:
- Validating applications
- Auto-processing qualified applications
- Displaying requirements to applicants

- [ ] Create `ProgramRequirement` records for each ProgramIntake
- [ ] Set requirement types:
  - [ ] Academic requirements (minimum GPA, percentage)
  - [ ] Document requirements (required documents list)
  - [ ] Age requirements (minimum/maximum age)
  - [ ] Language requirements
  - [ ] Medical requirements
  - [ ] Financial requirements
  - [ ] Other requirements
- [ ] Set priority level (mandatory, recommended, optional)

**Model:** `admissions.models.ProgramRequirement`
**Relationship:** program_intake → ProgramRequirement

**Example:**
```python
ProgramRequirement.objects.create(
    program_intake=program_intake,
    title="High School Diploma",
    requirement_type="document",
    priority_level="mandatory",
    required_documents=["transcript", "certificate"]
)
```

---

### 7. **Fee Structures** (Optional but Recommended)
Configure fees for the program intake to handle application fees and tuition.

- [ ] Create `FeeType` records (if using custom fee types)
- [ ] Create `FeeStructure` records for the Program
- [ ] Link fees to ProgramIntake via `ProgramIntakeFeeStructure`:
  - [ ] Application fee (`payment_timing='before_application'`)
  - [ ] Confirmation fee (`payment_timing='after_acceptance'`)
  - [ ] Tuition fees (`payment_timing='per_semester'` or `'per_year'`)

**Models:**
- `finance.models.FeeType`
- `finance.models.FeeStructure`
- `admissions.models.ProgramIntakeFeeStructure`

---

### 8. **Application Deadlines** (Optional but Recommended)
Set up specific deadlines for various application stages.

- [ ] Create `ApplicationDeadline` records for the Intake:
  - [ ] Application deadline
  - [ ] Document submission deadline
  - [ ] Payment deadline
  - [ ] Interview scheduling deadline
  - [ ] Enrollment deadline

**Model:** `admissions.models.ApplicationDeadline`

---

## 🔍 System Validation Checks

### When Creating an Application (Draft)
The system checks:
1. ✅ University exists
2. ✅ Program exists
3. ✅ Intake exists
4. ✅ Intake `is_application_open()` returns `True`
5. ✅ ProgramIntake exists with:
   - `is_active=True`
   - `is_accepting_applications=True`
   - Linked intake `is_application_open()==True`

### When Submitting an Application
The system additionally checks:
1. ✅ Application status is `'draft'`
2. ✅ Application completion ≥ 80%
3. ✅ Application fee is paid (`application_fee_paid=True`)
4. ✅ All required documents are uploaded (no missing documents)
5. ✅ Intake `is_application_open()` still returns `True`

**Validation in views:**
```python
# admissions/views.py:259
if not application.intake.is_application_open():
    return Response({'error': 'Application period is closed'})
```

---

## 📊 Minimum Setup Example

### Step 1: Create Season Name
```python
season = UniversitySeasonName.objects.create(
    name="2025/2026",
    season_type="year",
    is_active=True
)
```

### Step 2: Create Intake
```python
from datetime import datetime, timedelta
from django.utils import timezone

intake = Intake.objects.create(
    name="Fall 2025 Intake",
    university=university,
    season_name=season,
    start_date=datetime(2025, 9, 1).date(),
    end_date=datetime(2026, 5, 31).date(),
    application_start_date=timezone.now() - timedelta(days=1),  # Started yesterday
    application_end_date=timezone.now() + timedelta(days=30),   # Ends in 30 days
    status='open',
    is_active=True
)
```

### Step 3: Create Program (if not exists)
```python
program = Program.objects.create(
    university=university,
    name="Computer Science",
    code="CS",
    degree_type="bachelor",
    study_mode="full_time",
    duration_years=4,
    description="Bachelor of Science in Computer Science",
    requirements="High School Diploma",
    application_fee=50000,  # UGX
    is_active=True
)
```

### Step 4: Link Program to Intake
```python
program_intake = ProgramIntake.objects.create(
    program=program,
    intake=intake,
    is_active=True,                    # ✅ REQUIRED
    is_accepting_applications=True,    # ✅ REQUIRED
    max_capacity=100,
    application_fee=50000
)
```

**✅ University is now ready to receive applications!**

---

## 🚨 Common Issues & Missing Items

### Issue: "No intakes available"
**Cause:** 
- No Intake created for the university
- Intake exists but `is_active=False`
- Intake exists but `status != 'open'`

**Fix:** Create/activate Intake

---

### Issue: "Application period is closed"
**Cause:**
- `application_start_date` is in the future
- `application_end_date` is in the past
- Current time is not between start and end dates

**Fix:** Update Intake dates:
```python
intake.application_start_date = timezone.now() - timedelta(days=1)
intake.application_end_date = timezone.now() + timedelta(days=30)
intake.save()
```

---

### Issue: "Program not available for this intake"
**Cause:**
- No `ProgramIntake` linking Program to Intake
- ProgramIntake exists but `is_active=False`
- ProgramIntake exists but `is_accepting_applications=False`

**Fix:** Create/activate ProgramIntake

---

### Issue: "Cannot submit application - missing documents"
**Cause:**
- ProgramRequirement with `requirement_type='document'` exists
- Required documents not uploaded

**Fix:** Either:
1. Upload required documents
2. Remove/change document requirement to `priority_level='optional'`

---

### Issue: "Application fee not paid"
**Cause:**
- `application_fee_paid=False` on Application

**Fix:** Mark fee as paid or configure payment system

---

## 📝 Quick Setup Command

You can use the management command to set up basic data:
```bash
python manage.py setup_admissions_data --university-id=<university_id>
```

Or create a custom script to set up a complete intake:
```python
# Example setup script
from admissions.models import (
    UniversitySeasonName, Intake, Program, ProgramIntake
)
from core.models import University
from datetime import datetime, timedelta
from django.utils import timezone

def setup_intake(university_id, season_name="2025/2026"):
    university = University.objects.get(id=university_id)
    
    # Get or create season
    season, _ = UniversitySeasonName.objects.get_or_create(
        name=season_name,
        defaults={'season_type': 'year', 'is_active': True}
    )
    
    # Create intake
    intake = Intake.objects.create(
        name=f"{season_name} Intake",
        university=university,
        season_name=season,
        start_date=datetime(2025, 9, 1).date(),
        end_date=datetime(2026, 5, 31).date(),
        application_start_date=timezone.now(),
        application_end_date=timezone.now() + timedelta(days=60),
        status='open',
        is_active=True
    )
    
    # Link all active programs to intake
    for program in Program.objects.filter(university=university, is_active=True):
        ProgramIntake.objects.create(
            program=program,
            intake=intake,
            is_active=True,
            is_accepting_applications=True
        )
    
    return intake
```

---

## ✅ Final Checklist Summary

Before a university can receive applications, ensure:

1. ✅ **University** exists
2. ✅ **UniversitySeasonName** exists
3. ✅ **Intake** exists with:
   - Valid timeline dates
   - `is_active=True` OR `status='open'`
   - Current time between `application_start_date` and `application_end_date`
4. ✅ **Program** exists for the university
5. ✅ **ProgramIntake** links Program to Intake with:
   - `is_active=True`
   - `is_accepting_applications=True`
6. ✅ (Recommended) **ProgramRequirement** configured
7. ✅ (Recommended) **Fee Structures** configured
8. ✅ (Recommended) **Application Deadlines** configured

---

## 🔗 Related Models

- `core.models.University` - The university
- `admissions.models.UniversitySeasonName` - Season/term names
- `admissions.models.Intake` - Specific intake period
- `admissions.models.Program` - Academic programs
- `admissions.models.ProgramIntake` - Links programs to intakes
- `admissions.models.ProgramRequirement` - Program requirements
- `admissions.models.Application` - Applications (created by users)
- `finance.models.FeeStructure` - Fee configurations
- `admissions.models.ProgramIntakeFeeStructure` - Links fees to program intakes

---

## ⚠️ Missing Validations (Potential Issues)

### Missing Validation in Application Creation

**Current Issue:** When creating an application, the serializer does NOT validate:
1. ❌ Whether a `ProgramIntake` exists linking the Program to the Intake
2. ❌ Whether the Intake is open for applications (`intake.is_application_open()`)
3. ❌ Whether the ProgramIntake is accepting applications (`program_intake.is_application_open()`)

**Impact:** 
- Applications can be created even if:
  - The program is not linked to the intake
  - The intake period is closed
  - The program intake is not accepting applications
- These errors are only caught when trying to **submit** the application, not when **creating** it

**Recommended Fix:**
Add validation in `ApplicationCreateSerializer.validate()` method:

```python
def validate(self, data):
    # ... existing code ...
    
    # Check if ProgramIntake exists and is accepting applications
    if 'program' in data and 'intake' in data:
        from admissions.models import ProgramIntake
        
        program_intake = ProgramIntake.objects.filter(
            program=data['program'],
            intake=data['intake'],
            is_active=True
        ).first()
        
        if not program_intake:
            raise serializers.ValidationError({
                'program': 'This program is not available for the selected intake. Please ensure ProgramIntake exists.'
            })
        
        if not program_intake.is_application_open():
            if not program_intake.is_accepting_applications:
                raise serializers.ValidationError({
                    'program': 'This program is not currently accepting applications for this intake.'
                })
            if not program_intake.intake.is_application_open():
                raise serializers.ValidationError({
                    'intake': 'The application period for this intake is closed.'
                })
    
    return data
```

**Location:** `admissions/serializers.py` - `ApplicationCreateSerializer.validate()`

---

## 🔍 System Validation Checks Summary

### What IS Currently Validated:
- ✅ University exists (when creating application)
- ✅ Program exists (when creating application)
- ✅ Intake exists (when creating application)
- ✅ Intake is open when **submitting** application (`views.py:259`)
- ✅ Application status checks when submitting

### What is NOT Validated (Missing):
- ❌ ProgramIntake existence when **creating** application
- ❌ Intake `is_application_open()` when **creating** application
- ❌ ProgramIntake `is_application_open()` when **creating** application

---

**Last Updated:** Based on system analysis of `admissions/models.py`, `admissions/views.py`, and `admissions/serializers.py`

