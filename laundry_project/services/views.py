from django.shortcuts import render, get_object_or_404
from django.db.models import Q
from .models import Service

def services_view(request):
    services = Service.objects.all()
    
    query = request.GET.get('search')
    category = request.GET.get('category')
    
    if query:
        services = services.filter(
            Q(title__icontains=query) | Q(description__icontains=query)
        )
        
    if category:
        services = services.filter(category=category)
        
    categories = Service.objects.values_list('category', flat=True).distinct()
    
    return render(request, 'services/services.html', {
        'services': services,
        'categories': [c for c in categories if c]
    })

def service_detail(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    return render(request, 'services/detail.html', {'service': service})
