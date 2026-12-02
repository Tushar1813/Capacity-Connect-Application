"""
URL Configuration for core_lms application.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Dashboard & Catalog
    path('', views.dashboard_view, name='dashboard'),
    path('health/', views.health_check_view, name='health_check'),
    path('catalog/', views.catalog_view, name='catalog'),

    # Courses, Player, Instructor Studio, Quizzes & Labs
    path('courses/new/', views.course_create_view, name='course_create'),
    path('courses/<int:course_id>/', views.course_detail_view, name='course_detail'),
    path('courses/<int:course_id>/enroll/', views.enroll_course_view, name='enroll_course'),
    path('courses/<int:course_id>/player/', views.course_player_view, name='course_player'),
    path('courses/<int:course_id>/modules/new/', views.module_create_view, name='module_create'),
    path('courses/<int:course_id>/modules/<int:module_id>/complete/', views.complete_module_view, name='complete_module'),
    path('courses/<int:course_id>/modules/<int:module_id>/quiz/', views.submit_quiz_view, name='submit_quiz'),
    path('courses/<int:course_id>/modules/<int:module_id>/quiz/builder/', views.quiz_builder_view, name='quiz_builder'),
    path(
        'courses/<int:course_id>/modules/<int:module_id>/quiz/questions/<int:question_id>/delete/',
        views.delete_quiz_question_view,
        name='delete_quiz_question',
    ),
    path('courses/<int:course_id>/modules/<int:module_id>/lab/', views.submit_lab_view, name='submit_lab'),
    path('courses/<int:course_id>/modules/<int:module_id>/lab/builder/', views.lab_builder_view, name='lab_builder'),
    path('courses/<int:course_id>/modules/<int:module_id>/note/', views.add_module_note_view, name='add_module_note'),

    # Competency Matrix & Certificates
    path('competency/', views.competency_matrix_view, name='competency_matrix'),
    path('certificates/<str:cert_code>/', views.certificate_detail_view, name='certificate_detail'),

    # Peer Network & Learning Blueprints
    path('network/', views.peer_network_view, name='peer_network'),
    path('peers/<str:username>/', views.peer_profile_view, name='peer_profile'),
    path('peers/<str:username>/follow/', views.toggle_follow_view, name='toggle_follow'),
    path('profile/settings/', views.profile_settings_view, name='profile_settings'),

    # Knowledge Hub
    path('hub/', views.knowledge_hub_view, name='knowledge_hub'),
    path('hub/new/', views.article_create_view, name='article_create'),
    path('hub/<slug:slug>/', views.article_detail_view, name='article_detail'),

    # Authentication
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]
