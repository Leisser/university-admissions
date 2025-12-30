# University Management System

A comprehensive university management system with separate dashboard and student portal applications, built with Django backend and Vue.js frontend.

## 📁 Project Structure

```
admission/
├── dashboard/                 # Admin Dashboard (Vue.js)
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── studentportal/            # Student Portal (Vue.js)
│   ├── src/
│   ├── package.json
│   └── vite.config.js
├── university/               # Django Backend
│   ├── core/
│   ├── admissions/
│   ├── accounts/
│   ├── finance/
│   ├── manage.py
│   ├── docker-compose.yml
│   └── requirements.txt
├── build_frontend.sh         # Build script for frontend
├── dev_frontend.sh          # Development script for frontend
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- PostgreSQL
- Redis
- Docker and Docker Compose (optional)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd admission
```

### 2. Backend Setup

```bash
cd university

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Setup environment variables
cp env_example.txt .env
# Edit .env with your configuration

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load sample data
python manage.py setup_admissions_data
```

### 3. Frontend Setup

```bash
# Install dashboard dependencies
cd dashboard
npm install
cd ..

# Install student portal dependencies
cd studentportal
npm install
cd ..
```

### 4. Development Mode

#### Option A: Full Stack with Docker

```bash
# Build frontend applications
./build_frontend.sh

# Start all services with Docker
cd university
docker-compose up --build
```

Access at:
- Dashboard: http://localhost/dashboard/
- Student Portal: http://localhost/studentportal/
- Admin: http://localhost/admin/

#### Option B: Development Servers

```bash
# Start frontend development servers
./dev_frontend.sh

# In another terminal, start Django backend
cd university
python manage.py runserver
```

Access at:
- Dashboard: http://localhost:5173
- Student Portal: http://localhost:5174
- Django API: http://localhost:8000

## 🏗️ Architecture

### Backend (Django)

- **Core App**: User management, authentication, permissions
- **Admissions App**: Application processing, notifications, analytics
- **Accounts App**: Account management and switching
- **Finance App**: Payment processing, invoicing, financial reports

### Frontend (Vue.js)

- **Dashboard**: Administrative interface for staff and management
- **Student Portal**: Student-facing interface for applications and records

### Infrastructure

- **PostgreSQL**: Primary database
- **Redis**: Caching, sessions, and message broker
- **Celery**: Background task processing
- **Nginx**: Reverse proxy and static file serving

## 🛠️ Development

### Frontend Development

```bash
# Start development servers for both applications
./dev_frontend.sh

# Or start individually:
cd dashboard && npm run dev
cd studentportal && npm run dev
```

### Backend Development

```bash
cd university

# Run Django development server
python manage.py runserver

# Run Celery worker (in another terminal)
celery -A university_management worker --loglevel=info

# Run Celery beat scheduler (in another terminal)
celery -A university_management beat --loglevel=info
```

### Building for Production

```bash
# Build frontend applications
./build_frontend.sh

# The script will:
# 1. Build both dashboard and student portal
# 2. Copy built files to Django static directory
# 3. Collect Django static files
```

## 📊 Features

### Dashboard Features

- **User Management**: Create and manage users, roles, and permissions
- **Admission Management**: Process applications, manage deadlines, track progress
- **Financial Management**: Handle payments, generate invoices, manage financial aid
- **Analytics**: Comprehensive reporting and analytics dashboard
- **System Administration**: Monitor system health, manage integrations

### Student Portal Features

- **Application Management**: Submit and track applications
- **Document Upload**: Upload required documents
- **Payment Processing**: Pay application and tuition fees
- **Academic Records**: View grades, transcripts, and academic progress
- **Communication**: Receive notifications and updates

### System Features

- **Multi-University Support**: Each university operates independently
- **Role-Based Access Control**: Granular permissions system
- **Real-time Notifications**: Email and SMS notifications
- **Background Processing**: Celery-powered task processing
- **API-First Design**: RESTful APIs for all operations
- **Comprehensive Logging**: Detailed audit trails and monitoring

## 🔧 Configuration

### Environment Variables

Key environment variables in `university/.env`:

```bash
# Database
DATABASE_URL=postgresql://user:password@localhost:5432/university_management

# Redis
REDIS_URL=redis://localhost:6379/0
CELERY_BROKER_URL=redis://localhost:6379/0

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

### Frontend Configuration

Both frontend applications use Vite for building and development:

- **Dashboard**: Port 5173 (development), `/dashboard/` (production)
- **Student Portal**: Port 5174 (development), `/studentportal/` (production)

## 🐳 Docker Deployment

For production deployment with Docker:

```bash
# Build frontend applications
./build_frontend.sh

# Start all services
cd university
docker-compose up -d --build
```

See `university/DOCKER_README.md` for detailed Docker setup instructions.

## 📈 Monitoring

### Health Checks

- **System Health**: http://localhost/health/
- **Celery Flower**: http://localhost:5555
- **Redis Commander**: http://localhost:8081

### Management Commands

```bash
cd university

# Check Celery status
python manage.py celery_status

# Check Redis status
python manage.py redis_status

# Generate system report
python manage.py generate_system_report
```

## 🧪 Testing

```bash
cd university

# Run Django tests
python manage.py test

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

## 📚 API Documentation

The system provides comprehensive REST APIs:

- **Core APIs**: `/api/core/` - User and account management
- **Admissions APIs**: `/api/admissions/` - Application processing
- **Finance APIs**: `/api/finance/` - Payment and financial management

API documentation is available at `/api/docs/` when running the development server.

## 🔒 Security

- **Authentication**: JWT-based authentication
- **Authorization**: Role-based access control
- **Rate Limiting**: API rate limiting with Redis
- **CORS**: Configured for frontend applications
- **HTTPS**: SSL/TLS support in production
- **Input Validation**: Comprehensive input validation and sanitization

## 🚀 Deployment

### Production Checklist

1. **Environment Setup**
   - Set `DEBUG=False`
   - Configure production database
   - Set up Redis with authentication
   - Configure email settings

2. **Security**
   - Change default passwords
   - Enable HTTPS
   - Configure firewall rules
   - Set up monitoring

3. **Performance**
   - Configure Redis caching
   - Set up CDN for static files
   - Optimize database queries
   - Configure load balancing

4. **Monitoring**
   - Set up health checks
   - Configure logging
   - Set up error tracking
   - Monitor performance metrics

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For issues and questions:

1. Check the documentation
2. Review the logs
3. Check GitHub issues
4. Contact the development team

## 🔄 Updates

To update the system:

```bash
# Pull latest changes
git pull origin main

# Update backend dependencies
cd university
pip install -r requirements.txt
python manage.py migrate

# Update frontend dependencies
cd ../dashboard
npm install
cd ../studentportal
npm install

# Rebuild frontend
cd ..
./build_frontend.sh
```
