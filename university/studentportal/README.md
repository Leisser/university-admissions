# University Student Portal

A comprehensive Vue.js application for university student applications and management, built with modern web technologies and beautiful design.

## 🚀 Features

### Multi-Method Authentication
- **Email + Password** authentication
- **Phone + Password** authentication  
- **Student ID + OTP** authentication with 2-step process
- University selection for all methods
- Account switching between multiple university accounts

### Complete Application Journey
- **Program Selection** with detailed information
- **Personal Information** collection
- **Contact Information** management
- **Guardian Information** for applicants
- **Document Upload** with validation
- **Application Tracking** with real-time status updates
- **Progress Monitoring** with completion percentages

### Document Management
- **Drag & Drop** file upload interface
- **File Type Validation** and size limits
- **Upload Progress** tracking
- **Document Verification** status
- **Document Library** for easy access

### Application Tracking
- **Real-time Status** updates
- **Progress Indicators** with completion percentages
- **Timeline Tracking** from submission to decision
- **Notification System** for important updates
- **Processing Time** monitoring

### Financial Management
- **Fee Payment** integration
- **Payment History** tracking
- **Receipt Generation** and storage
- **Financial Aid** information

### Student Dashboard
- **Application Overview** with statistics
- **Quick Actions** for common tasks
- **Recent Activity** feed
- **Notification Center**
- **Profile Management**

## 🛠 Technology Stack

- **Vue.js 3** with Composition API
- **Pinia** for state management
- **Vue Router** for navigation
- **Tailwind CSS** for styling
- **Axios** for API communication
- **Vite** for build tooling
- **Heroicons** for icons
- **Vue Toastification** for notifications

## 📦 Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd studentportal
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Start development server**
   ```bash
   npm run dev
   ```

4. **Build for production**
   ```bash
   npm run build
   ```

## 🏗 Project Structure

```
src/
├── components/
│   ├── ui/                 # Reusable UI components
│   │   ├── Button.vue
│   │   ├── Input.vue
│   │   ├── Select.vue
│   │   ├── Card.vue
│   │   ├── Modal.vue
│   │   ├── FileUpload.vue
│   │   ├── ProgressBar.vue
│   │   ├── Badge.vue
│   │   └── Alert.vue
│   └── layout/             # Layout components
│       ├── Header.vue
│       └── Sidebar.vue
├── layouts/                # Page layouts
│   └── StudentLayout.vue
├── views/                  # Page components
│   ├── Login.vue
│   ├── Register.vue
│   ├── Dashboard.vue
│   ├── Applications.vue
│   ├── CreateApplication.vue
│   ├── ApplicationDetails.vue
│   ├── Documents.vue
│   ├── Profile.vue
│   ├── Payments.vue
│   ├── Enrollment.vue
│   └── StudentDashboard.vue
├── stores/                 # Pinia stores
│   └── auth.js
├── services/               # API services
│   └── api.js
├── router/                 # Vue Router configuration
│   └── index.js
├── style.css              # Global styles
├── main.js                # Application entry point
└── App.vue                # Root component
```

## 🎨 Design System

### Color Palette
- **Primary**: Blue (#2563eb) - Main brand color
- **Secondary**: Slate (#64748b) - Supporting colors
- **Success**: Green (#059669) - Success states
- **Warning**: Orange (#d97706) - Warning states
- **Error**: Red (#dc2626) - Error states
- **Info**: Cyan (#0891b2) - Information states

### Typography
- **Font Family**: Inter, system-ui, sans-serif
- **Headings**: 24px, 20px, 18px, 16px
- **Body**: 14px, 12px
- **Line Height**: 1.5

### Spacing
- **Base Unit**: 4px
- **Margins**: 8px, 16px, 24px, 32px, 48px
- **Padding**: 8px, 16px, 24px, 32px

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the root directory:

```env
VITE_API_BASE_URL=http://localhost:8000/api
VITE_APP_NAME=University Student Portal
```

### API Configuration
The application is configured to proxy API requests to `http://localhost:8000` during development. Update the `vite.config.js` file to match your backend server configuration.

## 📱 Responsive Design

The application is fully responsive and optimized for:
- **Mobile**: 320px - 768px
- **Tablet**: 768px - 1024px
- **Desktop**: 1024px+

### Mobile Features
- Touch-friendly interfaces
- Collapsible navigation
- Optimized forms
- Swipe gestures support

## 🔐 Security Features

- JWT token management
- CSRF protection
- File upload validation
- Input sanitization
- Rate limiting support
- Secure authentication flows

## 🚀 Performance Optimization

- Lazy loading components
- Image optimization
- Code splitting
- Caching strategies
- Bundle optimization
- Tree shaking

## 📊 State Management

### Pinia Stores
- **Auth Store**: User authentication and session management
- **Applications Store**: Application data and status tracking
- **Documents Store**: Document upload and management
- **Profile Store**: User profile information

## 🔄 API Integration

### Authentication Endpoints
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `POST /api/auth/initiate-student-id-login/` - Student ID login initiation
- `GET /api/auth/current-user/` - Get current user
- `POST /api/auth/switch-account/` - Switch active account

### Application Endpoints
- `GET /api/admissions/applications/` - List applications
- `POST /api/admissions/applications/` - Create application
- `GET /api/admissions/applications/{id}/` - Get application details
- `PUT /api/admissions/applications/{id}/` - Update application
- `POST /api/admissions/applications/{id}/submit/` - Submit application

### Document Endpoints
- `GET /api/admissions/documents/` - List documents
- `POST /api/admissions/documents/` - Upload document
- `GET /api/admissions/documents/{id}/` - Get document details
- `DELETE /api/admissions/documents/{id}/` - Delete document

## 🧪 Testing

```bash
# Run tests
npm run test

# Run tests with coverage
npm run test:coverage

# Run linting
npm run lint

# Format code
npm run format
```

## 📦 Build & Deployment

### Development
```bash
npm run dev
```

### Production Build
```bash
npm run build
```

### Preview Production Build
```bash
npm run preview
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, email support@university-portal.com or join our Slack channel.

## 🙏 Acknowledgments

- Vue.js team for the amazing framework
- Tailwind CSS for the utility-first CSS framework
- Heroicons for the beautiful icon set
- All contributors who helped make this project possible
