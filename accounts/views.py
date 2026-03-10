from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseForbidden
from .forms import (CandidateRegistrationForm, EmployerRegistrationForm,
                    CandidateProfileForm, EmployerProfileForm, UserUpdateForm)
from .models import User, CandidateProfile, EmployerProfile
from jobs.models import Application, Job


def register_candidate(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CandidateRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Account created successfully! Welcome to JobPortal.')
            return redirect('candidate_dashboard')
    else:
        form = CandidateRegistrationForm()
    return render(request, 'accounts/register_candidate.html', {'form': form})


def register_employer(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = EmployerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')
            messages.success(request, 'Employer account created! Start posting jobs now.')
            return redirect('employer_dashboard')
    else:
        form = EmployerRegistrationForm()
    return render(request, 'accounts/register_employer.html', {'form': form})


def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            next_url = request.GET.get('next')
            if next_url:
                return redirect(next_url)
            if user.is_admin_user():
                return redirect('admin_dashboard')
            elif user.is_employer():
                return redirect('employer_dashboard')
            else:
                return redirect('candidate_dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')


@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def candidate_dashboard(request):
    if not request.user.is_candidate():
        return redirect('home')
    profile, _ = CandidateProfile.objects.get_or_create(user=request.user)
    applications = Application.objects.filter(candidate=request.user).select_related('job', 'job__employer')
    return render(request, 'accounts/candidate_dashboard.html', {
        'profile': profile,
        'applications': applications,
        'total_applied': applications.count(),
        'pending': applications.filter(status='applied').count(),
        'selected': applications.filter(status='selected').count(),
        'rejected': applications.filter(status='rejected').count(),
    })


@login_required
def employer_dashboard(request):
    if not request.user.is_employer():
        return redirect('home')
    profile, _ = EmployerProfile.objects.get_or_create(user=request.user, defaults={'company_name': request.user.username})
    jobs = Job.objects.filter(employer=request.user)
    recent_applications = Application.objects.filter(job__employer=request.user).select_related('candidate', 'job').order_by('-applied_at')[:10]
    return render(request, 'accounts/employer_dashboard.html', {
        'profile': profile,
        'jobs': jobs,
        'recent_applications': recent_applications,
        'total_jobs': jobs.count(),
        'active_jobs': jobs.filter(is_active=True).count(),
        'total_applications': Application.objects.filter(job__employer=request.user).count(),
    })


@login_required
def admin_dashboard(request):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    users = User.objects.all()
    jobs = Job.objects.all()
    applications = Application.objects.all()
    return render(request, 'admin_panel/dashboard.html', {
        'total_users': users.count(),
        'total_candidates': users.filter(role='candidate').count(),
        'total_employers': users.filter(role='employer').count(),
        'total_jobs': jobs.count(),
        'active_jobs': jobs.filter(is_active=True).count(),
        'total_applications': applications.count(),
        'recent_users': users.order_by('-date_joined')[:5],
        'recent_jobs': jobs.order_by('-posted_at')[:5],
    })


@login_required
def admin_users(request):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    users = User.objects.all().order_by('-date_joined')
    return render(request, 'admin_panel/users.html', {'users': users})


@login_required
def admin_delete_user(request, user_id):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    user = get_object_or_404(User, id=user_id)
    if user != request.user:
        user.delete()
        messages.success(request, 'User deleted successfully.')
    return redirect('admin_users')


@login_required
def admin_jobs(request):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    jobs = Job.objects.all().select_related('employer').order_by('-posted_at')
    return render(request, 'admin_panel/jobs.html', {'jobs': jobs})


@login_required
def admin_delete_job(request, job_id):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    job = get_object_or_404(Job, id=job_id)
    job.delete()
    messages.success(request, 'Job deleted successfully.')
    return redirect('admin_jobs')


@login_required
def admin_applications(request):
    if not request.user.is_admin_user():
        return HttpResponseForbidden()
    applications = Application.objects.all().select_related('candidate', 'job').order_by('-applied_at')
    return render(request, 'admin_panel/applications.html', {'applications': applications})


@login_required
def edit_candidate_profile(request):
    if not request.user.is_candidate():
        return redirect('home')
    profile, _ = CandidateProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        # Handle clear profile picture
        if request.POST.get('clear_profile_picture') == '1':
            if request.user.profile_picture:
                request.user.profile_picture.delete(save=False)
                request.user.profile_picture = None
                request.user.save()
        form = CandidateProfileForm(request.POST, request.FILES, instance=profile)
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid() and user_form.is_valid():
            form.save()
            user_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('candidate_dashboard')
    else:
        form = CandidateProfileForm(instance=profile)
        user_form = UserUpdateForm(instance=request.user)
    return render(request, 'accounts/edit_profile.html', {'form': form, 'user_form': user_form})


@login_required
def edit_employer_profile(request):
    if not request.user.is_employer():
        return redirect('home')
    profile, _ = EmployerProfile.objects.get_or_create(user=request.user, defaults={'company_name': request.user.username})
    if request.method == 'POST':
        # Handle clear logo
        if request.POST.get('clear_company_logo') == '1':
            if profile.company_logo:
                profile.company_logo.delete(save=False)
                profile.company_logo = None
                profile.save()
        form = EmployerProfileForm(request.POST, request.FILES, instance=profile)
        user_form = UserUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid() and user_form.is_valid():
            form.save()
            user_form.save()
            messages.success(request, 'Company profile updated!')
            return redirect('employer_dashboard')
    else:
        form = EmployerProfileForm(instance=profile)
        user_form = UserUpdateForm(instance=request.user)
    return render(request, 'accounts/edit_employer_profile.html', {'form': form, 'user_form': user_form})
