import { gql } from '@apollo/client/core'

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
  query SearchCourses($query: String, $level: Int, $departmentId: ID) {
    searchCourses(query: $query, level: $level, departmentId: $departmentId) {
      id
      code
      title
      description
      credits
      level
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
      department {
        id
        name
        code
        school {
          id
          name
        }
      }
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
      school {
        id
        name
        code
      }
    }
  }
`

// Schools
export const GET_ALL_SCHOOLS = gql`
  query GetAllSchools {
    allSchools {
      id
      name
      code
      description
    }
  }
`

// Academic Terms
export const GET_CURRENT_TERM = gql`
  query GetCurrentTerm {
    currentAcademicTerm {
      id
      name
      termType
      startDate
      endDate
      academicYear {
        id
        name
        startYear
        endYear
      }
    }
  }
`

// Buildings & Rooms
export const GET_ALL_BUILDINGS = gql`
  query GetAllBuildings {
    allBuildings {
      id
      name
      code
      address
      rooms {
        id
        roomNumber
        capacity
      }
    }
  }
`

// ============================================================================
// STUDENT-SPECIFIC QUERIES
// ============================================================================

// My Enrollments - Get student's enrolled courses
export const GET_MY_ENROLLMENTS = gql`
  query GetMyEnrollments($termId: UUID, $status: String) {
    myEnrollments(termId: $termId, status: $status) {
      id
      section {
        id
        sectionNumber
        course {
          id
          code
          title
          credits
          department {
            name
          }
        }
        term {
          id
          name
          termType
        }
        instructor {
          id
          user {
            firstName
            lastName
          }
        }
      }
      enrollmentDate
      status
      grade
      gradePoints
      earnedCredits
      createdAt
      updatedAt
    }
  }
`

// My Grades - Get student's grades for a specific term or all terms
export const GET_MY_GRADES = gql`
  query GetMyGrades($termId: UUID) {
    myGrades(termId: $termId) {
      id
      enrollment {
        id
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
            termType
          }
        }
      }
      grade
      gradePoints
      earnedCredits
      submittedBy {
        id
        firstName
        lastName
      }
      submittedAt
      status
      comments
    }
  }
`

// My Transcript - Get complete academic transcript
export const GET_MY_TRANSCRIPT = gql`
  query GetMyTranscript {
    myTranscript {
      id
      enrollment {
        id
        section {
          id
          sectionNumber
          course {
            id
            code
            title
            credits
            department {
              name
              school {
                name
              }
            }
          }
          term {
            id
            name
            termType
            academicYear {
              name
              startYear
              endYear
            }
          }
        }
      }
      grade
      gradePoints
      earnedCredits
      submittedAt
      status
    }
  }
`

// My Schedule - Get student's weekly schedule
export const GET_MY_SCHEDULE = gql`
  query GetMySchedule($termId: UUID) {
    mySchedule(termId: $termId) {
      id
      student {
        id
      }
      term {
        id
        name
        termType
      }
      enrollments {
        id
        section {
          id
          sectionNumber
          course {
            id
            code
            title
            credits
          }
          meetingPatterns {
            id
            dayOfWeek
            startTime
            endTime
            roomAssignment {
              id
              room {
                id
                roomNumber
                building {
                  id
                  name
                  code
                }
              }
            }
          }
        }
      }
      createdAt
      updatedAt
    }
  }
`

// My Registration Cart - Get student's shopping cart
export const GET_MY_CART = gql`
  query GetMyCart($termId: UUID) {
    myRegistrationCart(termId: $termId) {
      id
      student {
        id
      }
      term {
        id
        name
        termType
      }
      items {
        id
        section {
          id
          sectionNumber
          course {
            id
            code
            title
            credits
            department {
              name
            }
          }
          instructor {
            id
            user {
              firstName
              lastName
            }
          }
          meetingPatterns {
            id
            dayOfWeek
            startTime
            endTime
            roomAssignment {
              room {
                roomNumber
                building {
                  name
                }
              }
            }
          }
          enrollmentCapacity {
            maxEnrollment
            currentEnrollment
            availableSeats
          }
        }
        addedAt
        priority
      }
      status
      createdAt
      updatedAt
    }
  }
`

// My Degree Progress - Get degree audit and progress
export const GET_MY_DEGREE_PROGRESS = gql`
  query GetMyDegreeProgress($programVersionId: UUID) {
    myDegreeProgress(programVersionId: $programVersionId) {
      id
      student {
        id
      }
      programVersion {
        id
        program {
          id
          name
          code
          degree
        }
        versionNumber
      }
      totalCreditsRequired
      totalCreditsEarned
      totalCreditsInProgress
      totalCreditsRemaining
      percentComplete
      cumulativeGpa
      majorGpa
      requirementsMet
      requirementsInProgress
      requirementsRemaining
      projectedGraduationDate
      isOnTrack
      lastUpdated
    }
  }
`

// Course Sections by Term - For enrollment browsing
export const GET_SECTIONS_BY_TERM = gql`
  query GetSectionsByTerm($termId: UUID, $departmentId: UUID) {
    sectionsByTerm(termId: $termId, departmentId: $departmentId) {
      id
      sectionNumber
      course {
        id
        code
        title
        description
        credits
        level
        department {
          id
          name
          code
        }
      }
      term {
        id
        name
      }
      instructor {
        id
        user {
          firstName
          lastName
        }
      }
      meetingPatterns {
        id
        dayOfWeek
        startTime
        endTime
        roomAssignment {
          room {
            roomNumber
            building {
              name
            }
          }
        }
      }
      enrollmentCapacity {
        maxEnrollment
        currentEnrollment
        availableSeats
        waitlistCount
      }
      status
    }
  }
`

// Academic Terms
export const GET_ALL_TERMS = gql`
  query GetAllTerms {
    allAcademicTerms {
      id
      name
      termType
      startDate
      endDate
      academicYear {
        id
        name
        startYear
        endYear
      }
      isActive
    }
  }
`

// ============================================================================
// PRIORITY 1: CRITICAL STUDENT QUERIES
// ============================================================================

// Academic Standing - Student's academic status (probation, honors, etc.)
export const GET_MY_ACADEMIC_STANDING = gql`
  query GetMyAcademicStanding($termId: UUID) {
    myAcademicStanding(termId: $termId) {
      id
      student {
        id
      }
      academicTerm {
        id
        name
        termType
        academicYear {
          name
          startYear
          endYear
        }
      }
      standing
      termGpa
      cumulativeGpa
      creditsAttempted
      creditsEarned
      determinationDate
      effectiveDate
      expirationDate
      actionsRequired
      comments
      notificationSent
      notificationSentDate
      canAppeal
      appealDeadline
      isActive
      createdAt
      updatedAt
    }
  }
`

// Registration Holds - Holds preventing registration
export const GET_MY_REGISTRATION_HOLDS = gql`
  query GetMyRegistrationHolds {
    myRegistrationHolds {
      id
      student {
        id
      }
      holdType
      severity
      title
      description
      effectiveDate
      expirationDate
      resolutionSteps
      contactInfo
      isResolved
      resolvedDate
      resolvedBy {
        id
        firstName
        lastName
      }
      resolutionNotes
      placedBy {
        id
        firstName
        lastName
      }
      placedDate
      isActive
      createdAt
      updatedAt
    }
  }
`

// Waitlists - Student's waitlist positions
export const GET_MY_WAITLISTS = gql`
  query GetMyWaitlists($termId: UUID, $status: String) {
    myWaitlists(termId: $termId, status: $status) {
      id
      courseSection {
        id
        sectionNumber
        course {
          id
          code
          title
          credits
          department {
            name
          }
        }
        term {
          id
          name
          termType
        }
        instructor {
          id
          user {
            firstName
            lastName
          }
        }
      }
      student {
        id
      }
      position
      addedDate
      status
      notificationSent
      notificationSentDate
      enrolledDate
      removedDate
      removalReason
      isActive
      notes
      createdAt
      updatedAt
    }
  }
`

// Registration Appointment - Student's registration time slot
export const GET_MY_REGISTRATION_APPOINTMENT = gql`
  query GetMyRegistrationAppointment($termId: UUID) {
    myRegistrationAppointment(termId: $termId) {
      id
      student {
        id
      }
      academicTerm {
        id
        name
        termType
        startDate
        endDate
        academicYear {
          name
          startYear
          endYear
        }
      }
      appointmentStart
      appointmentEnd
      priorityGroup
      priorityLevel
      assignedReason
      notificationSent
      notificationSentDate
      isActive
      createdAt
      updatedAt
    }
  }
`

// ============================================================================
// PRIORITY 2: IMPORTANT STUDENT QUERIES
// ============================================================================

// Transfer Credits - Accepted transfer credits
export const GET_MY_TRANSFER_CREDITS = gql`
  query GetMyTransferCredits {
    myTransferCredits {
      id
      student {
        id
      }
      transferInstitution {
        id
        name
        code
      }
      courseCode
      courseTitle
      creditsTransferred
      gradeReceived
      equivalentCourse {
        id
        code
        title
        credits
        department {
          name
        }
      }
      evaluationStatus
      evaluatedBy {
        id
        firstName
        lastName
      }
      evaluationDate
      evaluationNotes
      isApproved
      approvedDate
      createdAt
      updatedAt
    }
  }
`

// Degree Requirements - Detailed degree requirements
export const GET_MY_DEGREE_REQUIREMENTS = gql`
  query GetMyDegreeRequirements($programVersionId: UUID) {
    myDegreeRequirements(programVersionId: $programVersionId) {
      id
      programVersion {
        id
        program {
          id
          name
          code
          degree
        }
        versionNumber
      }
      requirementType
      category
      title
      description
      creditsRequired
      minimumGrade
      courseOptions
      sequenceNumber
      isElective
      isActive
      createdAt
      updatedAt
    }
  }
`

// Incomplete Grades - Incomplete grade tracking
export const GET_MY_INCOMPLETE_GRADES = gql`
  query GetMyIncompleteGrades($status: String) {
    myIncompleteGrades(status: $status) {
      id
      gradeSubmission {
        id
        enrollment {
          id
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
              termType
            }
          }
        }
      }
      reason
      workRemaining
      originalDeadline
      extendedDeadline
      status
      resolvedGrade
      resolvedDate
      resolutionNotes
      approvedBy {
        id
        firstName
        lastName
      }
      approvedDate
      reminderSent
      reminderSentDate
      createdAt
      updatedAt
    }
  }
`

// =============================================================================
// NOTIFICATIONS AND EVENTS
// =============================================================================

export const GET_MY_APPLICATION_NOTIFICATIONS = gql`
  query GetMyApplicationNotifications {
    myApplicationNotifications {
      id
      application {
        id
        applicationNumber
      }
      notificationType
      recipientEmail
      recipientPhone
      subject
      message
      deliveryMethod
      deliveryStatus
      sentAt
      deliveredAt
      failureReason
      retryCount
      maxRetries
      createdAt
    }
  }
`

export const GET_MY_ENROLLMENT_NOTIFICATIONS = gql`
  query GetMyEnrollmentNotifications {
    myEnrollmentNotifications {
      id
      enrollment {
        id
        student {
          id
          user {
            firstName
            lastName
          }
        }
      }
      notificationType
      title
      message
      isSent
      sentAt
      createdAt
    }
  }
`

export const GET_ACADEMIC_EVENTS = gql`
  query GetAcademicEvents($termId: UUID, $eventType: String, $startDate: Date, $endDate: Date) {
    academicEvents(termId: $termId, eventType: $eventType, startDate: $startDate, endDate: $endDate) {
      id
      academicTerm {
        id
        name
        termType
        academicYear {
          name
          startYear
          endYear
        }
      }
      title
      eventType
      description
      startDate
      startTime
      endDate
      endTime
      location
      isAllDay
      isRecurring
      recurrencePattern
      targetAudience
      registrationRequired
      registrationDeadline
      maxParticipants
      currentParticipants
      organizer {
        id
        firstName
        lastName
      }
      contactEmail
      contactPhone
      isCancelled
      isActive
      createdAt
      updatedAt
    }
  }
`

export const GET_ALL_ACADEMIC_TERMS = gql`
  query GetAllAcademicTerms {
    allAcademicTerms {
      id
      name
      termType
      startDate
      endDate
      academicYear {
        id
        name
        startYear
        endYear
      }
    }
  }
`

