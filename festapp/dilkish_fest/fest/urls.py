from django.urls import path
from . import views
from django.contrib.auth import views as auth_views # Import auth views

urlpatterns = [
    # Public pages
    path('', views.public_page, name='public_page'),
    path('results/', views.program_results, name='program_results'),
    path('ajax/load-programs/', views.load_programs_for_category, name='ajax_load_programs'),

    # Organizer Panel URLs
    path('organizer/login/', auth_views.LoginView.as_view(template_name='fest/organizer/login.html'), name='organizer_login'),
    path('organizer/logout/', auth_views.LogoutView.as_view(next_page='public_page'), name='organizer_logout'),
    path('organizer/dashboard/', views.organizer_dashboard, name='organizer_dashboard'),
    path('organizer/program/<int:program_id>/manage/', views.manage_program_results, name='manage_program_results'),
    path('organizer/program/<int:program_id>/publish/', views.toggle_publish_status, name='toggle_publish'),
]
