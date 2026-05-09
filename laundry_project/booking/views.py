from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.messages import get_messages
from .forms import BookingForm
from .models import Booking


@login_required(login_url='accounts:login')
def booking_view(request):
    """
    Booking form:
    - Ensures only booking messages are shown.
    - Clears any leftover cart/service messages.
    """

    # ✅ STEP 1: Fully clear all old Django messages from session and memory
    storage = get_messages(request)
    list(storage)  # consume generator
    if hasattr(request, '_messages'):
        request._messages._queued_messages = []
    if '_messages' in request.session:
        del request.session['_messages']

    # ✅ STEP 2: Create form
    form = BookingForm(request.POST or None)

    # ✅ STEP 3: Handle POST submission
    if request.method == 'POST':
        if form.is_valid():
            booking = form.save()

            # ✅ STEP 4: Clear again before showing new message
            storage = get_messages(request)
            list(storage)
            if hasattr(request, '_messages'):
                request._messages._queued_messages = []
            if '_messages' in request.session:
                del request.session['_messages']

            messages.success(request, "✅ Your booking has been submitted successfully!")
            return redirect('booking_confirmation', booking_id=booking.id)
        else:
            # Form invalid → show only this message, no cart messages
            storage = get_messages(request)
            list(storage)
            if hasattr(request, '_messages'):
                request._messages._queued_messages = []
            if '_messages' in request.session:
                del request.session['_messages']

            messages.error(request, "⚠️ Please complete all required fields correctly.")

    # ✅ STEP 5: Clean render (no cart messages)
    return render(request, 'booking/booking.html', {'form': form})

@login_required(login_url='accounts:login')
def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, 'booking/confirmation.html', {'booking': booking})

@login_required(login_url='accounts:login')
def order_tracking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    if booking.email != request.user.email:
        messages.error(request, "You do not have permission to view this booking.")
        return redirect('booking_history')
    return render(request, 'booking/tracking.html', {'booking': booking})

@login_required(login_url='accounts:login')
def booking_history(request):
    bookings = Booking.objects.filter(email=request.user.email).order_by('-created_at')
    return render(request, 'booking/history.html', {'bookings': bookings})
