from django.db import models
from django.contrib.auth.models import User
from services.models import Service

class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def total_price(self):
        total = sum(item.subtotal() for item in self.items.all())
        return round(total, 2)

    def __str__(self):
        return f"Cart #{self.id} - {self.user.username}"

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    service = models.ForeignKey(Service, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    weight = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True, help_text="Weight in kg for per_weight services")

    def subtotal(self):
        if self.service.price_type == 'per_weight':
            effective_weight = float(self.weight) if self.weight else float(self.service.min_quantity)
            effective_weight = max(effective_weight, float(self.service.min_quantity))
            return effective_weight * float(self.service.base_price)
        elif self.service.price_type == 'per_hour':
            return self.quantity * float(self.service.base_price)
        return self.quantity * float(self.service.base_price)

    def get_display_quantity(self):
        if self.service.price_type == 'per_weight':
            return f"{self.weight} kg"
        elif self.service.price_type == 'per_hour':
            return f"{self.quantity} hour(s)"
        return f"{self.quantity} item(s)"

    def __str__(self):
        return f"{self.service.title} x {self.quantity}"
