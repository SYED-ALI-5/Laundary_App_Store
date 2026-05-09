from django.core.management.base import BaseCommand
from services.models import SubscriptionPlan


class Command(BaseCommand):
    help = 'Create default subscription plans'

    def handle(self, *args, **options):
        plans = [
            {
                'name': 'Basic',
                'billing_cycle': 'monthly',
                'price': 19.99,
                'bag_limit': 2,
                'features': ['Wash & Fold', '2-Day Turnaround', 'Standard Detergent'],
                'sort_order': 1,
            },
            {
                'name': 'Premium',
                'billing_cycle': 'monthly',
                'price': 39.99,
                'bag_limit': 4,
                'features': ['Wash, Iron & Fold', 'Next-Day Delivery', 'Stain Removal', 'Premium Detergent'],
                'sort_order': 2,
            },
            {
                'name': 'Unlimited',
                'billing_cycle': 'monthly',
                'price': 99.99,
                'bag_limit': 10,
                'features': ['Unlimited Bags', 'Free Pickup & Delivery', 'Priority Support', 'Stain Removal', 'Express Service'],
                'sort_order': 3,
            },
            {
                'name': 'Student',
                'billing_cycle': 'monthly',
                'price': 14.99,
                'bag_limit': 1,
                'features': ['Wash & Fold', '3-Day Turnaround', 'Student Discount'],
                'sort_order': 4,
            },
        ]

        for plan_data in plans:
            plan, created = SubscriptionPlan.objects.get_or_create(
                name=plan_data['name'],
                billing_cycle=plan_data['billing_cycle'],
                defaults=plan_data
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created plan: {plan.name}'))

        self.stdout.write(self.style.SUCCESS('Default subscription plans created successfully!'))
