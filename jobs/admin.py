from django.contrib import admin
from .models import Job, Application, Category, SavedJob

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company_name', 'location', 'job_type', 'is_active', 'posted_at']
    list_filter = ['is_active', 'job_type', 'category']
    search_fields = ['title', 'company_name']

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['candidate', 'job', 'status', 'applied_at']
    list_filter = ['status']

admin.site.register(Category)
admin.site.register(SavedJob)
