# Faculty Portal

A comprehensive Vue 3 application for faculty members to manage their teaching assignments, grades, attendance, and course materials.

## Features

### ✅ Implemented

1. **Dashboard**
   - Overview of current teaching assignments
   - Quick stats (active courses, total students, pending grades)
   - Current term information
   - Quick access to course management

2. **My Teaching Assignments**
   - View all assigned course sections
   - Filter by academic term
   - See enrollment numbers and waitlist counts
   - View meeting patterns and room assignments
   - Quick access to roster, grades, attendance, and materials

3. **Course Roster**
   - View all enrolled students in a section
   - Search by name or student ID
   - Export roster to CSV
   - Print roster
   - View student contact information

4. **Grade Submission**
   - Submit grades for individual students
   - Bulk grade submission
   - Select letter grades from grade schemes
   - Enter percentage scores
   - Add comments for each grade
   - Export grades to CSV

5. **Attendance Tracking**
   - Mark attendance by date
   - Multiple status options (Present, Absent, Late, Excused)
   - Bulk mark all present/absent
   - Add notes for individual students
   - View attendance summary statistics
   - Session type tracking (Lecture, Lab, Discussion, Exam)

6. **Course Materials Management**
   - **Syllabus**: Manage course description, objectives, textbooks, grading policy, office hours
   - **Assignments**: Create, edit, and delete assignments with due dates and points
   - **Resources**: Upload and manage course files and documents
   - **Announcements**: Post announcements to students

## Tech Stack

- **Frontend**: Vue 3 (Composition API)
- **State Management**: Pinia
- **GraphQL Client**: Apollo Client for Vue
- **Styling**: Tailwind CSS
- **Routing**: Vue Router
- **Build Tool**: Vite

## GraphQL Queries

### Faculty-Specific Queries
- `myTeachingAssignments(termId)` - Get faculty's teaching assignments
- `mySections(termId)` - Get faculty's course sections
- `sectionRoster(sectionId)` - Get students in a section
- `myGradeSubmissions(sectionId, termId)` - Get grade submissions

### Mutations
- `submitGrade(enrollmentId, gradeSchemeId, percentage, comments)` - Submit a grade

## Installation

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

## Development Server

The faculty portal runs on port 5174 by default:
- Development: http://localhost:5174
- Production: Served from `/static/facultyportal`

## Backend Integration

The portal integrates with the Django backend via:
- GraphQL endpoint: `/graphql/`
- REST API: `/api/auth/` for authentication

## Authentication

Faculty members must be authenticated with a user account that has a `faculty_profile` relationship.

## Project Structure

```
facultyportal/
├── src/
│   ├── assets/          # CSS and static assets
│   ├── components/      # Reusable Vue components
│   ├── graphql/         # GraphQL queries and mutations
│   ├── router/          # Vue Router configuration
│   ├── stores/          # Pinia stores
│   ├── views/           # Page components
│   ├── App.vue          # Root component
│   ├── apollo.js        # Apollo Client setup
│   └── main.js          # Application entry point
├── index.html
├── package.json
├── tailwind.config.js
├── vite.config.js
└── README.md
```

## Pages

1. **Login** (`/login`) - Faculty authentication
2. **Dashboard** (`/dashboard`) - Overview and quick stats
3. **Teaching Assignments** (`/dashboard/teaching-assignments`) - All course sections
4. **Course Roster** (`/dashboard/course-roster/:sectionId`) - Student list
5. **Grade Submission** (`/dashboard/grade-submission/:sectionId`) - Grade management
6. **Attendance** (`/dashboard/attendance/:sectionId`) - Attendance tracking
7. **Course Materials** (`/dashboard/course-materials/:sectionId`) - Materials management

## Future Enhancements

- Real-time notifications for student questions
- Integration with LMS (Learning Management System)
- Advanced analytics and reporting
- Grade distribution charts
- Attendance trends and analytics
- Assignment submission tracking
- Discussion forums
- Video conferencing integration
- Mobile app version

## Notes

- Attendance tracking currently uses local state (backend integration pending)
- Course materials are stored locally (file upload backend integration pending)
- All grade submissions use the existing `submitGrade` GraphQL mutation
- The portal requires faculty members to have proper permissions in the backend

## License

Part of the UTAMU University Management System

