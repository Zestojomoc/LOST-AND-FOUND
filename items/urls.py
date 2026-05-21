from django.urls import path
from . import views

app_name = 'items'

urlpatterns = [
    path('', views.student_dashboard, name='student_dashboard'),
    path('items/', views.browse_items, name='browse_items'),
    path('items/post/', views.post_item, name='post_item'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/<int:pk>/claim/', views.submit_claim, name='submit_claim'),
    path('my-posts/', views.my_posts, name='my_posts'),
    path('my-claims/', views.my_claims, name='my_claims'),
]
