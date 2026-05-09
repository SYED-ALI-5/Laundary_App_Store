from django.db import models
from django.contrib.auth.models import User

class Service(models.Model):
    PRICE_TYPE_CHOICES = [
        ('per_item', 'Per Item'),
        ('per_weight', 'Per Weight (kg)'),
        ('per_hour', 'Per Hour'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    category = models.CharField(max_length=100, blank=True, null=True)
    image = models.ImageField(upload_to="services/")

    price_type = models.CharField(max_length=20, choices=PRICE_TYPE_CHOICES, default='per_item')
    base_price = models.DecimalField(max_digits=7, decimal_places=2, default=19.99, help_text="Base price per item/kg/hour")
    min_quantity = models.DecimalField(max_digits=6, decimal_places=2, default=1, help_text="Minimum quantity (e.g., 1 kg)")
    unit = models.CharField(max_length=50, blank=True, default='item', help_text="Display unit (e.g., kg, lb, items, hours)")

    def get_effective_price(self, quantity=None):
        if self.price_type == 'per_weight':
            qty = max(float(quantity or self.min_quantity), float(self.min_quantity))
            return float(self.base_price) * qty
        elif self.price_type == 'per_hour':
            qty = max(float(quantity or 1), 1)
            return float(self.base_price) * qty
        return float(self.base_price)

    def __str__(self):
        return self.title


class SubscriptionPlan(models.Model):
    BILLING_CYCLE_CHOICES = [
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    ]

    name = models.CharField(max_length=100)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CYCLE_CHOICES, default='monthly')
    price = models.DecimalField(max_digits=7, decimal_places=2)
    bag_limit = models.IntegerField(help_text="Number of bags allowed per cycle")
    features = models.JSONField(default=list, help_text="List of features included")
    is_active = models.BooleanField(default=True)
    sort_order = models.IntegerField(default=0, help_text="Display order")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'name']

    def __str__(self):
        return f"{self.name} ({self.billing_cycle}) - ${self.price}"


class UserSubscription(models.Model):
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='subscriptions')
    plan = models.ForeignKey(SubscriptionPlan, on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    start_date = models.DateField()
    end_date = models.DateField()
    bags_used = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user.username} - {self.plan.name}"

    @property
    def bags_remaining(self):
        return max(0, self.plan.bag_limit - self.bags_used)

    @property
    def is_valid(self):
        from django.utils import timezone
        from datetime import date
        return self.status == 'active' and self.end_date >= date.today()

    def use_bag(self, count=1):
        if self.bags_remaining >= count:
            self.bags_used += count
            self.save()
            return True
        return False
