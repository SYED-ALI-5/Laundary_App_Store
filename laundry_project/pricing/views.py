from django.shortcuts import render
from services.models import SubscriptionPlan


def pricing_view(request):
    plans = SubscriptionPlan.objects.filter(is_active=True).order_by('sort_order', 'name')
    return render(request, 'pricing/pricing.html', {'plans': plans})