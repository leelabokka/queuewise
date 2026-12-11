from django.core.management.base import BaseCommand
from queueapp.models import Service

class Command(BaseCommand):
    help = "Create sample QueueWise services"
    def handle(self, *args, **options):
        Service.objects.all().delete()
        rows = [
            ("Birth Certificate – new application", "Revenue", "Certificates", 150, 15, False),
            ("Birth Certificate – correction", "Revenue", "Certificates", 100, 15, False),
            ("Death Certificate", "Municipal", "Certificates", 120, 15, False),
            ("Priority Birth Certificate", "Revenue", "Certificates", 250, 10, True),
            ("Driving Licence Renewal", "Transport", "Licences", 500, 20, False),
            ("Property Tax Payment", "Revenue", "Property & Tax", 0, 10, False),
            ("Health Card Registration", "Health", "Health Services", 50, 15, False),
            ("Priority Licence Helpdesk", "Transport", "Licences", 300, 10, True),
        ]
        for name, dept, category, fee, duration, priority in rows:
            Service.objects.create(name=name, department=dept, category=category,
                fee=fee, duration_minutes=duration, is_priority=priority,
                description=f"Apply for {name.lower()} at the city services centre.",
                imageUrl=f"https://picsum.photos/seed/queuewise{len(name)}/500/300")
        self.stdout.write(self.style.SUCCESS(f"Created {len(rows)} sample services."))
