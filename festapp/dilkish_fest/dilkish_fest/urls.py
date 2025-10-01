from django.contrib import admin
from django.urls import path, include

admin.site.site_header = "DILKISH 2025 Administration"
admin.site.site_title = "DILKISH 2025 Admin Portal"
admin.site.index_title = "Welcome to the DILKISH 2025 Portal"
urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('fest.urls')), # Include app urls
]