from django.contrib import admin
from django.urls import path
from core.views import calculate_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('calculate', calculate_view),
]