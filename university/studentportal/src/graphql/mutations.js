import { gql } from '@apollo/client/core'

// ============================================================================
// REGISTRATION & ENROLLMENT MUTATIONS
// ============================================================================

// Add course section to shopping cart
export const ADD_TO_CART = gql`
  mutation AddToCart($sectionId: UUID!, $termId: UUID) {
    addToCart(sectionId: $sectionId, termId: $termId) {
      success
      message
      cart {
        id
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
            }
          }
        }
      }
      cartItem {
        id
        section {
          id
          sectionNumber
          course {
            code
            title
          }
        }
        addedAt
      }
    }
  }
`

// Remove course section from shopping cart
export const REMOVE_FROM_CART = gql`
  mutation RemoveFromCart($cartItemId: UUID!) {
    removeFromCart(cartItemId: $cartItemId) {
      success
      message
    }
  }
`

// Enroll in a course section directly
export const ENROLL_IN_SECTION = gql`
  mutation EnrollInSection($sectionId: UUID!) {
    enrollInSection(sectionId: $sectionId) {
      success
      message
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
        }
        enrollmentDate
        status
      }
    }
  }
`

// Drop a course section
export const DROP_SECTION = gql`
  mutation DropSection($enrollmentId: UUID!) {
    dropSection(enrollmentId: $enrollmentId) {
      success
      message
    }
  }
`

// Checkout cart (enroll in all items in cart)
export const CHECKOUT_CART = gql`
  mutation CheckoutCart($cartId: UUID!) {
    checkoutCart(cartId: $cartId) {
      success
      message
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
        }
        enrollmentDate
        status
      }
      failedItems {
        section {
          id
          course {
            code
            title
          }
        }
        reason
      }
    }
  }
`

// ============================================================================
// DEGREE AUDIT MUTATIONS
// ============================================================================

// Run degree audit
export const RUN_DEGREE_AUDIT = gql`
  mutation RunDegreeAudit($programVersionId: UUID!) {
    runDegreeAudit(programVersionId: $programVersionId) {
      success
      message
      audit {
        id
        student {
          id
        }
        programVersion {
          id
          program {
            name
            code
          }
        }
        auditType
        auditDate
        status
      }
    }
  }
`

