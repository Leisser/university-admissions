from django.contrib import admin
from .models import Complaint

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('title', 'complainer', 'category', 'status', 'created_at')
    list_filter = ('category', 'status', 'created_at')
    search_fields = ('title', 'description', 'complainer__email', 'complainer__first_name', 'complainer__last_name')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': ('complainer', 'title', 'description', 'category', 'status')
        }),
        ('Targets', {
            'fields': ('target_user', 'target_university', 'target_school', 'target_faculty')
        }),
        ('Evidence', {
            'fields': ('evidence',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at')
        }),
    )
