"""
Views for Capacity Connect Core LMS (V2).

Implements MVT architecture with:
- Predictive Career Trajectory & Adaptive Recommendations on Dashboard
- Peer Network, Follow System & Cohort Benchmarking Radar Overlays
- Real Multi-Question Graded Quizzes, Scenario Labs & Peer Study Notes
- Verifiable Course Completion Certificates & Render Health Check
"""

import json
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User
from django.db.models import Avg, Count, Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from .forms import (
    CompetencyAssessmentForm,
    CourseCreateForm,
    KnowledgeArticleForm,
    LabChallengeForm,
    LabSubmissionForm,
    LearnerProfileForm,
    LearnerRegistrationForm,
    ModuleCreateForm,
    ModuleNoteForm,
    QuizBuilderForm,
    QuizQuestionCreateForm,
)
from .models import (
    CareerTrack,
    Certificate,
    CompetencyScore,
    Course,
    Enrollment,
    KnowledgeArticle,
    LabSubmission,
    Module,
    ModuleProgress,
    PeerFollow,
    Quiz,
    QuizAttempt,
    QuizChoice,
    QuizQuestion,
)
from .services import (
    compute_cohort_benchmark_vector,
    evaluate_lab_submission,
    evaluate_quiz_submission,
    generate_futuristic_recommendations,
    get_or_create_profile,
    get_peer_activity_feed,
    get_peer_directory_and_matches,
    get_user_competency_map,
    mark_module_completed,
)


def health_check_view(request):
    """Lightweight liveness probe endpoint for Render / load balancers."""
    return JsonResponse({'status': 'ok', 'service': 'capacity-connect'})


def register_view(request):
    """Modern learner registration view with automatic profile initialization."""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = LearnerRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            get_or_create_profile(user)
            login(request, user)
            messages.success(
                request,
                f"Welcome to Capacity Connect, {user.first_name or user.username}! Your learner profile is active.",
            )
            return redirect('dashboard')
        messages.error(request, "Unable to complete registration. Please review the highlighted fields below.")
    else:
        form = LearnerRegistrationForm()

    return render(request, 'registration/register.html', {'form': form})


def login_view(request):
    """User login view with feedback messaging."""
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
                get_or_create_profile(user)
                messages.success(request, f"Welcome back, {username}!")
                next_url = request.GET.get('next', 'dashboard')
                return redirect(next_url)
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()

    return render(request, 'registration/login.html', {'form': form})


def logout_view(request):
    """User logout view."""
    logout(request)
    messages.info(request, "You have been logged out of Capacity Connect.")
    return redirect('login')


@login_required
def dashboard_view(request):
    """Main portal dashboard displaying KPIs, predictive trajectory, and peer signals."""
    user = request.user
    profile = get_or_create_profile(user)

    user_enrollments = Enrollment.objects.filter(user=user).select_related('course')
    total_enrolled = user_enrollments.count()
    completed_courses = user_enrollments.filter(status='completed').count()
    in_progress_courses = user_enrollments.filter(status='in_progress').count()

    competency_records = CompetencyScore.objects.filter(user=user)
    avg_competency = competency_records.aggregate(Avg('score'))['score__avg'] or 0.0

    advisor = generate_futuristic_recommendations(user, limit=3)
    diagnostics = advisor['diagnostics']
    peer_summary = get_peer_directory_and_matches(user)
    activity_feed = get_peer_activity_feed(user, limit=5)
    certificates = Certificate.objects.filter(user=user).select_related('course')

    dimension_keys = [key for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS]
    radar_labels = [label for _, label in CompetencyScore.COMPETENCY_DIMENSIONS]
    radar_data = [diagnostics['user_scores'][key] for key in dimension_keys]
    target_data = [float(diagnostics['target_scores'][key]) for key in dimension_keys]
    projected_data = [diagnostics['projected_scores'][key] for key in dimension_keys]

    context = {
        'profile': profile,
        'total_enrolled': total_enrolled,
        'completed_courses': completed_courses,
        'in_progress_courses': in_progress_courses,
        'avg_competency': round(avg_competency, 1),
        'user_enrollments': user_enrollments,
        'recent_articles': KnowledgeArticle.objects.all()[:3],
        'featured_courses': Course.objects.filter(is_published=True)[:3],
        'certificates': certificates,
        'diagnostics': diagnostics,
        'recommendations': advisor['recommendations'],
        'eta_forecast': advisor['eta_forecast'],
        'suggested_peers': peer_summary['suggested_peers'],
        'following_count': peer_summary['following_count'],
        'activity_feed': activity_feed,
        'radar_labels_json': json.dumps(radar_labels),
        'radar_data_json': json.dumps(radar_data),
        'target_data_json': json.dumps(target_data),
        'projected_data_json': json.dumps(projected_data),
    }
    return render(request, 'core_lms/dashboard.html', context)


def catalog_view(request):
    """Course catalog with category, level, and search filters."""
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
            Q(title__icontains=search_query)
            | Q(code__icontains=search_query)
            | Q(description__icontains=search_query)
        )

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


def _can_manage_course(user, course):
    """Return True if the user is staff, admin, or the assigned course instructor."""
    return user.is_authenticated and (
        user.is_staff or user.is_superuser or course.instructor_id == user.id
    )


def course_detail_view(request, course_id):
    """Detailed syllabus overview for a single course with instructor authoring controls."""
    course = get_object_or_404(Course, id=course_id)
    modules = course.modules.all().order_by('order')
    can_manage = _can_manage_course(request.user, course)

    is_enrolled = False
    enrollment = None
    completed_module_ids = set()
    certificate = None
    if request.user.is_authenticated:
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        is_enrolled = enrollment is not None
        completed_module_ids = set(
            ModuleProgress.objects.filter(
                user=request.user, module__course=course, completed=True
            ).values_list('module_id', flat=True)
        )
        certificate = Certificate.objects.filter(user=request.user, course=course).first()

    next_order = (modules.last().order + 1) if modules.exists() else 1
    context = {
        'course': course,
        'modules': modules,
        'can_manage': can_manage,
        'module_form': ModuleCreateForm(initial={'order': next_order}) if can_manage else None,
        'is_enrolled': is_enrolled,
        'enrollment': enrollment,
        'completed_module_ids': completed_module_ids,
        'certificate': certificate,
    }
    return render(request, 'core_lms/course_detail.html', context)


@login_required
def enroll_course_view(request, course_id):
    """Enroll the authenticated user into a course."""
    course = get_object_or_404(Course, id=course_id)
    _, created = Enrollment.objects.get_or_create(
        user=request.user,
        course=course,
        defaults={'status': 'in_progress', 'progress_percentage': 0},
    )
    if created:
        messages.success(request, f"Successfully enrolled in {course.title}!")
    else:
        messages.info(request, f"You are already enrolled in {course.title}.")
    return redirect('course_player', course_id=course.id)


@login_required
def course_player_view(request, course_id):
    """Interactive course reader with quizzes, scenario labs, and peer module notes."""
    course = get_object_or_404(Course, id=course_id)
    enrollment, _ = Enrollment.objects.get_or_create(
        user=request.user,
        course=course,
        defaults={'status': 'in_progress', 'progress_percentage': 0},
    )
    modules = list(course.modules.all().order_by('order'))

    if not modules:
        messages.warning(request, "This course currently has no published modules.")
        return redirect('course_detail', course_id=course.id)

    module_id = request.GET.get('module_id')
    current_module = (
        get_object_or_404(Module, id=module_id, course=course) if module_id else modules[0]
    )

    current_idx = modules.index(current_module)
    prev_module = modules[current_idx - 1] if current_idx > 0 else None
    next_module = modules[current_idx + 1] if current_idx < len(modules) - 1 else None

    completed_module_ids = set(
        ModuleProgress.objects.filter(
            user=request.user, module__course=course, completed=True
        ).values_list('module_id', flat=True)
    )
    mod_progress = ModuleProgress.objects.filter(user=request.user, module=current_module).first()

    quiz = getattr(current_module, 'quiz', None)
    quiz_questions = quiz.questions.prefetch_related('choices').all() if quiz else []
    latest_attempt = QuizAttempt.objects.filter(user=request.user, quiz=quiz).first() if quiz else None
    quiz_feedback = request.session.pop(f"quiz_feedback_{quiz.id}", None) if quiz else None

    lab_challenge = getattr(current_module, 'lab_challenge', None)
    lab_submission = (
        LabSubmission.objects.filter(user=request.user, challenge=lab_challenge).first()
        if lab_challenge
        else None
    )
    lab_form = LabSubmissionForm(instance=lab_submission) if lab_challenge else None

    module_notes = current_module.notes.select_related('author', 'author__profile')[:10]
    certificate = Certificate.objects.filter(user=request.user, course=course).first()

    context = {
        'course': course,
        'enrollment': enrollment,
        'modules': modules,
        'current_module': current_module,
        'prev_module': prev_module,
        'next_module': next_module,
        'completed_module_ids': completed_module_ids,
        'is_module_completed': current_module.id in completed_module_ids,
        'is_quiz_passed': bool(mod_progress and mod_progress.quiz_passed),
        'quiz': quiz,
        'quiz_questions': quiz_questions,
        'latest_attempt': latest_attempt,
        'quiz_feedback': quiz_feedback,
        'lab_challenge': lab_challenge,
        'lab_submission': lab_submission,
        'lab_form': lab_form,
        'module_notes': module_notes,
        'note_form': ModuleNoteForm(),
        'certificate': certificate,
        'can_manage': _can_manage_course(request.user, course),
        'progress_percentage': enrollment.progress_percentage,
    }
    return render(request, 'core_lms/course_player.html', context)


@login_required
def complete_module_view(request, course_id, module_id):
    """Mark module completed cleanly using exact ModuleProgress tracking."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    _, enrollment, certificate, first_completion = mark_module_completed(request.user, module)

    if certificate and first_completion:
        messages.success(
            request,
            f"Module completed! Course reached 100% — Certificate {certificate.certificate_code} issued!",
        )
    else:
        messages.success(
            request,
            f"Module '{module.title}' completed! Progress updated to {enrollment.progress_percentage}%.",
        )

    next_module = course.modules.filter(order__gt=module.order).order_by('order').first()
    if next_module:
        return redirect(f"/courses/{course.id}/player/?module_id={next_module.id}")
    return redirect('course_player', course_id=course.id)


@login_required
def submit_quiz_view(request, course_id, module_id):
    """Evaluate a multi-question module quiz submission and store results."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    quiz = getattr(module, 'quiz', None)
    if request.method != 'POST' or quiz is None:
        return redirect(f"{reverse('course_player', args=[course.id])}?module_id={module.id}")

    attempt, feedback_rows = evaluate_quiz_submission(request.user, quiz, request.POST)
    request.session[f"quiz_feedback_{quiz.id}"] = [
        {
            'prompt': row['question'].prompt,
            'is_correct': row['is_correct'],
            'correct_text': row['correct_choice'].text if row['correct_choice'] else 'Verified choice',
            'explanation': row['question'].explanation,
        }
        for row in feedback_rows
    ]
    if attempt.passed:
        messages.success(
            request,
            f"Quiz passed with {attempt.score_percentage}%! +50 XP and competency matrix boosted.",
        )
    else:
        messages.warning(
            request,
            f"Score: {attempt.score_percentage}% (Requires {quiz.passing_score}%). Review explanations below and retry.",
        )
    return redirect(f"{reverse('course_player', args=[course.id])}?module_id={module.id}")


@login_required
def submit_lab_view(request, course_id, module_id):
    """Submit and verify a hands-on architecture scenario lab response."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    challenge = getattr(module, 'lab_challenge', None)
    player_url = f"{reverse('course_player', args=[course.id])}?module_id={module.id}"

    if request.method != 'POST' or challenge is None:
        return redirect(player_url)

    form = LabSubmissionForm(request.POST)
    if not form.is_valid():
        messages.error(request, form.errors['submission_text'][0])
        return redirect(player_url)

    submission = evaluate_lab_submission(request.user, challenge, form.cleaned_data['submission_text'])
    if submission.status == 'verified':
        messages.success(request, f"Lab verified ({submission.score_percentage}% coverage)! +{challenge.xp_reward} XP awarded.")
    else:
        messages.warning(request, f"Lab needs revision: {submission.feedback}")
    return redirect(player_url)


@login_required
def add_module_note_view(request, course_id, module_id):
    """Post a peer troubleshooting tip or discussion note under a module."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    player_url = f"{reverse('course_player', args=[course.id])}?module_id={module.id}"

    if request.method == 'POST':
        form = ModuleNoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.module = module
            note.author = request.user
            note.save()
            profile = get_or_create_profile(request.user)
            profile.xp_points += 10
            profile.save(update_fields=['xp_points'])
            messages.success(request, "Study note shared with peers (+10 XP).")
        else:
            messages.error(request, "Study note must contain at least 5 characters.")
    return redirect(player_url)


def _resolve_comparison_overlay(user, compare_param):
    """Build comparison label and score list against cohort or followed peer."""
    dimension_keys = [key for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS]
    if not compare_param:
        cohort_vec = compute_cohort_benchmark_vector()
        return "Cohort Average Benchmark", [cohort_vec[k] for k in dimension_keys], None

    if compare_param == 'cohort_avg':
        cohort_vec = compute_cohort_benchmark_vector()
        return "Cohort Average Benchmark", [cohort_vec[k] for k in dimension_keys], None

    peer_user = User.objects.filter(username=compare_param).first()
    if peer_user and peer_user.id != user.id:
        peer_map = get_user_competency_map(peer_user)
        label = f"Peer: {peer_user.get_full_name() or peer_user.username}"
        return label, [peer_map[k] for k in dimension_keys], peer_user

    cohort_vec = compute_cohort_benchmark_vector()
    return "Cohort Average Benchmark", [cohort_vec[k] for k in dimension_keys], None


@login_required
def competency_matrix_view(request):
    """Visual competency matrix with benchmark comparison, career track, and staff evaluation."""
    user = request.user
    profile = get_or_create_profile(user)

    if request.method == 'POST':
        if not (user.is_staff or user.is_superuser):
            messages.error(request, "Only instructors or academic evaluators can submit formal score overrides.")
            return redirect('competency_matrix')
        form = CompetencyAssessmentForm(request.POST)
        if form.is_valid():
            score_instance = form.save(commit=False)
            score_instance.evaluator = user
            score_instance.save()
            messages.success(
                request,
                f"Competency score for '{score_instance.get_competency_area_display()}' updated successfully!",
            )
            return redirect('competency_matrix')
        messages.error(request, "Failed to update competency score. Please review form errors.")
    else:
        form = CompetencyAssessmentForm(initial={'user': user})

    tracks = CareerTrack.objects.all()
    track_id = request.GET.get('track_id')
    selected_track = CareerTrack.objects.filter(id=track_id).first() if track_id else profile.target_track
    compare_param = request.GET.get('compare', '')
    compare_label, compare_data, compared_peer = _resolve_comparison_overlay(user, compare_param)

    advisor = generate_futuristic_recommendations(user, track=selected_track, limit=3)
    diagnostics = advisor['diagnostics']
    scores = CompetencyScore.objects.filter(user=user)
    followed_users = User.objects.filter(follower_relations__follower=user).order_by('username')

    dimension_keys = [key for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS]
    labels = [label for _, label in CompetencyScore.COMPETENCY_DIMENSIONS]
    dataset = [diagnostics['user_scores'][key] for key in dimension_keys]
    target_dataset = [float(diagnostics['target_scores'][key]) for key in dimension_keys]
    avg_score = sum(dataset) / len(dataset) if dataset else 0.0

    context = {
        'scores': scores,
        'form': form,
        'tracks': tracks,
        'selected_track': diagnostics['track'],
        'diagnostics': diagnostics,
        'recommendations': advisor['recommendations'],
        'followed_users': followed_users,
        'compare_param': compare_param,
        'compare_label': compare_label,
        'compared_peer': compared_peer,
        'chart_labels_json': json.dumps(labels),
        'chart_data_json': json.dumps(dataset),
        'target_data_json': json.dumps(target_dataset),
        'compare_data_json': json.dumps(compare_data),
        'avg_score': round(avg_score, 1),
    }
    return render(request, 'core_lms/competency_matrix.html', context)


@login_required
def peer_network_view(request):
    """Cohort leaderboard and smart mentor/peer discovery page."""
    domain_filter = request.GET.get('domain', '')
    directory = get_peer_directory_and_matches(request.user, domain_filter=domain_filter)
    context = {
        'leaderboard': directory['leaderboard'],
        'suggested_peers': directory['suggested_peers'],
        'following_count': directory['following_count'],
        'weak_areas': directory['weak_areas'],
        'domain_choices': CompetencyScore.COMPETENCY_DIMENSIONS,
        'selected_domain': domain_filter,
    }
    return render(request, 'core_lms/peer_network.html', context)


@login_required
def peer_profile_view(request, username):
    """Inspect a peer or mentor's skill radar overlay and follow their learning blueprint."""
    peer_user = get_object_or_404(User, username=username)
    peer_profile = get_or_create_profile(peer_user)
    if not peer_profile.is_public and peer_user != request.user and not request.user.is_staff:
        messages.warning(request, "This learner profile is set to private.")
        return redirect('peer_network')

    is_following = PeerFollow.objects.filter(follower=request.user, following=peer_user).exists()
    peer_map = get_user_competency_map(peer_user)
    my_map = get_user_competency_map(request.user)
    dimension_keys = [key for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS]
    labels = [label for _, label in CompetencyScore.COMPETENCY_DIMENSIONS]

    peer_enrollments = Enrollment.objects.filter(user=peer_user).select_related('course').order_by('-progress_percentage')
    my_enrolled_ids = set(Enrollment.objects.filter(user=request.user).values_list('course_id', flat=True))
    peer_articles = KnowledgeArticle.objects.filter(author=peer_user)[:4]
    peer_certificates = Certificate.objects.filter(user=peer_user).select_related('course')

    peer_avg = round(sum(peer_map.values()) / len(peer_map), 1) if peer_map else 0.0
    context = {
        'peer_user': peer_user,
        'peer_profile': peer_profile,
        'is_self': peer_user == request.user,
        'is_following': is_following,
        'peer_avg': peer_avg,
        'peer_enrollments': peer_enrollments,
        'my_enrolled_ids': my_enrolled_ids,
        'peer_articles': peer_articles,
        'peer_certificates': peer_certificates,
        'labels_json': json.dumps(labels),
        'peer_scores_json': json.dumps([peer_map[k] for k in dimension_keys]),
        'my_scores_json': json.dumps([my_map[k] for k in dimension_keys]),
    }
    return render(request, 'core_lms/peer_profile.html', context)


@login_required
def toggle_follow_view(request, username):
    """Follow or unfollow another learner/mentor and redirect cleanly."""
    target_user = get_object_or_404(User, username=username)
    if request.method != 'POST':
        return redirect('peer_profile', username=target_user.username)

    if target_user == request.user:
        messages.warning(request, "You cannot follow your own account.")
    else:
        relation = PeerFollow.objects.filter(follower=request.user, following=target_user).first()
        if relation:
            relation.delete()
            messages.info(request, f"Unfollowed {target_user.get_full_name() or target_user.username}.")
        else:
            PeerFollow.objects.create(follower=request.user, following=target_user)
            messages.success(
                request,
                f"Now following {target_user.get_full_name() or target_user.username}! Compare scores or adopt their path.",
            )

    next_url = request.POST.get('next')
    if next_url and next_url.startswith('/'):
        return redirect(next_url)
    return redirect('peer_profile', username=target_user.username)


@login_required
def profile_settings_view(request):
    """Allow learners to configure target career track, study goal, and public peer visibility."""
    profile = get_or_create_profile(request.user)
    if request.method == 'POST':
        form = LearnerProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Career target & study preferences updated!")
            return redirect('dashboard')
    else:
        form = LearnerProfileForm(instance=profile)

    return render(request, 'core_lms/profile_settings.html', {'form': form, 'profile': profile})


def certificate_detail_view(request, cert_code):
    """Display verifiable digital completion certificate."""
    certificate = get_object_or_404(Certificate, certificate_code=cert_code)
    return render(request, 'core_lms/certificate_detail.html', {'certificate': certificate})


def knowledge_hub_view(request):
    """Knowledge Hub publication directory."""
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
            Q(title__icontains=query)
            | Q(summary__icontains=query)
            | Q(content__icontains=query)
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
    """Individual technical article reader."""
    article = get_object_or_404(KnowledgeArticle, slug=slug)
    related_articles = KnowledgeArticle.objects.filter(category=article.category).exclude(id=article.id)[:3]
    tag_list = [t.strip() for t in article.tags.split(',') if t.strip()]

    context = {
        'article': article,
        'related_articles': related_articles,
        'tag_list': tag_list,
    }
    return render(request, 'core_lms/article_detail.html', context)


@login_required
def course_create_view(request):
    """Allow instructors or administrators to publish new courses."""
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "Only instructors or administrators can author catalog courses.")
        return redirect('catalog')

    if request.method == 'POST':
        form = CourseCreateForm(request.POST)
        if form.is_valid():
            course = form.save(commit=False)
            course.instructor = request.user
            course.save()
            messages.success(request, f"Course '{course.title}' created! Add your chapters and custom quizzes below.")
            return redirect('course_detail', course_id=course.id)
    else:
        form = CourseCreateForm()

    return render(request, 'core_lms/course_form.html', {'form': form})


@login_required
def module_create_view(request, course_id):
    """Allow course instructors to add new curriculum chapters directly inside a course."""
    course = get_object_or_404(Course, id=course_id)
    if not _can_manage_course(request.user, course):
        messages.error(request, "You do not have permission to edit modules for this course.")
        return redirect('course_detail', course_id=course.id)

    if request.method != 'POST':
        return redirect('course_detail', course_id=course.id)

    form = ModuleCreateForm(request.POST)
    if not form.is_valid():
        messages.error(request, "Unable to add module. Please check order and duration fields.")
        return redirect('course_detail', course_id=course.id)

    module = form.save(commit=False)
    module.course = course
    if Module.objects.filter(course=course, order=module.order).exists():
        max_order = course.modules.order_by('-order').values_list('order', flat=True).first() or 0
        module.order = max_order + 1
    module.save()
    messages.success(request, f"Module '{module.title}' added! You can now build a custom quiz or scenario lab for it.")

    if request.POST.get('next_action') == 'build_quiz':
        return redirect('quiz_builder', course_id=course.id, module_id=module.id)
    return redirect('course_detail', course_id=course.id)


def _create_question_from_form(quiz, question_form):
    """Persist a custom QuizQuestion and up to 4 choices onto the given Quiz."""
    data = question_form.cleaned_data
    next_order = quiz.questions.count() + 1
    question = QuizQuestion.objects.create(
        quiz=quiz,
        prompt=data['prompt'].strip(),
        explanation=(data.get('explanation') or '').strip(),
        order=next_order,
    )
    selected_idx = data['correct_choice']
    for idx in ('1', '2', '3', '4'):
        choice_text = (data.get(f'choice_{idx}') or '').strip()
        if choice_text:
            QuizChoice.objects.create(
                question=question,
                text=choice_text,
                is_correct=(idx == selected_idx),
            )
    quiz.total_questions = quiz.questions.count()
    quiz.save(update_fields=['total_questions'])


def _sync_quiz_metadata_from_post(module, quiz, post_data):
    """Apply synced title/passing_score fields when creating or updating via question submission."""
    title_raw = (post_data.get('quiz_title_sync') or '').strip()
    pass_raw = (post_data.get('quiz_passing_score_sync') or '').strip()
    passing_val = quiz.passing_score if quiz else 70
    if pass_raw.isdigit():
        parsed = int(pass_raw)
        if 0 <= parsed <= 100:
            passing_val = parsed

    if quiz is None:
        return Quiz.objects.create(
            module=module,
            title=title_raw or f"{module.title} Knowledge Check",
            passing_score=passing_val,
            total_questions=0,
        )

    changed = False
    if title_raw and quiz.title != title_raw:
        quiz.title = title_raw
        changed = True
    if pass_raw.isdigit() and quiz.passing_score != passing_val:
        quiz.passing_score = passing_val
        changed = True
    if changed:
        quiz.save(update_fields=['title', 'passing_score'])
    return quiz


@login_required
def quiz_builder_view(request, course_id, module_id):
    """Custom quiz and question builder studio for course instructors."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    if not _can_manage_course(request.user, course):
        messages.error(request, "Only instructors or administrators can edit module quizzes.")
        return redirect('course_detail', course_id=course.id)

    quiz = getattr(module, 'quiz', None)
    quiz_form = QuizBuilderForm(instance=quiz, initial={'title': f"{module.title} Knowledge Check"} if not quiz else None)
    question_form = QuizQuestionCreateForm()

    if request.method == 'POST':
        action = request.POST.get('action', 'save_quiz')
        if action == 'save_quiz':
            quiz_form = QuizBuilderForm(request.POST, instance=quiz)
            if quiz_form.is_valid():
                saved_quiz = quiz_form.save(commit=False)
                saved_quiz.module = module
                saved_quiz.total_questions = saved_quiz.questions.count() if saved_quiz.pk else 0
                saved_quiz.save()
                messages.success(
                    request,
                    f"Quiz '{saved_quiz.title}' updated (Minimum passing marks: {saved_quiz.passing_score}%).",
                )
                return redirect('quiz_builder', course_id=course.id, module_id=module.id)
            messages.error(request, "Unable to save quiz settings. Please check title and passing percentage (0–100%).")
        elif action == 'add_question':
            question_form = QuizQuestionCreateForm(request.POST)
            if question_form.is_valid():
                quiz = _sync_quiz_metadata_from_post(module, quiz, request.POST)
                _create_question_from_form(quiz, question_form)
                messages.success(request, f"Custom question added! (Pass criteria: {quiz.passing_score}%)")
                return redirect('quiz_builder', course_id=course.id, module_id=module.id)
            messages.error(request, "Unable to add question. Review highlighted fields below.")

    questions = quiz.questions.prefetch_related('choices').all() if quiz else []
    context = {
        'course': course,
        'module': module,
        'quiz': quiz,
        'questions': questions,
        'quiz_form': quiz_form,
        'question_form': question_form,
    }
    return render(request, 'core_lms/quiz_builder.html', context)


@login_required
def delete_quiz_question_view(request, course_id, module_id, question_id):
    """Remove a question from an instructor-authored quiz."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    if not _can_manage_course(request.user, course):
        messages.error(request, "Permission denied.")
        return redirect('course_detail', course_id=course.id)

    if request.method == 'POST' and hasattr(module, 'quiz'):
        question = get_object_or_404(QuizQuestion, id=question_id, quiz=module.quiz)
        question.delete()
        module.quiz.total_questions = module.quiz.questions.count()
        module.quiz.save(update_fields=['total_questions'])
        messages.info(request, "Question deleted from quiz.")
    return redirect('quiz_builder', course_id=course.id, module_id=module.id)


@login_required
def lab_builder_view(request, course_id, module_id):
    """Allow instructors to attach or edit a hands-on scenario lab on a module."""
    course = get_object_or_404(Course, id=course_id)
    module = get_object_or_404(Module, id=module_id, course=course)
    if not _can_manage_course(request.user, course):
        messages.error(request, "Only instructors or administrators can edit module labs.")
        return redirect('course_detail', course_id=course.id)

    challenge = getattr(module, 'lab_challenge', None)
    if request.method == 'POST':
        form = LabChallengeForm(request.POST, instance=challenge)
        if form.is_valid():
            saved_lab = form.save(commit=False)
            saved_lab.module = module
            saved_lab.save()
            messages.success(request, f"Scenario lab '{saved_lab.title}' saved for {module.title}!")
            return redirect('course_detail', course_id=course.id)
    else:
        form = LabChallengeForm(instance=challenge)

    return render(
        request,
        'core_lms/lab_builder.html',
        {'course': course, 'module': module, 'challenge': challenge, 'form': form},
    )


@login_required
def article_create_view(request):
    """Allow staff/users to contribute to the Knowledge Hub."""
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
