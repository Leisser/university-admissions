# Fee Structure System Analysis

## Overview

This document provides a comprehensive analysis of the Fee Types, Fee Structures, and Program Intake Fee Structures system, including their relationships, validations, and identified gaps.

---

## 1. Fee Types (`finance/models.py`)

### Structure

```python
FeeType
├── university (ForeignKey)
├── code (CharField, max=50)
├── name (CharField, max=200)
├── description (TextField, optional)
├── is_mandatory (Boolean, default=True)
├── is_active (Boolean, default=True)
└── timestamps
```

### Key Characteristics

- **Unique Constraint**: `(university, code)` - ensures unique fee type codes per university
- **Default Fee Types**: System can auto-create 12 default fee types (TUITION, REG, LIB, etc.)
- **Validation**: Code is automatically uppercased in serializer

### Current Validations

✅ **FeeTypeSerializer** (`finance/serializers.py:30-36`):
- Validates code uniqueness within university
- Auto-uppercases code

### Missing Validations

❌ **Model-level validation**:
- No validation that `code` is not empty
- No validation that `name` is not empty
- No check if fee type is in use before deactivating/deleting

---

## 2. Fee Structures (`finance/models.py`)

### Structure

```python
FeeStructure
├── university (ForeignKey)
├── program (ForeignKey to Program)
├── academic_year (CharField, max=20)
├── fee_type (ForeignKey to FeeType)
├── fee_name (CharField, max=200)
├── amount (DecimalField, max_digits=10, decimal_places=2)
├── currency (CharField, max=3, default='UGX')
├── payment_frequency (CharField, choices)
├── due_date (DateField, optional)
├── late_fee_amount (DecimalField, default=0.00)
├── late_fee_percentage (DecimalField, default=0.00)
├── is_mandatory (Boolean, default=True)
├── is_active (Boolean, default=True)
└── timestamps
```

### Key Characteristics

- **Unique Constraint**: `(university, program, academic_year, fee_type)` - prevents duplicate fee structures
- **Relationship**: Links `FeeType` → `Program` → `University` with academic year
- **Late Fee Calculation**: Supports both fixed amount and percentage-based late fees

### Current Validations

✅ **Model-level**:
- `amount >= 0` (MinValueValidator)
- `late_fee_amount >= 0` (MinValueValidator)
- `late_fee_percentage` between 0-100 (MinValueValidator, MaxValueValidator)

### Missing Validations

❌ **FeeStructureSerializer** - No `validate()` method:
- No validation that `fee_type` belongs to the same `university`
- No validation that `program` belongs to the same `university`
- No validation that `academic_year` format is correct (e.g., "2024/2025")
- No validation that `due_date` is in the future (for new structures)
- No validation that `currency` is a valid 3-letter code
- No validation that `fee_type.university` matches `university`
- No validation that `program.university` matches `university`

❌ **Relationship validation**:
- FeeStructure can be created with mismatched universities (FeeType, Program, University)

---

## 3. Program Intake Fee Structures (`admissions/models.py`)

### Structure

```python
ProgramIntakeFeeStructure
├── program_intake (ForeignKey to ProgramIntake)
├── fee_structure (ForeignKey to FeeStructure)
├── payment_timing (CharField, choices)
├── is_mandatory (Boolean, default=True)
├── is_waivable (Boolean, default=False)
├── waiver_conditions (TextField, optional)
├── amount_override (DecimalField, optional)
├── discount_percentage (DecimalField, 0-100)
├── due_date_override (DateField, optional)
├── grace_period_days (IntegerField, default=0)
├── is_active (Boolean, default=True)
└── timestamps
```

### Key Characteristics

- **Unique Constraint**: `(program_intake, fee_structure)` - prevents duplicate assignments
- **Flexibility**: Allows amount overrides and discounts per program intake
- **Payment Timing**: Supports 7 different payment timing options
- **Effective Amount Calculation**: Returns amount after discounts and overrides

### Current Validations

✅ **Model-level**:
- `discount_percentage` between 0-100 (MinValueValidator, MaxValueValidator)
- ✅ **ProgramIntakeSerializer** (`admissions/serializers.py:742-768`):
  - Validates `max_capacity > 0`
  - Validates `current_enrollment <= max_capacity`
  - Validates `application_fee >= 0` and `tuition_fee >= 0`

### Missing Validations

❌ **ProgramIntakeFeeStructureSerializer** - No `validate()` method:
- No validation that `fee_structure.program` matches `program_intake.program`
- No validation that `fee_structure.university` matches `program_intake.intake.university`
- No validation that `fee_structure.academic_year` aligns with `program_intake.intake`
- No validation that `amount_override >= 0` if provided
- No validation that `due_date_override` aligns with intake dates
- No validation that `grace_period_days >= 0`

❌ **Relationship validation**:
- ProgramIntakeFeeStructure can link FeeStructures from different programs/universities

---

## 4. Relationship Diagram

```
University
    ├── FeeType (1:N)
    │   └── FeeStructure (1:N)
    │       └── ProgramIntakeFeeStructure (1:N)
    │           └── ProgramIntake (N:1)
    │               ├── Intake (N:1)
    │               └── Program (N:1)
    └── Program (1:N)
        └── FeeStructure (1:N)
            └── ProgramIntakeFeeStructure (1:N)
```

### Relationship Flow

1. **University** creates **FeeType**s (e.g., "Tuition", "Registration")
2. **University** creates **Program**s
3. **FeeStructure** links:
   - `FeeType` (what kind of fee)
   - `Program` (which program)
   - `academic_year` (when)
4. **ProgramIntake** links `Program` + `Intake`
5. **ProgramIntakeFeeStructure** links:
   - `ProgramIntake` (which program-intake)
   - `FeeStructure` (which fee structure to apply)
   - Adds program-intake-specific overrides (amount, due date, discounts)

---

## 5. Identified Issues & Gaps

### Critical Issues

#### Issue 1: University Mismatch Validation Missing
**Problem**: No validation ensures FeeStructure's university matches its FeeType and Program universities.

**Example Scenario**:
- University A creates FeeType "TUITION"
- University B creates Program "Computer Science"
- System allows creating FeeStructure linking University A's FeeType with University B's Program

**Impact**: Data integrity violation, incorrect fee calculations

**Location**: `finance/serializers.py` - `FeeStructureSerializer`

#### Issue 2: Program Intake Fee Structure Mismatch
**Problem**: No validation ensures ProgramIntakeFeeStructure's FeeStructure matches the ProgramIntake's Program.

**Example Scenario**:
- ProgramIntake links: Program "Computer Science" + Intake "2025/2026"
- FeeStructure exists for: Program "Business" + FeeType "Tuition"
- System allows linking them

**Impact**: Students charged wrong fees, billing errors

**Location**: `admissions/serializers.py` - `ProgramIntakeFeeStructureSerializer`

#### Issue 3: Academic Year Misalignment
**Problem**: No validation that FeeStructure's `academic_year` aligns with Intake's season.

**Impact**: Fees may be applied to wrong academic periods

#### Issue 4: Date Validation Missing
**Problem**: No validation that `due_date` and `due_date_override` are logical relative to intake dates.

**Expected**: `due_date_override` should be within the intake's application period or enrollment period.

---

## 6. Missing Business Logic Validations

### FeeStructure Validations Needed

1. ✅ Amount validation (already exists)
2. ❌ University consistency check
3. ❌ Academic year format validation
4. ❌ Currency code validation
5. ❌ Due date validation (should be after creation date for new structures)

### ProgramIntakeFeeStructure Validations Needed

1. ❌ Program consistency check
2. ❌ University consistency check
3. ❌ Academic year alignment
4. ❌ Amount override validation
5. ❌ Due date override validation (within intake period)
6. ❌ Discount percentage logic (can't discount more than 100%)

---

## 7. Recommendations

### High Priority Fixes

1. **Add FeeStructureSerializer.validate()**:
   - Validate `fee_type.university == university`
   - Validate `program.university == university`
   - Validate `academic_year` format (e.g., "YYYY/YYYY" or "YYYY-YYYY")
   - Validate `currency` is valid ISO 4217 code

2. **Add ProgramIntakeFeeStructureSerializer.validate()**:
   - Validate `fee_structure.program == program_intake.program`
   - Validate `fee_structure.university == program_intake.intake.university`
   - Validate `fee_structure.academic_year` matches intake season
   - Validate `amount_override >= 0` if provided
   - Validate `due_date_override` is within intake period
   - Validate `discount_percentage` doesn't result in negative amounts

3. **Add FeeType validation**:
   - Validate code and name are not empty
   - Check if fee type is in use before deactivating

### Medium Priority Enhancements

1. **Add cascade validation**:
   - When FeeType is deactivated, warn about active FeeStructures using it
   - When FeeStructure is deactivated, warn about active ProgramIntakeFeeStructures using it

2. **Add business rules**:
   - Validate that mandatory fees exist for program intakes
   - Validate that application fees are set before intake opens

3. **Add setup readiness checks**:
   - Check if FeeTypes exist for university
   - Check if FeeStructures exist for active ProgramIntakes

---

## 8. Setup Readiness Integration

### Current Status

✅ **Setup Readiness Check** includes:
- Fee Structures count check (recommended, not required)

### Missing Checks

❌ **FeeTypes check**: Should verify at least one FeeType exists
❌ **ProgramIntake FeeStructures check**: Should verify active ProgramIntakes have FeeStructures
❌ **Mandatory fees check**: Should verify mandatory fees are configured

---

## 9. Data Flow for Application Creation

### Current Flow

1. Student selects Program and Intake
2. ApplicationCreateSerializer validates ProgramIntake exists and is accepting applications
3. ❌ **Gap**: No check if fees are configured for that ProgramIntake

### Recommended Flow

1. Student selects Program and Intake
2. Validate ProgramIntake exists and is accepting applications
3. ✅ **Add**: Check if FeeStructures exist for ProgramIntake (especially for mandatory fees)
4. Warn student about fees before submission

---

## 10. Summary

### Strengths
- ✅ Well-structured relationship model
- ✅ Flexible fee override system
- ✅ Support for discounts and waivers
- ✅ Late fee calculation logic

### Weaknesses
- ❌ Missing university consistency validation
- ❌ Missing program consistency validation
- ❌ Missing academic year alignment validation
- ❌ Missing date validation
- ❌ No cascade validation warnings

### Action Items
1. Add validation to FeeStructureSerializer
2. Add validation to ProgramIntakeFeeStructureSerializer
3. Add FeeType validation
4. Update setup readiness to check fee configuration
5. Add application creation fee validation


