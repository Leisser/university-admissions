# University Management Dashboard

A comprehensive Vue.js dashboard for managing university admissions, applications, and administrative tasks.

## Features

- **Multi-Authentication Methods**: Email/Password, Phone/Password, Student ID + OTP
- **Account Management**: Switch between multiple accounts and merge accounts
- **University Management**: Create and configure universities
- **Season & Intake Management**: Manage academic periods and admission cycles
- **Role-Based Access Control**: Granular permissions and role management
- **Application Processing**: Manual and automated application review
- **Financial Management**: Fee structures, invoices, payments, and reports
- **Auto-Processing**: AI-powered application evaluation and approval
- **Comprehensive Reporting**: Financial and operational reports

## Technology Stack

- **Frontend**: Vue.js 3 with Composition API
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Pinia
- **Routing**: Vue Router
- **HTTP Client**: Axios
- **Icons**: Heroicons

## Project Structure

```
dashboard/
├── src/
│   ├── components/
│   │   ├── ui/                 # Reusable UI components
│   │   │   ├── Button.vue
│   │   │   ├── Input.vue
│   │   │   ├── Select.vue
│   │   │   ├── Textarea.vue
│   │   │   ├── Card.vue
│   │   │   ├── DataTable.vue
│   │   │   └── Modal.vue
│   │   └── layout/             # Layout components
│   │       ├── Sidebar.vue
│   │       └── TopNav.vue
│   ├── views/                  # Page components
│   │   ├── Login.vue
│   │   ├── Dashboard.vue
│   │   ├── Universities.vue
│   │   ├── Seasons.vue
│   │   ├── Intakes.vue
│   │   ├── Roles.vue
│   │   ├── Permissions.vue
│   │   ├── Applications.vue
│   │   ├── AutoProcessing.vue
│   │   ├── Finance.vue
│   │   ├── AccountManagement.vue
│   │   └── Settings.vue
│   ├── layouts/                # Layout wrappers
│   │   └── DashboardLayout.vue
│   ├── stores/                 # Pinia stores
│   │   └── auth.js
│   ├── services/               # API services
│   │   └── api.js
│   ├── router/                 # Vue Router configuration
│   │   └── index.js
│   ├── style.css               # Global styles
│   ├── App.vue                 # Root component
│   └── main.js                 # Application entry point
├── index.html                  # HTML template
├── package.json                # Dependencies
├── vite.config.js              # Vite configuration
├── tailwind.config.js          # Tailwind configuration
└── postcss.config.js           # PostCSS configuration
```

## Installation

1. **Install Dependencies**
   ```bash
   cd dashboard
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm run dev
   ```

3. **Build for Production**
   ```bash
   npm run build
   ```

## Configuration

### API Configuration

The dashboard is configured to proxy API requests to `http://localhost:8000` (Django backend). Update the proxy configuration in `vite.config.js` if your backend runs on a different port.

### Authentication

The dashboard supports multiple authentication methods:

1. **Email + Password**: Traditional login with email and password
2. **Phone + Password**: Login with phone number and password
3. **Student ID + OTP**: Login with student ID and 6-digit OTP token

### Environment Variables

Create a `.env` file in the dashboard root:

```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_APP_NAME=University Management System
```

## Usage

### Login

1. Navigate to `/login`
2. Select your preferred login method
3. Choose your university
4. Enter credentials or student ID
5. Complete authentication process

### Dashboard Navigation

- **Dashboard**: Overview and statistics
- **Universities**: Manage universities and configurations
- **Seasons**: Manage academic seasons
- **Intakes**: Manage admission intakes
- **Roles**: Manage user roles and permissions
- **Applications**: Review and process applications
- **Auto Processing**: Configure automated processing
- **Finance**: Manage fees, payments, and financial operations
- **Account Management**: Switch accounts and merge accounts
- **Settings**: Configure system settings

### Key Features

#### Multi-Authentication
- Support for email, phone, and student ID authentication
- OTP-based authentication for student ID login
- Secure token-based authentication

#### Account Management
- Switch between multiple university accounts
- Merge multiple accounts into one
- Role-based access control per account

#### Application Processing
- Manual application review and approval
- Automated processing based on qualifications
- Document verification and management
- Status tracking and notifications

#### Financial Management
- Fee type and structure management
- Invoice generation and tracking
- Payment processing and recording
- Financial reporting and analytics

## API Integration

The dashboard integrates with the Django backend through RESTful APIs. All API calls are handled through the centralized `api.js` service with:

- Automatic authentication token handling
- Request/response interceptors
- Error handling and user feedback
- Loading states and progress indicators

## Styling

The dashboard uses Tailwind CSS with a custom design system:

- **Colors**: Primary blue, success green, warning yellow, error red
- **Typography**: Inter font family with consistent sizing
- **Components**: Reusable UI components with consistent styling
- **Responsive**: Mobile-first responsive design

## Development

### Adding New Pages

1. Create a new Vue component in `src/views/`
2. Add the route in `src/router/index.js`
3. Add navigation link in `src/components/layout/Sidebar.vue`

### Adding New Components

1. Create component in appropriate directory (`ui/` or `layout/`)
2. Export and import where needed
3. Follow existing component patterns and styling

### State Management

Use Pinia stores for global state management:

```javascript
// Example store usage
import { useAuthStore } from '@/stores/auth'

const authStore = useAuthStore()
await authStore.login(credentials)
```

## Deployment

### Production Build

```bash
npm run build
```

### Docker Deployment

```dockerfile
FROM node:18-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Contributing

1. Follow Vue.js best practices
2. Use TypeScript for type safety (optional)
3. Write tests for new features
4. Follow the existing code style and patterns
5. Update documentation for new features

## License

This project is part of the University Management System and follows the same licensing terms.
