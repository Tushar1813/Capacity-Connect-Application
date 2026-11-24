"""
URL Configuration for core_lms application.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Dashboard & Catalog
    path('', views.dashboard_view, name='dashboard'),
    path('catalog/', views.catalog_view, name='catalog'),
    
    # Courses & Player
    path('courses/new/', views.course_create_view, name='course_create'),
    path('courses/<int:course_id>/', views.course_detail_view, name='course_detail'),
    path('courses/<int:course_id>/enroll/', views.enroll_course_view, name='enroll_course'),
    path('courses/<int:course_id>/player/', views.course_player_view, name='course_player'),
    path('courses/<int:course_id>/modules/<int:module_id>/complete/', views.complete_module_view, name='complete_module'),
    
    # Competency Matrix
    path('competency/', views.competency_matrix_view, name='competency_matrix'),
    
    # Knowledge Hub
    path('hub/', views.knowledge_hub_view, name='knowledge_hub'),
    path('hub/new/', views.article_create_view, name='article_create'),
    path('hub/<slug:slug>/', views.article_detail_view, name='article_detail'),
    
    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
