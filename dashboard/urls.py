from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.admin_dashboard, name='admin_dashboard'),
    path('items/', views.manage_items, name='manage_items'),
    path('items/<int:pk>/<str:action>/', views.admin_item_action, name='admin_item_action'),
    path('claims/', views.manage_claims, name='manage_claims'),
    path('claims/<int:pk>/<str:action>/', views.admin_claim_action, name='admin_claim_action'),
    path('users/', views.manage_users, name='manage_users'),
    path('users/<int:pk>/toggle/', views.toggle_user_status, name='toggle_user_status'),
    path('categories/', views.manage_categories, name='manage_categories'),
    path('locations/', views.manage_locations, name='manage_locations'),
    path('logs/', views.activity_logs, name='activity_logs'),
    path('appearance/', views.appearance_settings, name='appearance_settings'),
]
