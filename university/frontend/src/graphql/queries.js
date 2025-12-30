import { gql } from '@apollo/client';

// School Queries
export const GET_ALL_SCHOOLS = gql`
  query GetAllSchools {
    allSchools {
      id
      name
      code
      description
    }
  }
`;

// Department Queries
export const GET_ALL_DEPARTMENTS = gql`
  query GetAllDepartments {
    allDepartments {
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
`;

// Course Queries
export const GET_ALL_COURSES = gql`
  query GetAllCourses {
    allCourses {
      id
      code
      title
      credits
      level
      description
      department {
        id
        name
        school {
          name
        }
      }
    }
  }
`;

export const SEARCH_COURSES = gql`
  query SearchCourses($query: String, $level: Int, $departmentId: ID) {
    searchCourses(query: $query, level: $level, departmentId: $departmentId) {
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
`;

export const GET_COURSE = gql`
  query GetCourse($id: ID!) {
    course(id: $id) {
      id
      code
      title
      credits
      level
      description
      department {
        id
        name
        code
      }
    }
  }
`;

// Student Queries
export const GET_ALL_STUDENTS = gql`
  query GetAllStudents {
    allStudents {
      id
      studentId
      user {
        id
        email
        firstName
        lastName
      }
      dateOfBirth
      enrollmentDate
    }
  }
`;

// Academic Term Queries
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
        startDate
        endDate
      }
    }
  }
`;

// Building and Room Queries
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
        roomType
      }
    }
  }
`;

// Faculty Queries
export const GET_ALL_FACULTY = gql`
  query GetAllFaculty {
    allFaculty {
      id
      facultyId
      user {
        id
        email
        firstName
        lastName
      }
      department {
        id
        name
      }
      hireDate
    }
  }
`;

