from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from services.models import Service, SubscriptionPlan, UserSubscription
from .models import Cart, CartItem
from django.contrib import messages
import uuid
from django.utils import timezone
from payment.models import Payment
from order.models import Order
from datetime import date, timedelta

@login_required
def add_to_cart(request, service_id):
    service = get_object_or_404(Service, id=service_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    quantity = int(request.POST.get('quantity', 1))
    weight = request.POST.get('weight')

    item, created = CartItem.objects.get_or_create(cart=cart, service=service)
    if not created:
        item.quantity += quantity
    else:
        item.quantity = quantity

    if service.price_type == 'per_weight' and weight:
        item.weight = weight
    elif service.price_type == 'per_weight':
        item.weight = service.min_quantity
    item.save()

    messages.success(request, f"{service.title} added to your cart.")
    return redirect('cart:cart')


@login_required
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_items = cart.items.all()
    total_price = cart.total_price()
    request.session['cart_total'] = float(total_price)

    active_subscription = UserSubscription.objects.filter(
        user=request.user,
        status='active',
        end_date__gte=date.today()
    ).first()

    return render(request, 'cart/cart.html', {
        'cart_items': cart_items,
        'total_price': total_price,
        'active_subscription': active_subscription
    })


@login_required
def update_quantity(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        weight = request.POST.get('weight')
        item.quantity = quantity
        if weight and item.service.price_type == 'per_weight':
            item.weight = weight
        item.save()
        messages.success(request, "Quantity updated successfully.")
    return redirect('cart:cart')


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, "Item removed from your cart.")
    return redirect('cart:cart')


# ----------------------------
# CHECKOUT PAGE
# ----------------------------
def checkout(request):
    """Displays total before payment."""
    if not request.user.is_authenticated:
        return redirect('login')

    cart = Cart.objects.filter(user=request.user).first()
    cart_items = cart.items.all() if cart else []
    total = cart.total_price() if cart else 0.0
    request.session['cart_total'] = float(total)

    active_subscription = UserSubscription.objects.filter(
        user=request.user,
        status='active',
        end_date__gte=date.today()
    ).first()

    subscription_discount = 0.0
    if active_subscription:
        subscription_discount = float(active_subscription.plan.price) * 0.1

    price_breakdown = []
    for item in cart_items:
        price_breakdown.append({
            'service': item.service.title,
            'quantity': item.get_display_quantity(),
            'unit_price': float(item.service.base_price),
            'subtotal': item.subtotal()
        })

    final_total = max(0, total - subscription_discount)

    return render(request, "cart/checkout.html", {
        "total": total,
        "cart_items": cart_items,
        "price_breakdown": price_breakdown,
        "active_subscription": active_subscription,
        "subscription_discount": subscription_discount,
        "final_total": final_total
    })


# ----------------------------
# PAYMENT FORM PAGE
# ----------------------------
@login_required
def payment_form(request):
    cart = Cart.objects.filter(user=request.user).first()
    total_amount = cart.total_price() if cart else 0.0

    active_subscription = UserSubscription.objects.filter(
        user=request.user,
        status='active',
        end_date__gte=date.today()
    ).first()

    subscription_discount = 0.0
    if active_subscription:
        subscription_discount = float(active_subscription.plan.price) * 0.1

    final_amount = max(0, total_amount - subscription_discount)

    if final_amount == 0 and total_amount > 0:
        messages.success(request, f"Order covered by subscription discount! No payment needed.")
        payment_id = "SUB" + str(uuid.uuid4())[:7].upper()
        payment_date = timezone.now()

        payment = Payment.objects.create(
            user=request.user,
            amount=0,
            payment_id=payment_id,
            payment_method='subscription',
            payment_status='Successful',
            payment_date=payment_date
        )

        Order.objects.create(
            user=request.user,
            payment=payment,
            total_amount=0,
            status='confirmed'
        )

        if cart:
            cart.items.all().delete()

        request.session["payment_details"] = {
            "full_name": request.user.get_full_name() or request.user.username,
            "payment_id": payment_id,
            "payment_status": "Successful",
            "payment_method": "Subscription",
            "amount_paid": "0.00",
            "payment_date": payment_date.strftime("%Y-%m-%d %H:%M:%S"),
        }
        return redirect("cart:payment_success")

    if total_amount == 0:
        messages.warning(request, "Your cart is empty. Please add some services before proceeding to payment.")
        return redirect("services")

    if request.method == "POST":
        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        payment_method = request.POST.get("payment_method")
        payment_id = "F" + str(uuid.uuid4())[:7].upper()
        payment_status = "Successful"
        payment_date = timezone.now()

        payment = Payment.objects.create(
            user=request.user,
            amount=final_amount,
            payment_id=payment_id,
            payment_method=payment_method,
            payment_status=payment_status,
            payment_date=payment_date
        )

        Order.objects.create(
            user=request.user,
            payment=payment,
            total_amount=final_amount,
            status='confirmed'
        )

        if cart:
            cart.items.all().delete()

        request.session["payment_details"] = {
            "full_name": full_name,
            "payment_id": payment_id,
            "payment_status": payment_status,
            "payment_method": payment_method,
            "amount_paid": str(final_amount),
            "payment_date": payment_date.strftime("%Y-%m-%d %H:%M:%S"),
        }

        return redirect("cart:payment_success")

    return render(request, "cart/payment_form.html", {
        "total": final_amount,
        "original_total": total_amount,
        "subscription_discount": subscription_discount,
        "has_subscription": bool(active_subscription)
    })


# ----------------------------
# PAYMENT SUCCESS PAGE
# ----------------------------
@login_required
def payment_success(request):
    payment_info = request.session.get("payment_details")
    if not payment_info:
        messages.warning(request, "No payment information found.")
        return redirect("home:home")

    # Remove from session after showing once
    request.session.pop("payment_details", None)
    return render(request, "cart/payment_details.html", payment_info)


# ----------------------------
# SUBSCRIPTION ROUTES
# ----------------------------
@login_required
def subscribe_plan(request, plan_id):
    """Subscribe to a plan."""
    plan = get_object_or_404(SubscriptionPlan, id=plan_id, is_active=True)

    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'cash')
        payment_id = "SUB" + str(uuid.uuid4())[:7].upper()
        payment_date = timezone.now()

        if plan.billing_cycle == 'monthly':
            end_date = date.today() + timedelta(days=30)
        else:
            end_date = date.today() + timedelta(days=365)

        active_sub = UserSubscription.objects.filter(
            user=request.user,
            status='active',
            end_date__gte=date.today()
        ).first()

        if active_sub:
            messages.warning(request, f"You already have an active {active_sub.plan.name} subscription.")
            return redirect('cart:cart')

        payment = Payment.objects.create(
            user=request.user,
            amount=plan.price,
            payment_id=payment_id,
            payment_method=payment_method,
            payment_status='Successful',
            payment_date=payment_date
        )

        subscription = UserSubscription.objects.create(
            user=request.user,
            plan=plan,
            status='active',
            start_date=date.today(),
            end_date=end_date,
            bags_used=0
        )

        Order.objects.create(
            user=request.user,
            payment=payment,
            total_amount=plan.price,
            status='confirmed'
        )

        request.session['subscription_details'] = {
            'plan_name': plan.name,
            'bag_limit': plan.bag_limit,
            'end_date': end_date.strftime('%Y-%m-%d'),
            'payment_id': payment_id,
        }

        messages.success(request, f"You are now subscribed to {plan.name} plan!")
        return redirect('cart:subscription_success')

    return render(request, 'cart/subscribe_plan.html', {'plan': plan})


@login_required
def subscription_checkout(request, plan_id):
    """Checkout page for subscription."""
    plan = get_object_or_404(SubscriptionPlan, id=plan_id, is_active=True)
    return render(request, 'cart/subscription_checkout.html', {'plan': plan})


@login_required
def subscription_success(request):
    """Success page after subscribing."""
    sub_info = request.session.pop('subscription_details', None)
    if not sub_info:
        messages.warning(request, "No subscription information found.")
        return redirect('home:home')
    return render(request, 'cart/subscription_success.html', sub_info)
