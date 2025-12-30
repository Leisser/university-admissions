from django.core.management.base import BaseCommand
from core.models import Permission


class Command(BaseCommand):
    help = 'Create basic permissions for the system'

    def handle(self, *args, **options):
        permissions_data = [
            # Roles & Permissions
            {
                'code': 'roles.manage',
                'name': 'Manage Roles',
                'description': 'Can manage roles and permissions',
                'module': 'roles'
            },
            {
                'code': 'roles.view',
                'name': 'View Roles',
                'description': 'Can view roles and permissions',
                'module': 'roles'
            },
            
            # Users
            {
                'code': 'users.manage',
                'name': 'Manage Users',
                'description': 'Can create, update, and delete users',
                'module': 'users'
            },
            {
                'code': 'users.view',
                'name': 'View Users',
                'description': 'Can view user information',
                'module': 'users'
            },
            
            # Students
            {
                'code': 'students.manage',
                'name': 'Manage Students',
                'description': 'Can create, update, and delete student records',
                'module': 'students'
            },
            {
                'code': 'students.view',
                'name': 'View Students',
                'description': 'Can view student information',
                'module': 'students'
            },
            
            # Universities
            {
                'code': 'universities.manage',
                'name': 'Manage Universities',
                'description': 'Can create, update, and delete university branches',
                'module': 'universities'
            },
            {
                'code': 'universities.view',
                'name': 'View Universities',
                'description': 'Can view university information',
                'module': 'universities'
            },
            
            # Programs
            {
                'code': 'programs.manage',
                'name': 'Manage Programs',
                'description': 'Can create, update, and delete programs',
                'module': 'programs'
            },
            {
                'code': 'programs.view',
                'name': 'View Programs',
                'description': 'Can view program information',
                'module': 'programs'
            },
            
            # Applications
            {
                'code': 'applications.manage',
                'name': 'Manage Applications',
                'description': 'Can create, update, and delete applications',
                'module': 'applications'
            },
            {
                'code': 'applications.view',
                'name': 'View Applications',
                'description': 'Can view application information',
                'module': 'applications'
            },
            
            # Staff
            {
                'code': 'staff.access',
                'name': 'Staff Access',
                'description': 'Can access staff dashboard and features',
                'module': 'staff'
            },
        ]
        
        created_count = 0
        updated_count = 0
        
        for perm_data in permissions_data:
            permission, created = Permission.objects.get_or_create(
                code=perm_data['code'],
                defaults={
                    'name': perm_data['name'],
                    'description': perm_data['description'],
                    'module': perm_data['module']
                }
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'Created permission: {permission.name} ({permission.code})')
                )
            else:
                # Update existing permission if needed
                updated = False
                if permission.name != perm_data['name']:
                    permission.name = perm_data['name']
                    updated = True
                if permission.description != perm_data['description']:
                    permission.description = perm_data['description']
                    updated = True
                if permission.module != perm_data['module']:
                    permission.module = perm_data['module']
                    updated = True
                
                if updated:
                    permission.save()
                    updated_count += 1
                    self.stdout.write(
                        self.style.WARNING(f'Updated permission: {permission.name} ({permission.code})')
                    )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'\nPermission creation completed!\n'
                f'Created: {created_count} permissions\n'
                f'Updated: {updated_count} permissions\n'
                f'Total permissions in system: {Permission.objects.count()}'
            )
        )
