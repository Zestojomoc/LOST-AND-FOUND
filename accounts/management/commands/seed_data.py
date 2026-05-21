from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from items.models import Category, Location
from dashboard.models import SiteSettings

User = get_user_model()


class Command(BaseCommand):
    help = 'Seed the database with initial data: admin user, categories, locations, and site settings.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('Seeding database...'))

        # --- Create admin user ---
        if not User.objects.filter(email='admin@school.edu').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@school.edu',
                password='admin123',
                full_name='System Administrator',
                role='admin',
            )
            self.stdout.write(self.style.SUCCESS('[OK] Admin user created (admin@school.edu / admin123)'))
        else:
            self.stdout.write(self.style.WARNING('  Admin user already exists.'))

        # --- Create sample student ---
        if not User.objects.filter(email='student@school.edu').exists():
            User.objects.create_user(
                username='student',
                email='student@school.edu',
                password='student123',
                full_name='Juan Dela Cruz',
                student_id='2024-00001',
                role='student',
            )
            self.stdout.write(self.style.SUCCESS('[OK] Sample student created (student@school.edu / student123)'))
        else:
            self.stdout.write(self.style.WARNING('  Sample student already exists.'))

        # --- Create categories ---
        categories = [
            'Electronics', 'Clothing', 'Books & Notebooks',
            'Bags & Cases', 'Personal Accessories', 'ID & Cards',
            'Keys', 'Water Bottles & Containers', 'Sports Equipment', 'Others',
        ]
        for name in categories:
            Category.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS(f'[OK] {len(categories)} categories created'))

        # --- Create locations ---
        locations = [
            'Library', 'Cafeteria', 'Main Building Lobby',
            'Science Building', 'Engineering Building',
            'Gymnasium', 'Student Center', 'Parking Lot',
            'Computer Lab', 'Auditorium', 'Hallway',
            'Outdoor Field', 'Restroom', 'Others',
        ]
        for name in locations:
            Location.objects.get_or_create(name=name)
        self.stdout.write(self.style.SUCCESS(f'[OK] {len(locations)} locations created'))

        # --- Create site settings ---
        SiteSettings.load()
        self.stdout.write(self.style.SUCCESS('[OK] Site settings initialized'))

        self.stdout.write(self.style.SUCCESS('\nDatabase seeded successfully!'))
        self.stdout.write(self.style.NOTICE('\nLogin credentials:'))
        self.stdout.write(f'  Admin:   admin@school.edu / admin123')
        self.stdout.write(f'  Student: student@school.edu / student123')
