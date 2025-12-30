# University Management System - Student Portal

This is the independent Student Portal Vue.js project for the University Management System. It provides a dedicated interface for students to manage their academic and financial activities.

## Features

- **Student Dashboard**: Personalized student information and quick actions
- **Academic Records**: View transcripts, grades, and academic progress
- **Financial Portal**: Manage payments, view invoices, and financial aid
- **Course Management**: View enrolled courses, schedules, and materials
- **Library Access**: Search books, view borrowing history, and reservations
- **Hostel Management**: View accommodation details and make requests
- **Events & Activities**: View university events and activities

## Technology Stack

- **Vue 3**: Progressive JavaScript framework
- **Vite**: Fast build tool and development server
- **Element Plus**: Vue 3 component library
- **Pinia**: State management for Vue
- **Vue Router**: Official router for Vue.js
- **Axios**: HTTP client for API communication
- **Chart.js**: Data visualization

## Getting Started

### Prerequisites

- Node.js (v16 or higher)
- npm or yarn
- Django backend running on port 8000

### Installation

1. Navigate to the student portal directory:
   ```bash
   cd studentportal
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

4. The application will be available at `http://localhost:3002`

### Building for Production

1. Build the application:
   ```bash
   npm run build
   ```

2. The built files will be in the `../static/studentportal/` directory and served by Django.

## Project Structure

```
studentportal/
├── src/
│   ├── components/          # Reusable Vue components
│   ├── views/              # Page components
│   │   ├── StudentPortal.vue    # Main student portal
│   │   ├── StudentFinance.vue   # Financial portal
│   │   ├── StudentAcademic.vue  # Academic records
│   │   ├── StudentCourses.vue   # Course management
│   │   └── StudentGrades.vue    # Grades & GPA
│   ├── layouts/            # Layout components
│   ├── stores/             # Pinia stores (auth, permissions)
│   ├── router/             # Vue Router configuration
│   ├── App.vue             # Root component
│   ├── main.js             # Application entry point
│   └── style.css           # Global styles
├── package.json            # Dependencies and scripts
├── vite.config.js          # Build configuration
└── README.md               # This file
```

## Student Features

### Academic Overview
- Current GPA and academic standing
- Credits earned and remaining requirements
- Current semester information
- Course enrollment status

### Financial Management
- Outstanding balance and payment history
- Invoice management and payment processing
- Financial aid applications and status
- Payment plan management

### Course Management
- Enrolled courses and schedules
- Course materials and resources
- Assignment submissions and grades
- Academic calendar and important dates

### Library Services
- Book search and catalog browsing
- Borrowing history and due dates
- Reservation system
- Digital resources access

### Hostel Services
- Accommodation details and room assignments
- Maintenance requests
- Hostel rules and regulations
- Room change requests

## API Integration

The student portal communicates with the Django backend through REST APIs:

### Authentication
```javascript
// Login
const result = await authStore.login({
  email: 'student@university.edu',
  password: 'password'
})

// Get current user
await authStore.fetchCurrentUser()
```

### Student Data
```javascript
// Example: Fetch student grades
const response = await axios.get('/api/students/grades/')
const grades = response.data.results

// Example: Make a payment
const payment = await axios.post('/api/payments/', {
  amount: 2500000,
  method: 'bank_transfer',
  reference: 'TXN-2024-001'
})
```

## Role-Based Access Control

The student portal is specifically designed for students:

### Student Permissions
- `student.portal` - Access to student portal
- `academic.view` - View academic records
- `finance.view` - View financial information
- `courses.view` - View enrolled courses
- `library.view` - Access library services

### Security Features
- Student-specific data filtering
- Secure payment processing
- Academic record protection
- Privacy controls

## Development

### Adding New Components

1. Create the component in the appropriate directory
2. Import and register it in the parent component
3. Add any necessary styling

### Adding New Routes

1. Add the route to `src/router/index.js`
2. Create the corresponding view component
3. Add navigation links in the student layout

### Student-Specific Features

1. Always filter data by student ID
2. Implement proper permission checks
3. Ensure data privacy and security
4. Follow student-friendly UI/UX patterns

## Deployment

The student portal is built and served by Django in production:

1. Build the student portal: `npm run build`
2. The built files are automatically served by Django at `/student/`
3. Configure your web server to serve static files from the `static/` directory

## Contributing

1. Follow the existing code style and conventions
2. Add appropriate comments and documentation
3. Test your changes thoroughly
4. Ensure responsive design works on all devices
5. Focus on student-friendly user experience
6. Implement proper security measures

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure the Django backend has CORS configured
2. **Authentication Issues**: Check that the CSRF token is properly configured
3. **Build Errors**: Clear node_modules and reinstall dependencies
4. **Permission Errors**: Verify that the user has student role and permissions

### Development Tips

- Use Vue DevTools for debugging
- Check the browser console for API errors
- Use the Network tab to monitor API calls
- Test with student user accounts
- Ensure mobile responsiveness for student devices

## Student Support

For students experiencing issues:

1. Check the browser console for error messages
2. Ensure JavaScript is enabled
3. Clear browser cache and cookies
4. Try using a different browser
5. Contact the IT support team if issues persist
