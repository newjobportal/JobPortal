from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponseForbidden, FileResponse, JsonResponse
from .models import Job, Category, Application, SavedJob
from .forms import JobPostForm, JobApplicationForm, JobSearchForm, ApplicationStatusForm
from accounts.models import User, EmployerProfile


def location_suggestions(request):
    """Return job locations and company locations that match the query."""
    q = request.GET.get('q', '').strip()
    if len(q) < 2:
        return JsonResponse({'results': []})
    # Get distinct job locations matching query
    job_locs = list(
        Job.objects.filter(location__icontains=q, is_active=True)
        .values_list('location', flat=True)
        .distinct()[:10]
    )
    # Get distinct company locations matching query
    company_locs = list(
        EmployerProfile.objects.filter(location__icontains=q)
        .exclude(location='')
        .values_list('location', flat=True)
        .distinct()[:5]
    )
    # Merge and deduplicate
    seen = set()
    results = []
    for loc in job_locs + company_locs:
        key = loc.strip().lower()
        if key not in seen:
            seen.add(key)
            results.append(loc.strip())
    return JsonResponse({'results': results[:12]})


def home(request):
    featured_jobs = Job.objects.filter(is_active=True).order_by('-posted_at')[:6]
    categories = Category.objects.all()
    total_jobs = Job.objects.filter(is_active=True).count()
    total_categories = Category.objects.count()
    total_companies = User.objects.filter(role='employer').count()
    return render(request, 'jobs/home.html', {
        'featured_jobs': featured_jobs,
        'categories': categories,
        'total_jobs': total_jobs,
        'total_categories': total_categories,
        'total_companies': total_companies,
    })


def job_list(request):
    form = JobSearchForm(request.GET)
    jobs = Job.objects.filter(is_active=True)

    keyword = request.GET.get('keyword', '')
    location = request.GET.get('location', '')
    category = request.GET.get('category', '')
    job_type = request.GET.get('job_type', '')
    experience = request.GET.get('experience_level', '')

    if keyword:
        jobs = jobs.filter(
            Q(title__icontains=keyword) |
            Q(description__icontains=keyword) |
            Q(company_name__icontains=keyword) |
            Q(skills_required__icontains=keyword)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)
    if category:
        jobs = jobs.filter(category__slug=category)
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    if experience:
        jobs = jobs.filter(experience_level=experience)

    # Mark saved jobs for authenticated users
    saved_job_ids = []
    applied_job_ids = []
    if request.user.is_authenticated and request.user.is_candidate():
        saved_job_ids = list(SavedJob.objects.filter(user=request.user).values_list('job_id', flat=True))
        applied_job_ids = list(Application.objects.filter(candidate=request.user).values_list('job_id', flat=True))

    return render(request, 'jobs/job_list.html', {
        'jobs': jobs,
        'form': form,
        'total_results': jobs.count(),
        'saved_job_ids': saved_job_ids,
        'applied_job_ids': applied_job_ids,
    })


def job_detail(request, job_id):
    job = get_object_or_404(Job, id=job_id, is_active=True)
    job.views_count += 1
    job.save(update_fields=['views_count'])

    has_applied = False
    is_saved = False
    if request.user.is_authenticated and request.user.is_candidate():
        has_applied = Application.objects.filter(job=job, candidate=request.user).exists()
        is_saved = SavedJob.objects.filter(job=job, user=request.user).exists()

    similar_jobs = Job.objects.filter(
        category=job.category, is_active=True
    ).exclude(id=job.id)[:4]

    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied,
        'is_saved': is_saved,
        'similar_jobs': similar_jobs,
    })


@login_required
def apply_job(request, job_id):
    if not request.user.is_candidate():
        messages.error(request, 'Only candidates can apply for jobs.')
        return redirect('job_detail', job_id=job_id)

    job = get_object_or_404(Job, id=job_id, is_active=True)

    if Application.objects.filter(job=job, candidate=request.user).exists():
        messages.warning(request, 'You have already applied for this job.')
        return redirect('job_detail', job_id=job_id)

    if request.method == 'POST':
        form = JobApplicationForm(request.POST, request.FILES)
        if form.is_valid():
            application = form.save(commit=False)
            application.job = job
            application.candidate = request.user

            # Use profile resume if no new resume uploaded
            if not application.resume:
                try:
                    profile_resume = request.user.candidate_profile.resume
                    if profile_resume:
                        application.resume = profile_resume
                except:
                    pass

            application.save()
            messages.success(request, f'Application submitted successfully for {job.title}!')
            return redirect('candidate_dashboard')
    else:
        form = JobApplicationForm()

    return render(request, 'jobs/apply_job.html', {'job': job, 'form': form})


@login_required
def post_job(request):
    if not request.user.is_employer():
        messages.error(request, 'Only employers can post jobs.')
        return redirect('home')

    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.employer = request.user
            try:
                job.company_name = request.user.employer_profile.company_name
            except:
                job.company_name = request.user.username
            job.save()
            messages.success(request, 'Job posted successfully!')
            return redirect('employer_dashboard')
    else:
        form = JobPostForm()

    return render(request, 'jobs/post_job.html', {'form': form})


@login_required
def edit_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('employer_dashboard')
    else:
        form = JobPostForm(instance=job)
    return render(request, 'jobs/post_job.html', {'form': form, 'edit': True, 'job': job})


@login_required
def delete_job(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted.')
    return redirect('employer_dashboard')


@login_required
def view_applicants(request, job_id):
    job = get_object_or_404(Job, id=job_id, employer=request.user)
    applications = Application.objects.filter(job=job).select_related('candidate', 'candidate__candidate_profile')
    return render(request, 'jobs/applicants.html', {'job': job, 'applications': applications})


@login_required
def update_application_status(request, application_id):
    application = get_object_or_404(Application, id=application_id, job__employer=request.user)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application.STATUS_CHOICES):
            application.status = new_status
            application.save()
            messages.success(request, f'Application status updated to {application.get_status_display()}.')
    return redirect('view_applicants', job_id=application.job.id)


@login_required
def save_job(request, job_id):
    if not request.user.is_candidate():
        return redirect('job_detail', job_id=job_id)
    job = get_object_or_404(Job, id=job_id)
    saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
    if not created:
        saved.delete()
        messages.info(request, 'Job removed from saved jobs.')
    else:
        messages.success(request, 'Job saved successfully!')
    return redirect(request.META.get('HTTP_REFERER', 'job_list'))


@login_required
def saved_jobs(request):
    if not request.user.is_candidate():
        return redirect('home')
    saved = SavedJob.objects.filter(user=request.user).select_related('job')
    return render(request, 'jobs/saved_jobs.html', {'saved_jobs': saved})


def contact(request):
    if request.method == 'POST':
        messages.success(request, 'Your message has been sent. We will get back to you soon!')
        return redirect('contact')
    return render(request, 'jobs/contact.html')
