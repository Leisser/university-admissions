import uuid
from django.db import models
from django.conf import settings
from core.models import University
from academics.models.organization import School, Faculty

class Complaint(models.Model):
    """
    Model to handle complaints about Users, University, Branch (School), or Faculty.
    """
    CATEGORY_CHOICES = [
        ('user', 'User (Student/Staff)'),
        ('university', 'University'),
        ('branch', 'Branch (School/College)'),
        ('faculty', 'Faculty Member'),
    ]

    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('resolved', 'Resolved'),
        ('dismissed', 'Dismissed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    complainer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='complaints_filed')
    university = models.ForeignKey(University, on_delete=models.CASCADE, related_name='all_complaints', help_text="University this complaint belongs to")
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    
    # Targets
    target_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints_received', help_text="Target if category is User")
    target_university = models.ForeignKey(University, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints', help_text="Target if category is University")
    target_school = models.ForeignKey(School, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints', help_text="Target if category is Branch")
    target_faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, blank=True, related_name='complaints', help_text="Target if category is Faculty Member")

    title = models.CharField(max_length=255)
    description = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    evidence = models.FileField(upload_to='complaints/evidence/', null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at'] 
        verbose_name = "Complaint"
        verbose_name_plural = "Complaints"

    def __str__(self):
        return f"{self.title} ({self.get_status_display()})"
