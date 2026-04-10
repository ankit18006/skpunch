from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('django-admin/', admin.site.urls),  # Hidden default Django admin
    path('', include('main.urls')),
]
