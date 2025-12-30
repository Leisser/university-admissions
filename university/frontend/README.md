# University Management System - React Frontend

A modern React-based frontend application for the University Management System with GraphQL integration using Apollo Client.

## 🚀 Features

### Student Portal
- **Dashboard**: Overview of academic progress, enrolled courses, and GPA
- **Course Enrollment**: Browse and enroll in available courses with advanced filtering
- **My Courses**: View enrolled courses and track progress
- **Grades**: View grades and academic performance
- **Schedule**: Weekly class timetable
- **Profile**: Manage personal information

### Faculty Portal
- **Dashboard**: Overview of teaching assignments and pending tasks
- **My Courses**: Manage teaching courses and view rosters
- **Grade Submission**: Submit and manage student grades
- **Attendance Tracking**: Track student attendance
- **Student Roster**: View and manage enrolled students

### Admin Dashboard
- **Dashboard**: System overview with key metrics
- **Schools Management**: Full CRUD operations for schools
- **Departments Management**: View and manage departments
- **Courses Management**: View and manage course catalog
- **User Management**: Manage system users
- **Analytics**: View system analytics and reports

## 🛠️ Tech Stack

- **React 18** - UI library
- **Apollo Client** - GraphQL client
- **React Router** - Routing
- **Tailwind CSS** - Styling
- **Headless UI** - Accessible UI components
- **Heroicons** - Icon library
- **Vite** - Build tool

## 📦 Installation

### Prerequisites
- Node.js 18+ and npm
- Backend API running on `http://localhost:8000`

### Setup

1. **Install dependencies:**
```bash
cd university/frontend
npm install
```

2. **Configure environment variables:**
Create a `.env` file in the `frontend` directory:
```env
VITE_API_URL=http://localhost:8000
VITE_GRAPHQL_URL=http://localhost:8000/graphql/
```

3. **Start development server:**
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## 🏗️ Build for Production

```bash
npm run build
```

The built files will be in the `dist` directory.

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable components
│   │   └── Layout.jsx       # Main layout component
│   ├── pages/               # Page components
│   │   ├── auth/            # Authentication pages
│   │   │   └── Login.jsx
│   │   ├── student/         # Student portal pages
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Courses.jsx
│   │   │   ├── Enrollment.jsx
│   │   │   ├── Grades.jsx
│   │   │   ├── Schedule.jsx
│   │   │   └── Profile.jsx
│   │   ├── faculty/         # Faculty portal pages
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Courses.jsx
│   │   │   ├── Grades.jsx
│   │   │   ├── Attendance.jsx
│   │   │   └── Students.jsx
│   │   └── admin/           # Admin dashboard pages
│   │       ├── Dashboard.jsx
│   │       ├── Schools.jsx
│   │       ├── Departments.jsx
│   │       ├── Courses.jsx
│   │       ├── Users.jsx
│   │       └── Analytics.jsx
│   ├── graphql/             # GraphQL queries and mutations
│   │   ├── queries.js
│   │   └── mutations.js
│   ├── lib/                 # Utilities and configurations
│   │   ├── apollo-client.js # Apollo Client setup
│   │   └── auth.js          # Authentication utilities
│   ├── App.jsx              # Main app component with routing
│   ├── main.jsx             # Application entry point
│   └── index.css            # Global styles
├── index.html
├── package.json
├── vite.config.js
├── tailwind.config.js
└── postcss.config.js
```

## 🔐 Authentication

The application uses JWT-based authentication:

1. Login with email and password
2. Access token stored in localStorage
3. Token automatically included in GraphQL requests
4. Role-based routing (student, faculty, admin)

### Demo Credentials

- **Student**: `student@university.edu` / `password`
- **Faculty**: `faculty@university.edu` / `password`
- **Admin**: `admin@university.edu` / `password`

## 🎨 Styling

The application uses Tailwind CSS with custom utility classes:

- `.btn-primary` - Primary button style
- `.btn-secondary` - Secondary button style
- `.input-field` - Input field style
- `.card` - Card container style

## 📊 GraphQL Integration

All data fetching uses Apollo Client with GraphQL:

- Automatic caching
- Optimistic UI updates
- Error handling
- Loading states

Example query:
```javascript
import { useQuery } from '@apollo/client'
import { GET_ALL_COURSES } from '../graphql/queries'

const { loading, error, data } = useQuery(GET_ALL_COURSES)
```

## 🚦 Routing

Protected routes based on user roles:

- `/student/*` - Student portal (requires student role)
- `/faculty/*` - Faculty portal (requires faculty/staff role)
- `/admin/*` - Admin dashboard (requires staff/admin role)

## 📝 License

MIT License - see LICENSE file for details

