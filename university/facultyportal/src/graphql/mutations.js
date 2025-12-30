import { gql } from '@apollo/client/core'

// Grade Submission
export const SUBMIT_GRADE = gql`
  mutation SubmitGrade($enrollmentId: UUID!, $gradeSchemeId: UUID!, $percentage: Float, $comments: String) {
    submitGrade(enrollmentId: $enrollmentId, gradeSchemeId: $gradeSchemeId, percentage: $percentage, comments: $comments) {
      success
      message
      gradeSubmission {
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
        gradeScheme {
          id
          letterGrade
          gradePoints
        }
      }
    }
  }
`

