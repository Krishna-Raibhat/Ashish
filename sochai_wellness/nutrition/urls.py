# nutrition/urls.py

from django.conf import settings
from django.conf.urls.static import static

from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('bmi/', views.bmi_calculator_view, name='bmi_calculator'), 
    path('recommendation/', views.recommend_meals, name='recommend_meals'),

    path('posts/', views.post_list, name='post_list'),               # List all posts
    path('posts/create/', views.create_post, name='create_post'),    # Create post
    path('posts/update/<int:post_id>/', views.update_post, name='update_post'),  # Update post
    path('posts/delete/<int:post_id>/', views.delete_post, name='delete_post'),  # Delete post
    path('posts/comment/<int:post_id>/', views.add_comment, name='add_comment'), # Add comment
    path('posts/like/<int:post_id>/', views.toggle_like, name='toggle_like'), 
    path('events/', views.event_list, name='event_list'),
    path('events/<int:event_id>/', views.event_detail, name='event_detail'),
    path('events/<int:event_id>/register/', views.register_event, name='register_event'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)