import { gql } from '@apollo/client/core'

// =====================================================================
// ORGANIZATION QUERIES
// =====================================================================

// Schools
export const GET_ALL_SCHOOLS = gql`
  query GetAllSchools {
    allSchools {
      id
      name
      code
      description
      isActive
      establishedDate
      website
      email
      phone
    }
  }
`

export const GET_SCHOOL = gql`
  query GetSchool($id: ID!) {
    school(id: $id) {
      id
      name
      code
      description
      isActive
      establishedDate
      website
      email
      phone
      createdAt
      updatedAt
    }
  }
`

// Departments
export const GET_ALL_DEPARTMENTS = gql`
  query GetAllDepartments {
    allDepartments {
      id
      name
      code
      description
      isActive
      email
      phone
      website
      building
      officeNumber
      establishedDate
      school {
        id
        name
        code
      }
      chair {
        id
        facultyId
        firstName
        lastName
      }
    }
  }
`

export const GET_DEPARTMENT = gql`
  query GetDepartment($id: ID!) {
    department(id: $id) {
      id
      name
      code
      description
      isActive
      email
      phone
      website
      building
      officeNumber
      establishedDate
      school {
        id
        name
        code
      }
      chair {
        id
        facultyId
        firstName
        lastName
      }
      createdAt
      updatedAt
    }
  }
`

// Courses
export const GET_ALL_COURSES = gql`
  query GetAllCourses {
    allCourses {
      id
      code
      title
      description
      credits
      level
      isActive
      gradingType
      deliveryMode
      department {
        id
        name
        code
        school {
          id
          name
          code
        }
      }
    }
  }
`

export const SEARCH_COURSES = gql`
  query SearchCourses($query: String!, $departmentCode: String, $level: String, $minCredits: Int, $maxCredits: Int) {
    searchCourses(query: $query, departmentCode: $departmentCode, level: $level, minCredits: $minCredits, maxCredits: $maxCredits) {
      id
      code
      title
      description
      credits
      level
      isActive
      department {
        id
        name
        code
      }
    }
  }
`

export const GET_COURSE = gql`
  query GetCourse($id: ID!) {
    course(id: $id) {
      id
      code
      title
      description
      credits
      level
      isActive
      gradingType
      deliveryMode
      contactHours
      labHours
      isVariableCredit
      minCredits
      maxCredits
      department {
        id
        name
        code
        school {
          id
          name
        }
      }
      createdAt
      updatedAt
    }
  }
`

export const GET_COURSES_BY_DEPARTMENT = gql`
  query GetCoursesByDepartment($departmentId: UUID!, $isActive: Boolean) {
    coursesByDepartment(departmentId: $departmentId, isActive: $isActive) {
      id
      code
      title
      credits
      level
      isActive
    }
  }
`

// Faculty
export const GET_ALL_FACULTY = gql`
  query GetAllFaculty {
    allFaculty {
      id
      facultyId
      firstName
      lastName
      middleName
      email
      phone
      officePhone
      employmentType
      hireDate
      isActive
      status
      building
      officeNumber
      user {
        id
        email
        firstName
        lastName
      }
      currentRank {
        id
        name
        rankType
      }
    }
  }
`

export const GET_FACULTY = gql`
  query GetFaculty($id: ID!) {
    facultyMember(id: $id) {
      id
      facultyId
      firstName
      lastName
      middleName
      preferredName
      email
      phone
      officePhone
      highestDegree
      degreeField
      degreeInstitution
      degreeYear
      employmentType
      hireDate
      tenureDate
      isTenured
      building
      officeNumber
      researchInterests
      teachingInterests
      biography
      status
      isActive
      user {
        id
        email
        firstName
        lastName
      }
      currentRank {
        id
        name
        rankType
      }
      createdAt
      updatedAt
    }
  }
`

// =====================================================================
// ACADEMIC CALENDAR QUERIES
// =====================================================================

// Academic Years
export const GET_ALL_ACADEMIC_YEARS = gql`
  query GetAllAcademicYears {
    allAcademicYears {
      id
      name
      code
      startDate
      endDate
      startYear
      endYear
      isActive
    }
  }
`

export const GET_CURRENT_ACADEMIC_YEAR = gql`
  query GetCurrentAcademicYear {
    currentAcademicYear {
      id
      name
      code
      startDate
      endDate
      startYear
      endYear
      isActive
    }
  }
`

// Academic Terms
export const GET_ALL_ACADEMIC_TERMS = gql`
  query GetAllAcademicTerms {
    allAcademicTerms {
      id
      name
      code
      termType
      startDate
      endDate
      isActive
      academicYear {
        id
        name
        code
        startYear
        endYear
      }
    }
  }
`

export const GET_CURRENT_TERM = gql`
  query GetCurrentTerm {
    currentAcademicTerm {
      id
      name
      code
      termType
      startDate
      endDate
      isActive
      academicYear {
        id
        name
        code
        startYear
        endYear
      }
    }
  }
`

// =====================================================================
// FACILITIES QUERIES
// =====================================================================

// Buildings
export const GET_ALL_BUILDINGS = gql`
  query GetAllBuildings {
    allBuildings {
      id
      name
      code
      address
      isActive
      floors
      totalRooms
    }
  }
`

export const GET_BUILDING = gql`
  query GetBuilding($id: ID!) {
    building(id: $id) {
      id
      name
      code
      address
      isActive
      floors
      totalRooms
      latitude
      longitude
      description
      createdAt
      updatedAt
    }
  }
`

// Rooms
export const GET_ALL_ROOMS = gql`
  query GetAllRooms {
    allRooms {
      id
      roomNumber
      roomType
      capacity
      isActive
      floor
      building {
        id
        name
        code
      }
    }
  }
`

export const GET_ROOM = gql`
  query GetRoom($id: ID!) {
    room(id: $id) {
      id
      roomNumber
      roomType
      capacity
      isActive
      floor
      hasProjector
      hasWhiteboard
      hasComputers
      computerCount
      isAccessible
      description
      building {
        id
        name
        code
      }
      createdAt
      updatedAt
    }
  }
`

// =====================================================================
// COURSE SECTIONS QUERIES
// =====================================================================

export const GET_ALL_COURSE_SECTIONS = gql`
  query GetAllCourseSections {
    allCourseSections {
      id
      sectionNumber
      crn
      deliveryMode
      capacity
      enrolledCount
      waitlistCapacity
      waitlistCount
      status
      course {
        id
        code
        title
        credits
      }
      term {
        id
        name
        code
      }
      instructor {
        id
        facultyId
        firstName
        lastName
      }
    }
  }
`

export const GET_COURSE_SECTION = gql`
  query GetCourseSection($id: ID!) {
    courseSection(id: $id) {
      id
      sectionNumber
      crn
      deliveryMode
      capacity
      enrolledCount
      waitlistCapacity
      waitlistCount
      status
      notes
      course {
        id
        code
        title
        description
        credits
        department {
          id
          name
          code
        }
      }
      term {
        id
        name
        code
        startDate
        endDate
      }
      instructor {
        id
        facultyId
        firstName
        lastName
        email
      }
      createdAt
      updatedAt
    }
  }
`

export const GET_SECTIONS_BY_TERM = gql`
  query GetSectionsByTerm($termId: UUID, $departmentId: UUID) {
    sectionsByTerm(termId: $termId, departmentId: $departmentId) {
      id
      sectionNumber
      crn
      deliveryMode
      capacity
      enrolledCount
      status
      course {
        id
        code
        title
        credits
      }
      instructor {
        id
        firstName
        lastName
      }
    }
  }
`

export const GET_SECTIONS_BY_COURSE = gql`
  query GetSectionsByCourse($courseId: UUID!, $termId: UUID, $hasAvailableSeats: Boolean) {
    sectionsByCourse(courseId: $courseId, termId: $termId, hasAvailableSeats: $hasAvailableSeats) {
      id
      sectionNumber
      crn
      deliveryMode
      capacity
      enrolledCount
      status
      term {
        id
        name
        code
      }
      instructor {
        id
        firstName
        lastName
      }
    }
  }
`

// =====================================================================
// PROGRAM VERSION QUERIES
// =====================================================================

export const GET_ALL_PROGRAM_VERSIONS = gql`
  query GetAllProgramVersions {
    allProgramVersions {
      id
      versionNumber
      effectiveDate
      endDate
      isActive
      totalCreditsRequired
      program {
        id
        name
        code
        degreeType
      }
    }
  }
`

export const GET_PROGRAM_VERSION = gql`
  query GetProgramVersion($id: ID!) {
    programVersion(id: $id) {
      id
      versionNumber
      effectiveDate
      endDate
      isActive
      totalCreditsRequired
      minGpa
      maxYearsToComplete
      description
      program {
        id
        name
        code
        degreeType
        studyMode
        durationYears
      }
      createdAt
      updatedAt
    }
  }
`

// =====================================================================
// ENROLLMENT QUERIES
// =====================================================================

export const GET_ALL_ENROLLMENTS = gql`
  query GetAllEnrollments {
    allEnrollments {
      id
      status
      enrollmentDate
      grade
      gradePoints
      earnedCredits
      section {
        id
        sectionNumber
        crn
        course {
          id
          code
          title
          credits
        }
        term {
          id
          name
          code
        }
      }
      student {
        id
        studentId
        user {
          id
          firstName
          lastName
          email
        }
      }
    }
  }
`

export const GET_MY_ENROLLMENTS = gql`
  query GetMyEnrollments($termId: UUID, $status: String) {
    myEnrollments(termId: $termId, status: $status) {
      id
      status
      enrollmentDate
      grade
      gradePoints
      earnedCredits
      section {
        id
        sectionNumber
        crn
        course {
          id
          code
          title
          credits
        }
        term {
          id
          name
          code
        }
        instructor {
          id
          firstName
          lastName
        }
      }
    }
  }
`

// =====================================================================
// GRADING QUERIES
// =====================================================================

export const GET_ALL_GRADE_SCALES = gql`
  query GetAllGradeScales {
    allGradeScales {
      id
      name
      scaleType
      isActive
      description
    }
  }
`

export const GET_ALL_GRADE_SCHEMES = gql`
  query GetAllGradeSchemes {
    allGradeSchemes {
      id
      letterGrade
      minPercentage
      maxPercentage
      gradePoints
      description
      gradeScale {
        id
        name
      }
    }
  }
`

export const GET_MY_GRADES = gql`
  query GetMyGrades($termId: UUID) {
    myGrades(termId: $termId) {
      id
      grade
      percentage
      gradePoints
      earnedCredits
      status
      submittedAt
      section {
        id
        sectionNumber
        course {
          id
          code
          title
          credits
        }
        term {
          id
          name
          code
        }
      }
    }
  }
`

export const GET_MY_TRANSCRIPT = gql`
  query GetMyTranscript {
    myTranscript {
      id
      grade
      percentage
      gradePoints
      earnedCredits
      status
      submittedAt
      section {
        id
        sectionNumber
        course {
          id
          code
          title
          credits
        }
        term {
          id
          name
          code
          academicYear {
            id
            name
          }
        }
      }
    }
  }
`

// =====================================================================
// STUDENT PROGRESS QUERIES
// =====================================================================

export const GET_MY_DEGREE_PROGRESS = gql`
  query GetMyDegreeProgress($programVersionId: UUID) {
    myDegreeProgress(programVersionId: $programVersionId) {
      id
      totalCreditsEarned
      totalCreditsInProgress
      totalCreditsRemaining
      cumulativeGpa
      percentComplete
      requirementsMet
      requirementsInProgress
      requirementsRemaining
      projectedGraduationDate
      isOnTrack
      lastUpdated
      programVersion {
        id
        versionNumber
        totalCreditsRequired
        program {
          id
          name
          code
        }
      }
    }
  }
`

export const GET_MY_SCHEDULE = gql`
  query GetMySchedule($termId: UUID) {
    mySchedule(termId: $termId) {
      id
      totalCredits
      term {
        id
        name
        code
      }
      enrollments {
        id
        status
        section {
          id
          sectionNumber
          course {
            id
            code
            title
            credits
          }
          instructor {
            id
            firstName
            lastName
          }
        }
      }
    }
  }
`

// =====================================================================
// REGISTRATION QUERIES
// =====================================================================

export const GET_MY_REGISTRATION_CART = gql`
  query GetMyRegistrationCart($termId: UUID) {
    myRegistrationCart(termId: $termId) {
      id
      status
      totalCredits
      term {
        id
        name
        code
      }
      items {
        id
        addedAt
        section {
          id
          sectionNumber
          crn
          course {
            id
            code
            title
            credits
          }
          instructor {
            id
            firstName
            lastName
          }
        }
      }
    }
  }
`

export const GET_MY_REGISTRATION_HOLDS = gql`
  query GetMyRegistrationHolds {
    myRegistrationHolds {
      id
      holdType
      reason
      placedDate
      placedBy {
        id
        firstName
        lastName
      }
      resolutionSteps
      contactInfo
      isActive
    }
  }
`

