import { gql } from '@apollo/client';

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
`;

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
`;

export const DELETE_SCHOOL = gql`
  mutation DeleteSchool($id: ID!) {
    deleteSchool(id: $id) {
      success
    }
  }
`;

// Department Mutations
export const CREATE_DEPARTMENT = gql`
  mutation CreateDepartment($name: String!, $code: String!, $schoolId: ID!) {
    createDepartment(name: $name, code: $code, schoolId: $schoolId) {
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
`;

export const UPDATE_DEPARTMENT = gql`
  mutation UpdateDepartment($id: ID!, $name: String, $code: String, $schoolId: ID) {
    updateDepartment(id: $id, name: $name, code: $code, schoolId: $schoolId) {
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
`;

export const DELETE_DEPARTMENT = gql`
  mutation DeleteDepartment($id: ID!) {
    deleteDepartment(id: $id) {
      success
    }
  }
`;

// Course Mutations
export const CREATE_COURSE = gql`
  mutation CreateCourse(
    $code: String!
    $title: String!
    $credits: Int!
    $level: Int!
    $departmentId: ID!
    $description: String
  ) {
    createCourse(
      code: $code
      title: $title
      credits: $credits
      level: $level
      departmentId: $departmentId
      description: $description
    ) {
      course {
        id
        code
        title
        credits
        level
        description
        department {
          id
          name
        }
      }
    }
  }
`;

export const UPDATE_COURSE = gql`
  mutation UpdateCourse(
    $id: ID!
    $code: String
    $title: String
    $credits: Int
    $level: Int
    $departmentId: ID
    $description: String
  ) {
    updateCourse(
      id: $id
      code: $code
      title: $title
      credits: $credits
      level: $level
      departmentId: $departmentId
      description: $description
    ) {
      course {
        id
        code
        title
        credits
        level
        description
        department {
          id
          name
        }
      }
    }
  }
`;

export const DELETE_COURSE = gql`
  mutation DeleteCourse($id: ID!) {
    deleteCourse(id: $id) {
      success
    }
  }
`;

