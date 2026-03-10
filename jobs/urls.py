from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('jobs/', views.job_list, name='job_list'),
    path('jobs/<int:job_id>/', views.job_detail, name='job_detail'),
    path('jobs/<int:job_id>/apply/', views.apply_job, name='apply_job'),
    path('jobs/<int:job_id>/save/', views.save_job, name='save_job'),
    path('jobs/<int:job_id>/edit/', views.edit_job, name='edit_job'),
    path('jobs/<int:job_id>/delete/', views.delete_job, name='delete_job'),
    path('jobs/<int:job_id>/applicants/', views.view_applicants, name='view_applicants'),
    path('jobs/post/', views.post_job, name='post_job'),
    path('applications/<int:application_id>/status/', views.update_application_status, name='update_application_status'),
    path('saved-jobs/', views.saved_jobs, name='saved_jobs'),
    path('contact/', views.contact, name='contact'),
    path('api/location-suggestions/', views.location_suggestions, name='location_suggestions'),
]
