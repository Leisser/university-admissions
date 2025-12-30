import { gql } from '@apollo/client/core'

// School Mutations
export const CREATE_SCHOOL = gql`
  mutation CreateSchool($name: String!, $code: String!, $description: String) {
    createSchool(name: $name, code: $code, description: $description) {
      school {
        id
        name
        code
        description
      }
    }
  }
`

export const UPDATE_SCHOOL = gql`
  mutation UpdateSchool($id: ID!, $name: String, $code: String, $description: String) {
    updateSchool(id: $id, name: $name, code: $code, description: $description) {
      school {
        id
        name
        code
        description
      }
    }
  }
`

export const DELETE_SCHOOL = gql`
  mutation DeleteSchool($id: ID!) {
    deleteSchool(id: $id) {
      success
    }
  }
`

// Department Mutations
export const CREATE_DEPARTMENT = gql`
  mutation CreateDepartment($name: String!, $code: String!, $schoolId: ID!, $description: String) {
    createDepartment(name: $name, code: $code, schoolId: $schoolId, description: $description) {
      department {
        id
        name
        code
        description
        school {
          id
          name
        }
      }
    }
  }
`

export const UPDATE_DEPARTMENT = gql`
  mutation UpdateDepartment($id: ID!, $name: String, $code: String, $schoolId: ID, $description: String) {
    updateDepartment(id: $id, name: $name, code: $code, schoolId: $schoolId, description: $description) {
      department {
        id
        name
        code
        description
        school {
          id
          name
        }
      }
    }
  }
`

export const DELETE_DEPARTMENT = gql`
  mutation DeleteDepartment($id: ID!) {
    deleteDepartment(id: $id) {
      success
    }
  }
`

// Course Mutations
export const CREATE_COURSE = gql`
  mutation CreateCourse(
    $code: String!
    $title: String!
    $departmentId: ID!
    $credits: Int!
    $level: Int!
    $description: String
  ) {
    createCourse(
      code: $code
      title: $title
      departmentId: $departmentId
      credits: $credits
      level: $level
      description: $description
    ) {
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
        }
      }
    }
  }
`

export const UPDATE_COURSE = gql`
  mutation UpdateCourse(
    $id: ID!
    $code: String
    $title: String
    $departmentId: ID
    $credits: Int
    $level: Int
    $description: String
  ) {
    updateCourse(
      id: $id
      code: $code
      title: $title
      departmentId: $departmentId
      credits: $credits
      level: $level
      description: $description
    ) {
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
        }
      }
    }
  }
`

export const DELETE_COURSE = gql`
  mutation DeleteCourse($id: ID!) {
    deleteCourse(id: $id) {
      success
    }
  }
`

// =====================================================================
// REGISTRATION MUTATIONS
// =====================================================================

export const ADD_TO_CART = gql`
  mutation AddToCart($sectionId: UUID!, $termId: UUID) {
    addToCart(sectionId: $sectionId, termId: $termId) {
      success
      message
      cartItem {
        id
        addedAt
        section {
          id
          sectionNumber
          course {
            id
            code
            title
            credits
          }
        }
      }
    }
  }
`

export const REMOVE_FROM_CART = gql`
  mutation RemoveFromCart($cartItemId: UUID!) {
    removeFromCart(cartItemId: $cartItemId) {
      success
      message
    }
  }
`

export const ENROLL_IN_SECTION = gql`
  mutation EnrollInSection($sectionId: UUID!) {
    enrollInSection(sectionId: $sectionId) {
      success
      message
      enrollment {
        id
        status
        enrollmentDate
        section {
          id
          sectionNumber
          course {
            id
            code
            title
          }
        }
      }
    }
  }
`

export const DROP_SECTION = gql`
  mutation DropSection($enrollmentId: UUID!) {
    dropSection(enrollmentId: $enrollmentId) {
      success
      message
    }
  }
`

export const CHECKOUT_CART = gql`
  mutation CheckoutCart($cartId: UUID!) {
    checkoutCart(cartId: $cartId) {
      success
      message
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
          }
        }
      }
      errors
    }
  }
`

// =====================================================================
// GRADING MUTATIONS
// =====================================================================

export const SUBMIT_GRADE = gql`
  mutation SubmitGrade($enrollmentId: UUID!, $gradeSchemeId: UUID!, $percentage: Float, $comments: String) {
    submitGrade(enrollmentId: $enrollmentId, gradeSchemeId: $gradeSchemeId, percentage: $percentage, comments: $comments) {
      success
      message
      gradeSubmission {
        id
        grade
        percentage
        gradePoints
        status
        submittedAt
      }
    }
  }
`

// =====================================================================
// DEGREE AUDIT MUTATIONS
// =====================================================================

export const RUN_DEGREE_AUDIT = gql`
  mutation RunDegreeAudit($programVersionId: UUID!) {
    runDegreeAudit(programVersionId: $programVersionId) {
      success
      message
      audit {
        id
        auditType
        auditDate
        programVersion {
          id
          versionNumber
          program {
            id
            name
            code
          }
        }
      }
    }
  }
`

