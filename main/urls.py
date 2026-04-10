from django.urls import path
from . import views

urlpatterns = [
    # Public
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('features/', views.features, name='features'),
    path('contact/', views.contact, name='contact'),

    # Auth
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # User Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/create/', views.create_order, name='create_order'),
    path('orders/<int:pk>/edit/', views.edit_order, name='edit_order'),
    path('orders/<int:pk>/delete/', views.delete_order, name='delete_order'),

    # Admin Internal Panel (URL-only access)
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('admin-panel/order/<int:pk>/status/', views.admin_mark_order, name='admin_mark_order'),
    path('admin-panel/message/<int:pk>/read/', views.admin_read_message, name='admin_read_message'),
]
