from django.core.management.base import BaseCommand
from jobs.models import Category


class Command(BaseCommand):
    help = 'Seed exactly 30 job categories (removes any extras)'

    CATEGORIES = [
        ("Information Technology (IT)",    "information-technology-it",  "laptop"),
        ("Software Development",            "software-development",        "code"),
        ("Web Development",                 "web-development",             "globe"),
        ("Mobile App Development",          "mobile-app-development",      "mobile-alt"),
        ("QA Engineer / Software Testing",  "qa-software-testing",         "bug"),
        ("Data Science / AI",               "data-science-ai",             "brain"),
        ("Cyber Security",                  "cyber-security",              "shield-alt"),
        ("Cloud Computing / DevOps",        "cloud-computing-devops",      "cloud"),
        ("Business & Management",           "business-management",         "briefcase"),
        ("Human Resources (HR)",            "human-resources",             "users"),
        ("Sales",                           "sales",                       "handshake"),
        ("Marketing / Digital Marketing",   "marketing-digital",           "bullhorn"),
        ("Finance & Accounting",            "finance-accounting",          "chart-line"),
        ("Banking",                         "banking",                     "university"),
        ("Graphic Design",                  "graphic-design",              "paint-brush"),
        ("UI/UX Design",                    "ui-ux-design",                "pencil-ruler"),
        ("Content Writing",                 "content-writing",             "pen-nib"),
        ("Healthcare",                      "healthcare",                  "heartbeat"),
        ("Education / Teaching",            "education-teaching",          "graduation-cap"),
        ("Mechanical Engineering",          "mechanical-engineering",      "cogs"),
        ("Civil Engineering",               "civil-engineering",           "hard-hat"),
        ("Electrical Engineering",          "electrical-engineering",      "bolt"),
        ("Customer Support",                "customer-support",            "headset"),
        ("Logistics & Supply Chain",        "logistics-supply-chain",      "truck"),
        ("Hospitality & Tourism",           "hospitality-tourism",         "hotel"),
        ("Construction",                    "construction",                "building"),
        ("Government Jobs",                 "government-jobs",             "landmark"),
        ("Remote Jobs",                     "remote-jobs",                 "wifi"),
        ("Internship / Fresher Jobs",       "internship-fresher-jobs",     "user-graduate"),
        ("Legal & Compliance",              "legal-compliance",            "balance-scale"),
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete ALL categories first, then re-seed exactly 30',
        )

    def handle(self, *args, **options):
        valid_slugs = [slug for _, slug, _ in self.CATEGORIES]

        if options['reset']:
            deleted, _ = Category.objects.all().delete()
            self.stdout.write(self.style.WARNING(f'  Deleted {deleted} existing categories.'))
        else:
            # Remove any categories NOT in our official 30 list
            extras = Category.objects.exclude(slug__in=valid_slugs)
            count = extras.count()
            if count:
                extras.delete()
                self.stdout.write(self.style.WARNING(f'  Removed {count} extra/unknown categories.'))

        created = skipped = 0
        for name, slug, icon in self.CATEGORIES:
            _, was_created = Category.objects.get_or_create(
                slug=slug,
                defaults={'name': name, 'icon': icon}
            )
            if was_created:
                created += 1
                self.stdout.write(self.style.SUCCESS(f'  ✓ Created: {name}'))
            else:
                skipped += 1

        total = Category.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f'\nDone! {created} created, {skipped} already existed. Total in DB: {total}'
        ))
