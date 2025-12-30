import { gql } from '@apollo/client/core'

// Faculty Teaching Assignments
export const GET_MY_TEACHING_ASSIGNMENTS = gql`
  query GetMyTeachingAssignments($termId: UUID) {
    myTeachingAssignments(termId: $termId) {
      id
      role
      isPrimary
      section {
        id
        crn
        sectionNumber
        capacity
        enrollmentCount
        waitlistCount
        status
        deliveryMode
        course {
          id
          code
          title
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
          termType
          startDate
          endDate
          academicYear {
            id
            name
          }
        }
        meetingPatterns {
          id
          dayOfWeek
          startTime
          endTime
          roomAssignment {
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
  }
`

export const GET_MY_SECTIONS = gql`
  query GetMySections($termId: UUID) {
    mySections(termId: $termId) {
      id
      crn
      sectionNumber
      capacity
      enrollmentCount
      waitlistCount
      status
      deliveryMode
      course {
        id
        code
        title
        credits
        description
        department {
          id
          name
          code
        }
      }
      term {
        id
        name
        termType
        startDate
        endDate
        academicYear {
          id
          name
        }
      }
      meetingPatterns {
        id
        dayOfWeek
        startTime
        endTime
        roomAssignment {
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
`

export const GET_SECTION_ROSTER = gql`
  query GetSectionRoster($sectionId: UUID!) {
    sectionRoster(sectionId: $sectionId) {
      id
      enrollmentDate
      status
      earnedCredits
      grade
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
      section {
        id
        course {
          id
          code
          title
        }
      }
    }
  }
`

export const GET_MY_GRADE_SUBMISSIONS = gql`
  query GetMyGradeSubmissions($sectionId: UUID, $termId: UUID) {
    myGradeSubmissions(sectionId: $sectionId, termId: $termId) {
      id
      percentage
      comments
      status
      submittedAt
      student {
        id
        studentId
        user {
          id
          firstName
          lastName
        }
      }
      section {
        id
        course {
          id
          code
          title
        }
      }
      gradeScheme {
        id
        letterGrade
        gradePoints
      }
    }
  }
`

// Academic Terms
export const GET_ALL_ACADEMIC_TERMS = gql`
  query GetAllAcademicTerms {
    allAcademicTerms {
      id
      name
      termType
      startDate
      endDate
      isActive
      academicYear {
        id
        name
      }
    }
  }
`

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
      }
    }
  }
`

// Grade Scales and Schemes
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

