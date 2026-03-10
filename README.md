# 💼 JobPortal – Online Job Portal System

A full-featured Django job portal web application with role-based access for Candidates, Employers, and Admins.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- pip
- SQLite (default) or MySQL (optional)

### Installation

```bash
# 1. Navigate to project directory
cd jobportal

# 2. Create & activate virtual environment
python -m venv venv
source venv/bin/activate       # Linux/Mac
# venv\Scripts\activate        # Windows

# 3. Install dependencies
pip install Django==4.2.7 Pillow==10.1.0

# 4. Apply migrations
python manage.py makemigrations accounts
python manage.py makemigrations jobs
python manage.py migrate

# 5. Create sample categories (optional but recommended)
python manage.py shell -c "
from jobs.models import Category
cats = [('Technology & IT','laptop-code'),('Finance','chart-line'),('Healthcare','heartbeat'),('Marketing','bullhorn'),('Design','paint-brush'),('Engineering','cogs'),('Education','graduation-cap')]
for name, icon in cats:
    Category.objects.get_or_create(name=name, defaults={'slug': name.lower().replace(' ',''-'), 'icon': icon})
print('Done')
"

# 6. Create admin superuser
python manage.py createsuperuser

# 7. Run server
python manage.py runserver
```

Open: **http://127.0.0.1:8000**

---

## 🗂 Project Structure

```
jobportal/
│
├── jobportal/              # Core Django settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/               # User authentication & profiles
│   ├── models.py           # User, CandidateProfile, EmployerProfile
│   ├── views.py            # Auth views, dashboards
│   ├── forms.py            # Registration & profile forms
│   └── urls.py
│
├── jobs/                   # Job listings & applications
│   ├── models.py           # Job, Application, Category, SavedJob
│   ├── views.py            # Job CRUD, search, apply
│   ├── forms.py            # Job post & search forms
│   └── urls.py
│
├── templates/              # HTML templates
│   ├── base.html           # Master layout
│   ├── accounts/           # Login, register, dashboards
│   ├── jobs/               # Home, job list, detail, apply
│   └── admin_panel/        # Admin dashboard
│
├── static/                 # CSS, JS, images
├── media/                  # Uploaded files (resumes, logos)
├── manage.py
└── requirements.txt
```

---

## 👥 User Roles

### 🧑‍💼 Candidate
- Register & create profile
- Upload resume (PDF/DOC)
- Browse & search jobs
- Apply for jobs with cover letter
- Track application status
- Save favorite jobs
- Personal dashboard

### 🏢 Employer
- Register company account
- Post & manage job listings
- View applicants per job
- Update application statuses (Applied → Reviewing → Shortlisted → Selected/Rejected)
- Download candidate resumes
- Company profile page

### 🔐 Admin
- Full user management (view/delete)
- Manage all job listings
- View all applications
- System overview dashboard
- Access via `/accounts/dashboard/admin/`

---

## 📄 Pages

| Page | URL |
|------|-----|
| Home | `/` |
| Browse Jobs | `/jobs/` |
| Job Detail | `/jobs/<id>/` |
| Apply for Job | `/jobs/<id>/apply/` |
| Candidate Register | `/accounts/register/candidate/` |
| Employer Register | `/accounts/register/employer/` |
| Login | `/accounts/login/` |
| Candidate Dashboard | `/accounts/dashboard/candidate/` |
| Employer Dashboard | `/accounts/dashboard/employer/` |
| Admin Dashboard | `/accounts/dashboard/admin/` |
| Post Job | `/jobs/post/` |
| Contact | `/contact/` |

---

## 🗄 Database Models

### User (AbstractUser)
- `username`, `email`, `password`
- `role`: candidate / employer / admin
- `phone`, `profile_picture`

### CandidateProfile
- `resume`, `skills`, `experience`, `education`
- `location`, `linkedin`, `portfolio`, `bio`

### EmployerProfile
- `company_name`, `company_logo`, `website`
- `industry`, `company_size`, `location`

### Job
- `title`, `company_name`, `location`
- `job_type`, `experience_level`
- `salary_min`, `salary_max`
- `description`, `requirements`, `benefits`
- `skills_required`, `application_deadline`
- `is_active`, `views_count`

### Application
- `job`, `candidate`
- `resume`, `cover_letter`
- `status`: applied / reviewing / shortlisted / selected / rejected

### SavedJob
- `user`, `job`

---

## 🔧 MySQL Setup (Production)

In `settings.py`, uncomment and configure:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'jobportal_db',
        'USER': 'root',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

Create MySQL database:
```sql
CREATE DATABASE jobportal_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Install MySQL client:
```bash
pip install mysqlclient
```

---

## 🎨 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.x + Django 4.2 |
| Frontend | HTML5 + CSS3 + JavaScript |
| Database | SQLite (dev) / MySQL (prod) |
| Fonts | Syne + DM Sans (Google Fonts) |
| Icons | Font Awesome 6 |

---

## 🔐 Default Admin Access

After running `createsuperuser`, go to `/accounts/login/` and log in with your superuser credentials. For admin panel access visit `/accounts/dashboard/admin/`.

Django admin: `/admin/`

---

Built with ❤️ using Python Django
