#!/usr/bin/env python
"""
Script to create the superuser for University Management System
Run this after the database is set up and migrations are complete
"""

import os
import sys
import django

# Add the project directory to Python path
sys.path.append('/app')

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'university_management.settings')
django.setup()

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

User = get_user_model()

def create_superuser():
    """Create the superuser with specified details"""
    
    email = 'enoch.mbuga@gmail.com'
    password = 'poppush123'
    first_name = 'Enoch'
    last_name = 'Mbuga'
    phone_number = '256784794197'
    
    try:
        # Check if user already exists
        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            user.is_superuser = True
            user.is_staff = True
            user.is_active = True
            user.first_name = first_name
            user.last_name = last_name
            user.phone_number = phone_number
            user.set_password(password)
            user.save()
            
            print(f'✅ Successfully updated existing superuser: {email}')
        else:
            # Create new superuser
            user = User.objects.create_superuser(
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                phone_number=phone_number
            )
            
            print(f'✅ Successfully created superuser: {email}')

        print(f'📧 Email: {email}')
        print(f'🔑 Password: {password}')
        print(f'👤 Name: {first_name} {last_name}')
        print(f'📱 Phone: {phone_number}')
        print(f'🌐 Admin URL: http://localhost:8000/admin/')
        
        return True

    except ValidationError as e:
        print(f'❌ Validation error: {str(e)}')
        return False
    except Exception as e:
        print(f'❌ Error creating superuser: {str(e)}')
        return False

if __name__ == '__main__':
    success = create_superuser()
    sys.exit(0 if success else 1)
