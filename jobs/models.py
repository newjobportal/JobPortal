from django.db import models
from django.conf import settings


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, default='briefcase')

    def __str__(self):
        return self.name

    class Meta:
        verbose_name_plural = 'Categories'


class Job(models.Model):
    JOB_TYPE_CHOICES = (
        ('full_time', 'Full Time'),
        ('part_time', 'Part Time'),
        ('contract', 'Contract'),
        ('internship', 'Internship'),
        ('remote', 'Remote'),
        ('freelance', 'Freelance'),
    )
    EXPERIENCE_CHOICES = (
        ('entry', 'Entry Level (0-1 years)'),
        ('junior', 'Junior (1-3 years)'),
        ('mid', 'Mid Level (3-5 years)'),
        ('senior', 'Senior (5-8 years)'),
        ('lead', 'Lead/Manager (8+ years)'),
    )

    CURRENCY_CHOICES = (
        ('USD', 'USD – US Dollar'),
        ('INR', 'INR – Indian Rupee'),
        ('EUR', 'EUR – Euro'),
        ('GBP', 'GBP – British Pound'),
        ('AED', 'AED – UAE Dirham'),
        ('SGD', 'SGD – Singapore Dollar'),
        ('CAD', 'CAD – Canadian Dollar'),
        ('AUD', 'AUD – Australian Dollar'),
        ('JPY', 'JPY – Japanese Yen'),
        ('CNY', 'CNY – Chinese Yuan'),
        ('MYR', 'MYR – Malaysian Ringgit'),
        ('SAR', 'SAR – Saudi Riyal'),
        ('QAR', 'QAR – Qatari Riyal'),
        ('BDT', 'BDT – Bangladeshi Taka'),
        ('NPR', 'NPR – Nepalese Rupee'),
        ('LKR', 'LKR – Sri Lankan Rupee'),
        ('PKR', 'PKR – Pakistani Rupee'),
        ('PHP', 'PHP – Philippine Peso'),
        ('IDR', 'IDR – Indonesian Rupiah'),
        ('THB', 'THB – Thai Baht'),
        ('KRW', 'KRW – South Korean Won'),
        ('ZAR', 'ZAR – South African Rand'),
        ('BRL', 'BRL – Brazilian Real'),
        ('MXN', 'MXN – Mexican Peso'),
        ('CHF', 'CHF – Swiss Franc'),
        ('SEK', 'SEK – Swedish Krona'),
        ('NOK', 'NOK – Norwegian Krone'),
        ('DKK', 'DKK – Danish Krone'),
        ('NZD', 'NZD – New Zealand Dollar'),
        ('HKD', 'HKD – Hong Kong Dollar'),
    )

    CURRENCY_SYMBOLS = {
        'USD': '$', 'INR': '₹', 'EUR': '€', 'GBP': '£', 'AED': 'د.إ',
        'SGD': 'S$', 'CAD': 'C$', 'AUD': 'A$', 'JPY': '¥', 'CNY': '¥',
        'MYR': 'RM', 'SAR': '﷼', 'QAR': 'QR', 'BDT': '৳', 'NPR': 'Rs',
        'LKR': 'Rs', 'PKR': 'Rs', 'PHP': '₱', 'IDR': 'Rp', 'THB': '฿',
        'KRW': '₩', 'ZAR': 'R', 'BRL': 'R$', 'MXN': 'MX$', 'CHF': 'Fr',
        'SEK': 'kr', 'NOK': 'kr', 'DKK': 'kr', 'NZD': 'NZ$', 'HKD': 'HK$',
    }

    employer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='jobs')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    company_name = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    job_type = models.CharField(max_length=20, choices=JOB_TYPE_CHOICES, default='full_time')
    experience_level = models.CharField(max_length=20, choices=EXPERIENCE_CHOICES, default='entry')
    salary_min = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    salary_max = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    salary_currency = models.CharField(max_length=5, default='USD', blank=True)
    description = models.TextField()
    requirements = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    skills_required = models.CharField(max_length=500, blank=True)
    application_deadline = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    posted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    views_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.title} at {self.company_name}"

    def get_salary_display(self):
        symbol = self.CURRENCY_SYMBOLS.get(self.salary_currency or 'USD', self.salary_currency or '$')
        if self.salary_min and self.salary_max:
            return f"{symbol}{self.salary_min:,.0f} – {symbol}{self.salary_max:,.0f} {self.salary_currency or 'USD'}"
        elif self.salary_min:
            return f"From {symbol}{self.salary_min:,.0f} {self.salary_currency or 'USD'}"
        elif self.salary_max:
            return f"Up to {symbol}{self.salary_max:,.0f} {self.salary_currency or 'USD'}"
        return "Negotiable"

    def get_applications_count(self):
        return self.applications.count()

    class Meta:
        ordering = ['-posted_at']


class Application(models.Model):
    STATUS_CHOICES = (
        ('applied', 'Applied'),
        ('reviewing', 'Under Review'),
        ('shortlisted', 'Shortlisted'),
        ('selected', 'Selected'),
        ('rejected', 'Rejected'),
    )

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['job', 'candidate']
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.candidate.username} → {self.job.title}"


class SavedJob(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='saved_jobs')
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    saved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['user', 'job']

    def __str__(self):
        return f"{self.user.username} saved {self.job.title}"
