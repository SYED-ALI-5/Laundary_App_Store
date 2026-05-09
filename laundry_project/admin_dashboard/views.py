from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth.models import User
from django.db.models import Sum

superuser_required = user_passes_test(lambda u: u.is_superuser)

from booking.models import Booking
from payment.models import Payment
from order.models import Order
from services.models import Service, SubscriptionPlan
from .forms import ServiceForm, UserForm

@login_required
@superuser_required
def dashboard_home(request):
    total_bookings = Booking.objects.count()
    total_revenue = Order.objects.aggregate(Sum('total_amount'))['total_amount__sum'] or 0.00
    recent_bookings = Booking.objects.order_by('-created_at')[:5]
    total_users = User.objects.count()

    context = {
        'total_bookings': total_bookings,
        'total_revenue': total_revenue,
        'recent_bookings': recent_bookings,
        'total_users': total_users,
    }
    return render(request, 'admin_dashboard/dashboard.html', context)

@login_required
@superuser_required
def admin_services(request):
    services = Service.objects.all()
    return render(request, 'admin_dashboard/services.html', {'services': services})

@login_required
@superuser_required
def admin_bookings(request):
    bookings = Booking.objects.order_by('-created_at')
    return render(request, 'admin_dashboard/bookings.html', {'bookings': bookings})

@login_required
@superuser_required
def admin_users(request):
    users = User.objects.all()
    return render(request, 'admin_dashboard/users.html', {'users': users})

@login_required
@superuser_required
def update_booking_status(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status:
            booking.status = new_status
            booking.save()
            messages.success(request, f"Booking #{booking.id} status updated to {new_status}.")
    return redirect('admin:admin_bookings')


@login_required
@superuser_required
def create_service(request):
    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Service created successfully!")
            return redirect('admin:admin_services')
    else:
        form = ServiceForm()

    return render(request, 'admin_dashboard/service_form.html', {'form': form})


@login_required
@superuser_required
def edit_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)

    if request.method == 'POST':
        form = ServiceForm(request.POST, request.FILES, instance=service)
        if form.is_valid():
            form.save()
            messages.success(request, "Service updated successfully!")
            return redirect('admin:admin_services')
    else:
        form = ServiceForm(instance=service)

    return render(request, 'admin_dashboard/service_form.html', {'form': form, 'service': service})


@login_required
@superuser_required
def delete_service(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    if request.method == 'POST':
        service.delete()
        messages.success(request, "Service deleted successfully!")
    return redirect('admin:admin_services')


@login_required
@superuser_required
def create_user(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data.get('password')
            user = form.save(commit=False)
            if password:
                user.set_password(password)
            user.save()
            messages.success(request, "User created successfully!")
            return redirect('admin:admin_users')
    else:
        form = UserForm()

    return render(request, 'admin_dashboard/user_form.html', {'form': form})


@login_required
@superuser_required
def edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)

    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            password = form.cleaned_data.get('password')
            updated_user = form.save(commit=False)
            if password:
                updated_user.set_password(password)
            updated_user.save()
            messages.success(request, "User updated successfully!")
            return redirect('admin:admin_users')
    else:
        form = UserForm(instance=user)

    return render(request, 'admin_dashboard/user_form.html', {'form': form, 'edit_user': user})


@login_required
@superuser_required
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        if user.id == request.user.id:
            messages.error(request, "You cannot delete yourself!")
            return redirect('admin:admin_users')
        user.delete()
        messages.success(request, "User deleted successfully!")
    return redirect('admin:admin_users')


@login_required
@superuser_required
def admin_plans(request):
    plans = SubscriptionPlan.objects.all()
    return render(request, 'admin_dashboard/plans.html', {'plans': plans})


@login_required
@superuser_required
def create_plan(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        billing_cycle = request.POST.get('billing_cycle')
        price = request.POST.get('price')
        bag_limit = request.POST.get('bag_limit')
        sort_order = request.POST.get('sort_order', 0)
        features_text = request.POST.get('features', '')
        is_active = request.POST.get('is_active') == 'on'

        features = [f.strip() for f in features_text.split('\n') if f.strip()]

        plan = SubscriptionPlan.objects.create(
            name=name,
            billing_cycle=billing_cycle,
            price=price,
            bag_limit=bag_limit,
            sort_order=sort_order,
            features=features,
            is_active=is_active
        )
        messages.success(request, "Plan created successfully!")
        return redirect('admin:admin_plans')

    return render(request, 'admin_dashboard/plan_form.html')


@login_required
@superuser_required
def edit_plan(request, plan_id):
    plan = get_object_or_404(SubscriptionPlan, id=plan_id)

    if request.method == 'POST':
        plan.name = request.POST.get('name')
        plan.billing_cycle = request.POST.get('billing_cycle')
        plan.price = request.POST.get('price')
        plan.bag_limit = request.POST.get('bag_limit')
        plan.sort_order = request.POST.get('sort_order', 0)
        features_text = request.POST.get('features', '')
        plan.features = [f.strip() for f in features_text.split('\n') if f.strip()]
        plan.is_active = request.POST.get('is_active') == 'on'
        plan.save()

        messages.success(request, "Plan updated successfully!")
        return redirect('admin:admin_plans')

    features_text = '\n'.join(plan.features) if plan.features else ''
    return render(request, 'admin_dashboard/plan_form.html', {'plan': plan, 'features_text': features_text})


@login_required
@superuser_required
def delete_plan(request, plan_id):
    plan = get_object_or_404(SubscriptionPlan, id=plan_id)
    if request.method == 'POST':
        plan.delete()
        messages.success(request, "Plan deleted successfully!")
    return redirect('admin:admin_plans')
