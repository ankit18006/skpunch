from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Count, Sum
from django.utils import timezone
from django.http import JsonResponse
from datetime import timedelta
import json

from .models import PunchOrder, ContactMessage
from .forms import RegisterForm, PunchOrderForm, ContactForm


def is_admin(user):
    return user.is_authenticated and user.is_staff


# ─── PUBLIC PAGES ────────────────────────────────────────────────────────────

def home(request):
    return render(request, 'index.html')


def about(request):
    return render(request, 'about.html')


def features(request):
    return render(request, 'features.html')


def contact(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Thank you! Your message has been sent. We will get back to you shortly.')
            return redirect('contact')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ContactForm()
    return render(request, 'contact.html', {'form': form})


# ─── AUTH ─────────────────────────────────────────────────────────────────────

def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password1'])
            user.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.first_name}! Your account has been created.')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            next_url = request.GET.get('next', 'dashboard')
            messages.success(request, f'Welcome back, {user.first_name or user.username}!')
            return redirect(next_url)
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


# ─── USER DASHBOARD ───────────────────────────────────────────────────────────

@login_required
def dashboard(request):
    user_orders = PunchOrder.objects.filter(user=request.user)

    total_orders = user_orders.count()
    pending = user_orders.filter(status='pending').count()
    in_progress = user_orders.filter(status='in_progress').count()
    completed = user_orders.filter(status='completed').count()
    cancelled = user_orders.filter(status='cancelled').count()
    total_spent = user_orders.aggregate(total=Sum('price'))['total'] or 0

    recent_orders = user_orders[:5]

    # Chart data — last 6 months
    months_data = []
    labels = []
    for i in range(5, -1, -1):
        d = timezone.now() - timedelta(days=30 * i)
        label = d.strftime('%b %Y')
        count = user_orders.filter(
            created_at__year=d.year,
            created_at__month=d.month
        ).count()
        labels.append(label)
        months_data.append(count)

    context = {
        'total_orders': total_orders,
        'pending': pending,
        'in_progress': in_progress,
        'completed': completed,
        'cancelled': cancelled,
        'total_spent': total_spent,
        'recent_orders': recent_orders,
        'chart_labels': json.dumps(labels),
        'chart_data': json.dumps(months_data),
    }
    return render(request, 'dashboard.html', context)


@login_required
def create_order(request):
    if request.method == 'POST':
        form = PunchOrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.user = request.user
            order.save()
            messages.success(request, f'Order #{order.order_number} created successfully!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PunchOrderForm()
    return render(request, 'create_order.html', {'form': form})


@login_required
def edit_order(request, pk):
    order = get_object_or_404(PunchOrder, pk=pk, user=request.user)
    if order.status == 'completed':
        messages.error(request, 'Completed orders cannot be edited.')
        return redirect('dashboard')
    if request.method == 'POST':
        form = PunchOrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, f'Order #{order.order_number} updated successfully!')
            return redirect('dashboard')
    else:
        form = PunchOrderForm(instance=order)
    return render(request, 'edit_order.html', {'form': form, 'order': order})


@login_required
def delete_order(request, pk):
    order = get_object_or_404(PunchOrder, pk=pk, user=request.user)
    if request.method == 'POST':
        order_num = order.order_number
        order.delete()
        messages.success(request, f'Order #{order_num} deleted.')
        return redirect('dashboard')
    return render(request, 'delete_order.html', {'order': order})


@login_required
def order_list(request):
    orders = PunchOrder.objects.filter(user=request.user)
    status_filter = request.GET.get('status', '')
    if status_filter:
        orders = orders.filter(status=status_filter)
    return render(request, 'order_list.html', {'orders': orders, 'status_filter': status_filter})


# ─── ADMIN INTERNAL PANEL (URL-only, not in nav) ─────────────────────────────

@user_passes_test(is_admin, login_url='/login/')
def admin_panel(request):
    all_orders = PunchOrder.objects.all().select_related('user')
    all_users = User.objects.all()
    all_messages = ContactMessage.objects.all()

    total_orders = all_orders.count()
    total_users = all_users.count()
    total_messages = all_messages.count()
    unread_messages = all_messages.filter(is_read=False).count()
    total_revenue = all_orders.aggregate(total=Sum('price'))['total'] or 0

    status_counts = {
        'pending': all_orders.filter(status='pending').count(),
        'in_progress': all_orders.filter(status='in_progress').count(),
        'completed': all_orders.filter(status='completed').count(),
        'cancelled': all_orders.filter(status='cancelled').count(),
    }

    recent_orders = all_orders[:10]
    recent_messages = all_messages[:5]

    # Revenue chart
    labels = []
    revenue_data = []
    for i in range(5, -1, -1):
        d = timezone.now() - timedelta(days=30 * i)
        label = d.strftime('%b %Y')
        rev = all_orders.filter(
            created_at__year=d.year,
            created_at__month=d.month
        ).aggregate(total=Sum('price'))['total'] or 0
        labels.append(label)
        revenue_data.append(float(rev))

    context = {
        'total_orders': total_orders,
        'total_users': total_users,
        'total_messages': total_messages,
        'unread_messages': unread_messages,
        'total_revenue': total_revenue,
        'status_counts': status_counts,
        'recent_orders': recent_orders,
        'recent_messages': recent_messages,
        'all_users': all_users,
        'chart_labels': json.dumps(labels),
        'revenue_data': json.dumps(revenue_data),
        'status_data': json.dumps(list(status_counts.values())),
    }
    return render(request, 'admin_panel.html', context)


@user_passes_test(is_admin, login_url='/login/')
def admin_mark_order(request, pk):
    if request.method == 'POST':
        order = get_object_or_404(PunchOrder, pk=pk)
        new_status = request.POST.get('status')
        if new_status in dict(PunchOrder.STATUS_CHOICES):
            order.status = new_status
            order.save()
            messages.success(request, f'Order #{order.order_number} status updated.')
    return redirect('admin_panel')


@user_passes_test(is_admin, login_url='/login/')
def admin_read_message(request, pk):
    msg = get_object_or_404(ContactMessage, pk=pk)
    msg.is_read = True
    msg.save()
    return redirect('admin_panel')
