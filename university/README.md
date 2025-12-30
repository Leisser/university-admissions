# University Management System

A comprehensive university management system built with Django, Vue.js, and modern web technologies.

## 🏗️ System Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Admin         │    │   Student       │    │   API           │
│   Dashboard     │    │   Portal        │    │   Backend       │
│   (Vue.js)      │    │   (Vue.js)      │    │   (Django)      │
│   Port: 3001    │    │   Port: 3002    │    │   Port: 8000    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                        ┌─────────────────┐
                        │     Nginx       │
                        │   Load Balancer │
                        │   Port: 80/443  │
                        └─────────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         │                       │                       │
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   PostgreSQL    │    │     Redis       │    │    Celery       │
│   Database      │    │     Cache       │    │   Background    │
│   Port: 5432    │    │   Port: 6379    │    │     Tasks       │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 🌐 Subdomains

- **`admissions-api.cloudandpillar.tech`** - Django REST API
- **`admissions-admin.cloudandpillar.tech`** - Admin Dashboard
- **`students.cloudandpillar.tech`** - Student Portal
- **`admissions-db.cloudandpillar.tech`** - pgAdmin Database Management

## 🚀 Quick Start

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+
- Git

### Development Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd university-management
   ```

2. **Start development environment**
   ```bash
   docker-compose up -d
   ```

3. **Access the applications**
   - API: http://localhost:8000/api/
   - Admin Dashboard: http://localhost:3001/
   - Student Portal: http://localhost:3002/
   - Database Admin: http://localhost:8000/admin/

### Production Deployment

1. **Configure environment**
   ```bash
   cp production.env.example production.env
   # Edit production.env with your settings
   ```

2. **Deploy to production**
   ```bash
   ./deploy.sh
   ```

3. **Verify deployment**
   ```bash
   ./health-check.sh
   ```

## 📁 Project Structure

```
university-management/
├── admissions/                 # Admissions app
├── accounts/                   # User accounts app
├── core/                       # Core functionality
├── finance/                    # Finance management
├── dashboard/                  # Admin dashboard (Vue.js)
├── studentportal/              # Student portal (Vue.js)
├── nginx/                      # Nginx configuration
├── database/                   # Database initialization
├── docker-compose.yml          # Development environment
├── docker-compose.prod.yml     # Production environment
├── production.env              # Production configuration
├── deploy.sh                   # Deployment script
├── backup.sh                   # Backup script
├── restore.sh                  # Restore script
├── health-check.sh             # Health check script
└── DEPLOYMENT.md               # Deployment guide
```

## 🛠️ Technology Stack

### Backend
- **Django 4.2** - Web framework
- **Django REST Framework** - API framework
- **PostgreSQL** - Database
- **pgAdmin** - Database administration
- **Redis** - Caching and task queue
- **Celery** - Background tasks
- **Gunicorn** - WSGI server

### Frontend
- **Vue.js 3** - Frontend framework
- **Vite** - Build tool
- **Tailwind CSS** - Styling
- **Pinia** - State management
- **Vue Router** - Routing
- **Axios** - HTTP client

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Orchestration
- **Nginx** - Reverse proxy
- **Git** - Version control

## 📊 Features

### Admin Dashboard
- University management
- Student management
- Program management
- Application processing
- Financial management
- User management
- System monitoring

### Student Portal
- Application submission
- Document upload
- Application tracking
- Academic records
- Financial information
- Communication

### API Backend
- RESTful API
- Database Admin (pgAdmin)
- Authentication & authorization
- Data validation
- Background processing
- File management
- Email notifications

## 🔧 Development

### Running Tests

```bash
# Backend tests
docker-compose exec web python manage.py test

# Frontend tests
cd dashboard && npm test
cd studentportal && npm test
```

### Code Quality

```bash
# Backend linting
docker-compose exec web flake8 .
docker-compose exec web black .

# Frontend linting
cd dashboard && npm run lint
cd studentportal && npm run lint
```

### Database Management

```bash
# Create migrations
docker-compose exec web python manage.py makemigrations

# Apply migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser
```

## 📈 Monitoring

### Health Checks

```bash
# Check system health
./health-check.sh

# View service logs
docker-compose logs -f web
docker-compose logs -f nginx
```

### Performance Monitoring

- Container resource usage
- Database performance
- API response times
- Error rates

## 💾 Backup & Restore

### Create Backup

```bash
./backup.sh
```

### Restore from Backup

```bash
./restore.sh backups/20241230_143022
```

## 🔒 Security

### Authentication
- Session-based authentication
- Token-based authentication
- Role-based access control
- CSRF protection

### Data Protection
- Input validation
- SQL injection prevention
- XSS protection
- Secure file uploads

### Infrastructure Security
- Container security
- Network isolation
- SSL/TLS encryption
- Regular security updates

## 🚀 Deployment

### Development
```bash
docker-compose up -d
```

### Production
```bash
./deploy.sh
```

### Staging
```bash
docker-compose -f docker-compose.staging.yml up -d
```

## 📚 Documentation

- [Deployment Guide](DEPLOYMENT.md)
- [API Documentation](COMPLETE_API_DOCUMENTATION.md)
- [Dashboard Documentation](UNIVERSITY_DASHBOARD_DOCUMENTATION.md)
- [Student Portal Documentation](STUDENT_PORTAL_DOCUMENTATION.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

1. Check the documentation
2. Review the troubleshooting guide
3. Create an issue on GitHub
4. Contact the development team

## 🎯 Roadmap

### Version 1.1
- [ ] Mobile app
- [ ] Advanced reporting
- [ ] Integration with external systems
- [ ] Performance optimizations

### Version 1.2
- [ ] Multi-language support
- [ ] Advanced analytics
- [ ] API versioning
- [ ] Microservices architecture

---

**Built with ❤️ for educational institutions**