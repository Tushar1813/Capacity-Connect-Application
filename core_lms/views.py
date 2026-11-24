"""
Views for Capacity Connect Core LMS.

Implements MVT architecture:
- Dashboard: Central learner/admin metrics and competency summary
- Catalog: Filterable course directory
- CoursePlayer: Interactive modular syllabus reader with quiz evaluation
- CompetencyMatrix: Radar and bar analytics visualizer using Chart.js
- KnowledgeHub: Technical publications and playbooks repository
- Auth: Custom registration, login, and session management
"""

import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.utils import timezone
from django.http import JsonResponse

from .models import Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle
from .forms import CourseCreateForm, ModuleCreateForm, CompetencyAssessmentForm, KnowledgeArticleForm, LearnerRegistrationForm


def register_view(request):
    """
    Modern learner registration view.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LearnerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f"Welcome to Capacity Connect, {user.first_name or user.username}! Your learner profile is now active.")
            return redirect('dashboard')
        else:
            messages.error(request, "Unable to complete registration. Please review the highlighted fields below.")
    else:
        form = LearnerRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    """
    User login view with feedback messaging.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """
    User logout view.
    """
    logout(request)
    messages.info(request, "You have been logged out of Capacity Connect.")
    return redirect('login')


@login_required
def dashboard_view(request):
    """
    Main portal dashboard displaying KPIs, active enrollments, and competency highlights.
    """
    user = request.user
    
    # Enrollments for the user
    user_enrollments = Enrollment.objects.filter(user=user).select_related('course')
    total_enrolled = user_enrollments.count()
    completed_courses = user_enrollments.filter(status='completed').count()
    in_progress_courses = user_enrollments.filter(status='in_progress').count()
    
    # Competency data for Chart.js
    competency_records = CompetencyScore.objects.filter(user=user)
    avg_competency = competency_records.aggregate(Avg('score'))['score__avg'] or 0.0

    radar_labels = [label for key, label in CompetencyScore.COMPETENCY_DIMENSIONS]
    radar_data = []
    for key, label in CompetencyScore.COMPETENCY_DIMENSIONS:
        score_obj = competency_records.filter(competency_area=key).first()
        radar_data.append(float(score_obj.score) if score_obj else 0.0)

    # Recent articles from Knowledge Hub
    recent_articles = KnowledgeArticle.objects.all()[:3]
    featured_courses = Course.objects.filter(is_published=True)[:3]

    context = {
        'total_enrolled': total_enrolled,
        'completed_courses': completed_courses,
        'in_progress_courses': in_progress_courses,
        'avg_competency': round(avg_competency, 1),
        'user_enrollments': user_enrollments,
        'recent_articles': recent_articles,
        'featured_courses': featured_courses,
        'radar_labels_json': json.dumps(radar_labels),
        'radar_data_json': json.dumps(radar_data),
    }
    return render(request, 'core_lms/dashboard.html', context)


def catalog_view(request):
    """
    Course catalog with category and level filters.
    """
    courses = Course.objects.filter(is_published=True).select_related('instructor').annotate(
        module_count=Count('modules')
    )

    category_filter = request.GET.get('category', '')
    level_filter = request.GET.get('level', '')
    search_query = request.GET.get('q', '')

    if category_filter:
        courses = courses.filter(category=category_filter)
    if level_filter:
        courses = courses.filter(level=level_filter)
    if search_query:
        courses = courses.filter(
            Q(title__icontains=search_query) |
            Q(code__icontains=search_query) |
            Q(description__icontains=search_query)
        )

    # User enrollment course IDs
    enrolled_course_ids = []
    if request.user.is_authenticated:
        enrolled_course_ids = list(
            Enrollment.objects.filter(user=request.user).values_list('course_id', flat=True)
        )

    context = {
        'courses': courses,
        'category_choices': Course.CATEGORY_CHOICES,
        'level_choices': Course.LEVEL_CHOICES,
        'selected_category': category_filter,
        'selected_level': level_filter,
        'search_query': search_query,
        'enrolled_course_ids': enrolled_course_ids,
    }
    return render(request, 'core_lms/catalog.html', context)


def course_detail_view(request, course_id):
    """
    Detailed syllabus overview for a single course.
    """
    course = get_object_or_404(Course, id=course_id)
    modules = course.modules.all().order_by('order')
    
    is_enrolled = False
    enrollment = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        is_enrolled = enrollment is not None

    context = {
        'course': course,
        'modules': modules,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
    }
    return render(request, 'core_lms/course_detail.html', context)


@login_required
def enroll_course_view(request, course_id):
    """
    Enroll the authenticated user into a course.
    """
    course = get_object_or_404(Course, id=course_id)
    enrollment, created = Enrollment.objects.get_or_create(
        user=request.user,
        course=course,
        defaults={'status': 'in_progress', 'progress_percentage': 0}
    )
    if created:
        messages.success(request, f"Successfully enrolled in {course.title}!")
    else:
        messages.info(request, f"You are already enrolled in {course.title}.")
    
    return redirect('course_player', course_id=course.id)


@login_required
def course_player_view(request, course_id):
    """
    Interactive course reader with module navigation and embedded quiz knowledge check.
    Automatically initializes enrollment if user navigates directly.
    """
    course = get_object_or_404(Course, id=course_id)
    enrollment, _ = Enrollment.objects.get_or_create(
        user=request.user,
        course=course,
        defaults={'status': 'in_progress', 'progress_percentage': 0}
    )
    modules = list(course.modules.all().order_by('order'))

    if not modules:
        messages.warning(request, "This course currently has no published modules.")
        return redirect('course_detail', course_id=course.id)

    # Active module selection
    module_id = request.GET.get('module_id')
    current_module = None
    if module_id:
        current_module = get_object_or_404(Module, id=module_id, course=course)
    else:
        current_module = modules[0]

    # Calculate index & next/prev modules
    current_idx = modules.index(current_module)
    prev_module = modules[current_idx - 1] if current_idx > 0 else None
    next_module = modules[current_idx + 1] if current_idx < len(modules) - 1 else None

    # Quiz for the current module if available
    quiz = getattr(current_module, 'quiz', None)

    context = {
        'course': course,
        'enrollment': enrollment,
        'modules': modules,
        'current_module': current_module,
        'prev_module': prev_module,
        'next_module': next_module,
        'quiz': quiz,
        'progress_percentage': enrollment.progress_percentage,
    }
    return render(request, 'core_lms/course_player.html', context)


@login_required
def complete_module_view(request, course_id, module_id):
    """
    Marks a module as completed and increments course enrollment progress.
    """
    course = get_object_or_404(Course, id=course_id)
    enrollment = get_object_or_404(Enrollment, user=request.user, course=course)
    module = get_object_or_404(Module, id=module_id, course=course)
    
    total_modules = course.modules.count()
    if total_modules > 0:
        step_increment = int(100 / total_modules)
        new_progress = min(100, enrollment.progress_percentage + step_increment)
        
        # If last module or at 100%, mark complete
        if new_progress >= 95 or module.order == total_modules:
            new_progress = 100
            enrollment.status = 'completed'
            enrollment.completed_at = timezone.now()
        else:
            enrollment.status = 'in_progress'

        enrollment.progress_percentage = new_progress
        enrollment.save()
        messages.success(request, f"Module '{module.title}' completed! Progress updated to {new_progress}%.")

    next_module = course.modules.filter(order__gt=module.order).order_by('order').first()
    if next_module:
        return redirect(f"/courses/{course.id}/player/?module_id={next_module.id}")
    return redirect('course_player', course_id=course.id)


@login_required
def competency_matrix_view(request):
    """
    Visual competency matrix with Chart.js radar & bar visualizations and assessment updates.
    """
    user = request.user
    
    if request.method == 'POST':
        form = CompetencyAssessmentForm(request.POST)
        if form.is_valid():
            score_instance = form.save(commit=False)
            score_instance.evaluator = request.user
            score_instance.save()
            messages.success(request, f"Competency score for '{score_instance.get_competency_area_display()}' updated successfully!")
            return redirect('competency_matrix')
        else:
            messages.error(request, "Failed to update competency score. Please review form errors.")
    else:
        form = CompetencyAssessmentForm(initial={'user': user})

    # Fetch competency records for current user
    scores = CompetencyScore.objects.filter(user=user)
    
    labels = [label for key, label in CompetencyScore.COMPETENCY_DIMENSIONS]
    score_map = {s.competency_area: float(s.score) for s in scores}
    dataset = [score_map.get(key, 0.0) for key, label in CompetencyScore.COMPETENCY_DIMENSIONS]

    avg_score = sum(dataset) / len(dataset) if dataset else 0.0

    context = {
        'scores': scores,
        'form': form,
        'chart_labels_json': json.dumps(labels),
        'chart_data_json': json.dumps(dataset),
        'avg_score': round(avg_score, 1),
    }
    return render(request, 'core_lms/competency_matrix.html', context)


def knowledge_hub_view(request):
    """
    Knowledge Hub publication directory.
    """
    articles = KnowledgeArticle.objects.all().select_related('author')
    category_filter = request.GET.get('category', '')
    tag_filter = request.GET.get('tag', '')
    query = request.GET.get('q', '')

    if category_filter:
        articles = articles.filter(category=category_filter)
    if tag_filter:
        articles = articles.filter(tags__icontains=tag_filter)
    if query:
        articles = articles.filter(
            Q(title__icontains=query) |
            Q(summary__icontains=query) |
            Q(content__icontains=query)
        )

    featured_articles = KnowledgeArticle.objects.filter(is_featured=True)[:2]

    context = {
        'articles': articles,
        'featured_articles': featured_articles,
        'categories': KnowledgeArticle.CATEGORY_CHOICES,
        'selected_category': category_filter,
        'selected_tag': tag_filter,
        'search_query': query,
    }
    return render(request, 'core_lms/knowledge_hub.html', context)


def article_detail_view(request, slug):
    """
    Individual technical article reader.
    """
    article = get_object_or_404(KnowledgeArticle, slug=slug)
    related_articles = KnowledgeArticle.objects.filter(category=article.category).exclude(id=article.id)[:3]
    
    # Process comma-separated tags
    tag_list = [t.strip() for t in article.tags.split(',') if t.strip()]

    context = {
        'article': article,
        'related_articles': related_articles,
        'tag_list': tag_list,
    }
    return render(request, 'core_lms/article_detail.html', context)


@login_required
def course_create_view(request):
    """
    Allows instructors or administrators to publish new courses using custom forms.
    """
    if request.method == 'POST':
        form = CourseCreateForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, f"Course '{course.title}' created successfully! Now add learning modules.")
            return redirect('course_detail', course_id=course.id)
    else:
        form = CourseCreateForm()

    return render(request, 'core_lms/course_form.html', {'form': form})


@login_required
def article_create_view(request):
    """
    Allows staff/users to contribute to the Knowledge Hub.
    """
    if request.method == 'POST':
        form = KnowledgeArticleForm(request.POST)
        if form.is_valid():
            article = form.save(commit=False)
            article.author = request.user
            article.save()
            messages.success(request, f"Article '{article.title}' published to Knowledge Hub!")
            return redirect('article_detail', slug=article.slug)
    else:
        form = KnowledgeArticleForm()

    return render(request, 'core_lms/article_form.html', {'form': form})
