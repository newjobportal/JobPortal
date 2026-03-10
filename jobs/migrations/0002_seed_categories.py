from django.db import migrations


CATEGORIES = [
    ("Information Technology (IT)", "information-technology-it", "laptop"),
    ("Software Development", "software-development", "code"),
    ("Web Development", "web-development", "globe"),
    ("Mobile App Development", "mobile-app-development", "mobile-alt"),
    ("Data Science / AI", "data-science-ai", "brain"),
    ("Cyber Security", "cyber-security", "shield-alt"),
    ("Business & Management", "business-management", "briefcase"),
    ("Sales & Marketing", "sales-marketing", "bullhorn"),
    ("Finance & Accounting", "finance-accounting", "chart-line"),
    ("Human Resources (HR)", "human-resources-hr", "users"),
    ("Design & Creative", "design-creative", "paint-brush"),
    ("Healthcare", "healthcare", "heartbeat"),
    ("Education & Teaching", "education-teaching", "graduation-cap"),
    ("Engineering", "engineering", "cogs"),
    ("Customer Support", "customer-support", "headset"),
    ("Logistics & Supply Chain", "logistics-supply-chain", "truck"),
    ("Hospitality & Tourism", "hospitality-tourism", "hotel"),
    ("Construction", "construction", "hard-hat"),
    ("Government Jobs", "government-jobs", "landmark"),
    ("Remote Jobs", "remote-jobs", "wifi"),
    ("Internships / Fresher", "internships-fresher", "user-graduate"),
]


def add_categories(apps, schema_editor):
    Category = apps.get_model('jobs', 'Category')
    for name, slug, icon in CATEGORIES:
        Category.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon})


def remove_categories(apps, schema_editor):
    Category = apps.get_model('jobs', 'Category')
    slugs = [slug for _, slug, _ in CATEGORIES]
    Category.objects.filter(slug__in=slugs).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('jobs', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(add_categories, remove_categories),
    ]
