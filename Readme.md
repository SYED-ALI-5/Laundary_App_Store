# Laundry Service Application

A full-featured Django-based laundry management system with online booking, subscription plans, payment processing, and admin dashboard.

## Features

### Customer Features
- **User Authentication**: Registration, login, password reset via email
- **Service Catalog**: Browse laundry services with pricing (per item, per weight, per hour)
- **Subscription Plans**: Monthly/yearly plans with bag limits and discounts
- **Online Booking**: Schedule pickup with date/time selection
- **Order Tracking**: Real-time status tracking of orders
- **Payment History**: View past transactions and receipts
- **Shopping Cart**: Add multiple services and manage quantities

### Admin Dashboard
- **User Management**: Create, view, and manage customer accounts
- **Service Management**: Add/edit laundry services with images and pricing
- **Booking Management**: View and update booking status
- **Analytics**: Overview of bookings and revenue

## Technology Stack

- **Backend**: Django 5.2
- **Database**: SQLite3 (default)
- **Frontend**: Bootstrap 5
- **Forms**: Django Crispy Forms
- **Debug**: Django Debug Toolbar

## Project Structure

```
laundry_app_store/
├── laundry_project/
│   ├── accounts/        # User authentication
│   ├── admin_dashboard/ # Admin panel
│   ├── booking/         # Booking system
│   ├── cart/           # Shopping cart
│   ├── contact/        # Contact forms
│   ├── home/           # Pages (home, about)
│   ├── order/          # Order management
│   ├── payment/        # Payment processing
│   ├── pricing/        # Pricing models
│   ├── services/      # Laundry services & subscriptions
│   ├── static/        # CSS, JS, images
│   ├── media/         # User uploads
│   └── templates/     # HTML templates
├── venv/              # Virtual environment
└── Readme.md
```

## Setup

### Prerequisites
- Python 3.12+
- Django 5.2

### Installation

1. **Create virtual environment**
   ```bash
   python3 -m venv venv
   ```

2. **Activate virtual environment**
   ```bash
   source venv/bin/activate
   ```

3. **Navigate to project directory**
   ```bash
   cd laundry_project/
   ```

4. **Install dependencies**
   ```bash
   pip install -r ../requirements.txt
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run development server**
   ```bash
   python manage.py runserver
   ```

8. **Access the application**
   - Customer: http://127.0.0.1:8000/
   - Admin: http://127.0.0.1:8000/admin/

## Environment Variables

For production, set these in your environment:

```bash
SECRET_KEY=your-secret-key
DEBUG=False
ALLOWED_HOSTS=yourdomain.com
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
```

## API Endpoints

| Path | Description |
|------|-------------|
| `/` | Home page |
| `/about/` | About page |
| `/services/` | Service catalog |
| `/pricing/` | Pricing plans |
| `/booking/` | Book a pickup |
| `/booking/history/` | Booking history |
| `/cart/` | Shopping cart |
| `/accounts/login/` | Login |
| `/accounts/register/` | Register |
| `/accounts/password_reset/` | Password reset |
| `/admin/` | Admin dashboard |

## Management Commands

```bash
# Create default subscription plans
python manage.py create_plans

# Collect static files
python manage.py collectstatic

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate
```
