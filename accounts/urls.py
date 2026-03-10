from django.urls import path
from . import views

urlpatterns = [
    path('register/candidate/', views.register_candidate, name='register_candidate'),
    path('register/employer/', views.register_employer, name='register_employer'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/candidate/', views.candidate_dashboard, name='candidate_dashboard'),
    path('dashboard/employer/', views.employer_dashboard, name='employer_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.admin_users, name='admin_users'),
    path('admin/users/delete/<int:user_id>/', views.admin_delete_user, name='admin_delete_user'),
    path('admin/jobs/', views.admin_jobs, name='admin_jobs'),
    path('admin/jobs/delete/<int:job_id>/', views.admin_delete_job, name='admin_delete_job'),
    path('admin/applications/', views.admin_applications, name='admin_applications'),
    path('profile/candidate/edit/', views.edit_candidate_profile, name='edit_candidate_profile'),
    path('profile/employer/edit/', views.edit_employer_profile, name='edit_employer_profile'),
]
