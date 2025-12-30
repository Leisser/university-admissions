# University Management System - Dashboard

This is the independent Dashboard Vue.js project for the University Management System. It provides a comprehensive administrative interface for managing university operations.

## Features

- **Role-Based Dashboard**: Adapts to different user types (staff, admin, etc.)
- **Admin Management**: User management, student management, admissions
- **Financial Management**: Fee structures, invoices, payments, financial aid
- **Academic Management**: Course management, grades, transcripts
- **Reports & Analytics**: Comprehensive reporting system
- **System Settings**: Configuration and system management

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

1. Navigate to the dashboard directory:
   ```bash
   cd dashboard
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

4. The application will be available at `http://localhost:3001`

### Building for Production

1. Build the application:
   ```bash
   npm run build
   ```

2. The built files will be in the `../static/dashboard/` directory and served by Django.

## Project Structure

```
dashboard/
├── src/
│   ├── components/          # Reusable Vue components
│   ├── views/              # Page components
│   │   ├── admin/          # Admin management pages
│   │   ├── finance/        # Financial management pages
│   │   └── Dashboard.vue   # Main dashboard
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

## Role-Based Access Control

The dashboard implements comprehensive role-based access control:

### User Roles
- **Staff**: Access to admin dashboard and management tools
- **Admin**: Full system access and configuration
- **Superuser**: Complete system control

### Permission System
Each role has specific permissions that control access to different modules:
- `users.view`, `users.manage` - User management
- `finance.view`, `finance.manage` - Financial management
- `admissions.view`, `admissions.manage` - Admission management
- `academic.view`, `academic.manage` - Academic management
- And many more...

## API Integration

The dashboard communicates with the Django backend through REST APIs:

### Authentication
```javascript
// Login
const result = await authStore.login({
  email: 'user@example.com',
  password: 'password'
})

// Get current user
await authStore.fetchCurrentUser()
```

### Data Management
```javascript
// Example: Fetch users
const response = await axios.get('/api/users/')
const users = response.data.results

// Example: Create a new user
const newUser = await axios.post('/api/users/', {
  email: 'newuser@example.com',
  first_name: 'John',
  last_name: 'Doe'
})
```

## Development

### Adding New Components

1. Create the component in the appropriate directory
2. Import and register it in the parent component
3. Add any necessary styling

### Adding New Routes

1. Add the route to `src/router/index.js`
2. Create the corresponding view component
3. Add navigation links in the appropriate layout

### Adding New Stores

1. Create a new store file in `src/stores/`
2. Define the store using Pinia's `defineStore`
3. Import and use it in components

## Deployment

The dashboard is built and served by Django in production:

1. Build the dashboard: `npm run build`
2. The built files are automatically served by Django at `/dashboard/`
3. Configure your web server to serve static files from the `static/` directory

## Contributing

1. Follow the existing code style and conventions
2. Add appropriate comments and documentation
3. Test your changes thoroughly
4. Ensure responsive design works on all devices
5. Follow the permission-based access control patterns

## Troubleshooting

### Common Issues

1. **CORS Errors**: Ensure the Django backend has CORS configured
2. **Authentication Issues**: Check that the CSRF token is properly configured
3. **Build Errors**: Clear node_modules and reinstall dependencies
4. **Permission Errors**: Verify that the user has the correct roles and permissions

### Development Tips

- Use Vue DevTools for debugging
- Check the browser console for API errors
- Use the Network tab to monitor API calls
- Test with different user roles and permissions
