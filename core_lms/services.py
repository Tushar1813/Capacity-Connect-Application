"""
Domain services for Capacity Connect V2.

Encapsulates:
- Career readiness diagnostics and predictive next-best-action recommendations
- Cohort leaderboard, peer matching, and follow comparisons
- Real multi-question quiz evaluation and hands-on scenario lab verification
- Exact per-module progress aggregation and verifiable certificate generation
"""

from datetime import timedelta
from django.db.models import Avg, Count
from django.utils import timezone

from .models import (
    CareerTrack,
    Certificate,
    CompetencyScore,
    Course,
    Enrollment,
    KnowledgeArticle,
    LabSubmission,
    LearnerProfile,
    ModuleProgress,
    PeerFollow,
    QuizAttempt,
)

CATEGORY_TO_COMPETENCY = {
    'cloud_devops': 'cloud_devops',
    'software_eng': 'software_eng',
    'agile_gov': 'agile_delivery',
    'data_analytics': 'data_literacy',
    'security': 'cybersecurity',
}

LEVEL_WEIGHTS = {
    'foundational': 4,
    'intermediate': 8,
    'advanced': 12,
}


def get_or_create_profile(user):
    """Return existing LearnerProfile or create one attached to a default CareerTrack."""
    profile, _ = LearnerProfile.objects.get_or_create(user=user)
    if profile.target_track is None:
        default_track = CareerTrack.objects.first()
        if default_track is not None:
            profile.target_track = default_track
            profile.save(update_fields=['target_track'])
    return profile


def get_user_competency_map(user):
    """Return a dict mapping all 5 competency dimension keys to float scores."""
    records = CompetencyScore.objects.filter(user=user)
    existing = {row.competency_area: float(row.score) for row in records}
    return {key: existing.get(key, 0.0) for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS}


def boost_competency_score(user, category_key, delta, note):
    """Increment the learner CompetencyScore matching a course category."""
    area = CATEGORY_TO_COMPETENCY.get(category_key, 'cloud_devops')
    record = CompetencyScore.objects.filter(user=user, competency_area=area).first()
    if record:
        new_score = min(100.0, float(record.score) + float(delta))
        record.score = round(new_score, 2)
        record.remarks = note
        record.save()
        return record

    baseline = min(100.0, 58.0 + float(delta))
    return CompetencyScore.objects.create(
        user=user,
        competency_area=area,
        score=round(baseline, 2),
        remarks=note,
    )


def _resolve_priority_label(gap):
    if gap >= 20:
        return "Critical Gap"
    if gap > 0:
        return "Growth Focus"
    return "Benchmark Met"


def compute_readiness_and_gaps(user, track=None):
    """Analyze learner scores against a target CareerTrack and compute skill projections."""
    profile = get_or_create_profile(user)
    active_track = track or profile.target_track or CareerTrack.objects.first()
    target_vec = active_track.target_vector() if active_track else {
        key: 80 for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS
    }

    user_scores = get_user_competency_map(user)
    gaps = []
    achieved_sum = 0.0
    target_sum = 0.0

    for key, label in CompetencyScore.COMPETENCY_DIMENSIONS:
        current = user_scores[key]
        target = float(target_vec.get(key, 80))
        gap = round(target - current, 1)
        achieved_sum += min(current, target)
        target_sum += target
        gaps.append({
            'area': key,
            'label': label,
            'current': round(current, 1),
            'target': round(target, 1),
            'gap': gap,
            'priority': _resolve_priority_label(gap),
        })

    gaps_sorted = sorted(gaps, key=lambda item: item['gap'], reverse=True)
    readiness_index = round((achieved_sum / target_sum) * 100, 1) if target_sum else 0.0
    projected_scores = {
        key: round(min(100.0, user_scores[key] + (10.0 if target_vec[key] > user_scores[key] else 3.0)), 1)
        for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS
    }

    return {
        'track': active_track,
        'readiness_index': readiness_index,
        'user_scores': user_scores,
        'target_scores': target_vec,
        'projected_scores': projected_scores,
        'gaps': gaps_sorted,
        'weakest_area': gaps_sorted[0] if gaps_sorted else None,
    }


def _find_top_mentor_for_area(area, exclude_user):
    score_obj = (
        CompetencyScore.objects.filter(
            competency_area=area,
            user__profile__is_public=True,
        )
        .exclude(user=exclude_user)
        .select_related('user', 'user__profile')
        .order_by('-score')
        .first()
    )
    return score_obj


def _build_course_recommendation(course, enrollment, gap_map, completed_module_ids, exclude_user):
    comp_key = CATEGORY_TO_COMPETENCY.get(course.category, 'cloud_devops')
    gap_info = gap_map.get(comp_key, {'gap': 10.0, 'label': course.get_category_display()})
    gap_val = max(0.0, gap_info['gap'])

    remaining_mods = [m for m in course.modules.all() if m.id not in completed_module_ids]
    remaining_minutes = sum(m.estimated_duration for m in remaining_mods)
    est_hours = round(remaining_minutes / 60.0, 1) if remaining_minutes else 0.5
    projected_gain = round(min(15.0, max(5.0, gap_val * 0.45)), 1)

    in_progress_bonus = 12.0 if enrollment and enrollment.status == 'in_progress' else 0.0
    peer_bonus = min(15.0, course.peer_count * 3.0)
    priority_score = round(gap_val * 1.4 + LEVEL_WEIGHTS.get(course.level, 5) + in_progress_bonus + peer_bonus, 1)

    mentor_score = _find_top_mentor_for_area(comp_key, exclude_user)
    related_article = KnowledgeArticle.objects.filter(category__in=['playbook', 'architecture']).first()
    reason = (
        f"Targets a {gap_val:.1f}% gap in {gap_info['label']} with +{projected_gain}% "
        f"projected uplift in ~{est_hours} hrs."
        if gap_val > 0
        else f"Deepens mastery in {gap_info['label']} (+{projected_gain}% stretch growth in ~{est_hours} hrs)."
    )

    return {
        'course': course,
        'enrollment': enrollment,
        'competency_label': gap_info['label'],
        'gap': gap_val,
        'remaining_modules': len(remaining_mods),
        'estimated_hours': est_hours,
        'projected_gain': projected_gain,
        'priority_score': priority_score,
        'reason': reason,
        'mentor_match': mentor_score,
        'playbook': related_article,
    }


def generate_futuristic_recommendations(user, track=None, limit=3):
    """Produce ranked next-best courses, mentor matches, and mastery ETA forecast."""
    diagnostics = compute_readiness_and_gaps(user, track=track)
    gap_map = {item['area']: item for item in diagnostics['gaps']}

    enrollments = {
        enr.course_id: enr
        for enr in Enrollment.objects.filter(user=user).select_related('course')
    }
    completed_mod_ids = set(
        ModuleProgress.objects.filter(user=user, completed=True).values_list('module_id', flat=True)
    )

    courses = Course.objects.filter(is_published=True).prefetch_related('modules').annotate(
        peer_count=Count('enrollments')
    )
    candidates = []
    for course in courses:
        enr = enrollments.get(course.id)
        if enr and enr.status == 'completed':
            continue
        candidates.append(_build_course_recommendation(course, enr, gap_map, completed_mod_ids, user))

    ranked = sorted(candidates, key=lambda c: c['priority_score'], reverse=True)[:limit]
    profile = get_or_create_profile(user)
    weekly_goal = max(1, profile.weekly_goal_modules)
    total_remaining = sum(max(1, item['remaining_modules']) for item in ranked)
    est_weeks = max(1, round((total_remaining / weekly_goal) + 0.4))
    eta_date = (timezone.now() + timedelta(weeks=est_weeks)).strftime("%b %d, %Y")
    projected_readiness = min(100.0, round(diagnostics['readiness_index'] + (len(ranked) * 6.5), 1))

    eta_forecast = {
        'weekly_goal': weekly_goal,
        'remaining_modules': total_remaining,
        'estimated_weeks': est_weeks,
        'eta_date': eta_date,
        'projected_readiness': projected_readiness,
    }
    return {
        'diagnostics': diagnostics,
        'recommendations': ranked,
        'eta_forecast': eta_forecast,
    }


def compute_cohort_benchmark_vector():
    """Return average scores across top-half public learners for radar overlays."""
    averages = {}
    for key, _ in CompetencyScore.COMPETENCY_DIMENSIONS:
        avg_val = CompetencyScore.objects.filter(
            competency_area=key,
            user__profile__is_public=True,
        ).aggregate(Avg('score'))['score__avg']
        averages[key] = round(float(avg_val or 75.0), 1)
    return averages


def get_peer_directory_and_matches(user, domain_filter=''):
    """Build cohort leaderboard and gap-matched peers/mentors for the follow system."""
    diagnostics = compute_readiness_and_gaps(user)
    weak_areas = [g['area'] for g in diagnostics['gaps'][:2]]
    following_ids = set(
        PeerFollow.objects.filter(follower=user).values_list('following_id', flat=True)
    )

    profiles = LearnerProfile.objects.filter(is_public=True).select_related('user', 'target_track')
    if domain_filter:
        profiles = profiles.filter(primary_focus=domain_filter)

    leaderboard = []
    suggested_peers = []
    for prof in profiles:
        peer_scores = get_user_competency_map(prof.user)
        avg_comp = round(sum(peer_scores.values()) / len(peer_scores), 1) if peer_scores else 0.0
        cert_count = prof.user.certificates.count()
        completed_count = prof.user.enrollments.filter(status='completed').count()
        is_following = prof.user_id in following_ids
        weak_match_score = max((peer_scores.get(area, 0.0) for area in weak_areas), default=0.0)

        entry = {
            'profile': prof,
            'user': prof.user,
            'avg_competency': avg_comp,
            'cert_count': cert_count,
            'completed_count': completed_count,
            'is_following': is_following,
            'is_self': prof.user_id == user.id,
            'top_scores': peer_scores,
            'weak_match_score': round(weak_match_score, 1),
        }
        leaderboard.append(entry)
        if prof.user_id != user.id and not is_following and weak_match_score >= 75.0:
            suggested_peers.append(entry)

    leaderboard.sort(key=lambda x: (x['avg_competency'], x['profile'].xp_points), reverse=True)
    suggested_peers.sort(key=lambda x: x['weak_match_score'], reverse=True)
    return {
        'leaderboard': leaderboard,
        'suggested_peers': suggested_peers[:3],
        'following_count': len(following_ids),
        'weak_areas': diagnostics['gaps'][:2],
    }


def recalculate_course_progress(user, course):
    """Recompute exact Enrollment progress from ModuleProgress and issue Certificate at 100%."""
    enrollment, _ = Enrollment.objects.get_or_create(
        user=user,
        course=course,
        defaults={'status': 'in_progress', 'progress_percentage': 0},
    )
    total_modules = course.modules.count()
    if total_modules == 0:
        return enrollment, None

    completed_count = ModuleProgress.objects.filter(
        user=user,
        module__course=course,
        completed=True,
    ).count()
    pct = min(100, round((completed_count / total_modules) * 100))

    certificate = None
    newly_completed = False
    if pct >= 100:
        newly_completed = enrollment.status != 'completed'
        enrollment.progress_percentage = 100
        enrollment.status = 'completed'
        if not enrollment.completed_at:
            enrollment.completed_at = timezone.now()
        certificate, _ = Certificate.objects.get_or_create(
            user=user,
            course=course,
            defaults={'final_score': 100.00},
        )
    else:
        enrollment.progress_percentage = pct
        enrollment.status = 'in_progress'

    enrollment.save()

    if newly_completed:
        profile = get_or_create_profile(user)
        profile.xp_points += 120
        profile.save(update_fields=['xp_points'])
        boost_competency_score(
            user,
            course.category,
            delta=8.0,
            note=f"Automated mastery uplift upon completing {course.code}.",
        )

    return enrollment, certificate


def mark_module_completed(user, module):
    """Record per-module completion, grant XP, and refresh parent Enrollment progress."""
    progress, _ = ModuleProgress.objects.get_or_create(user=user, module=module)
    first_completion = not progress.completed
    if first_completion:
        progress.completed = True
        progress.completed_at = timezone.now()
        progress.save()
        profile = get_or_create_profile(user)
        profile.xp_points += 35
        profile.save(update_fields=['xp_points'])

    enrollment, certificate = recalculate_course_progress(user, module.course)
    return progress, enrollment, certificate, first_completion


def evaluate_quiz_submission(user, quiz, post_data):
    """Grade QuizQuestion choices from POST payload, store QuizAttempt, and boost skill."""
    questions = list(quiz.questions.prefetch_related('choices'))
    total_count = len(questions)
    correct_count = 0
    feedback_rows = []

    for question in questions:
        selected_id = post_data.get(f"question_{question.id}")
        choices = list(question.choices.all())
        correct_choice = next((c for c in choices if c.is_correct), None)
        is_correct = bool(correct_choice and selected_id and str(correct_choice.id) == str(selected_id))
        if is_correct:
            correct_count += 1
        feedback_rows.append({
            'question': question,
            'is_correct': is_correct,
            'correct_choice': correct_choice,
        })

    score_pct = round((correct_count / total_count) * 100, 2) if total_count else 100.0
    passed = score_pct >= quiz.passing_score

    attempt = QuizAttempt.objects.create(
        user=user,
        quiz=quiz,
        score_percentage=score_pct,
        correct_count=correct_count,
        total_count=total_count,
        passed=passed,
    )

    if passed:
        progress, _ = ModuleProgress.objects.get_or_create(user=user, module=quiz.module)
        first_pass = not progress.quiz_passed
        progress.quiz_passed = True
        progress.completed = True
        if not progress.completed_at:
            progress.completed_at = timezone.now()
        progress.save()
        recalculate_course_progress(user, quiz.module.course)
        if first_pass:
            profile = get_or_create_profile(user)
            profile.xp_points += 50
            profile.save(update_fields=['xp_points'])
            boost_competency_score(
                user,
                quiz.module.course.category,
                delta=6.0,
                note=f"Automated quiz mastery gain ({score_pct}%) in {quiz.module.course.code}.",
            )

    return attempt, feedback_rows


def evaluate_lab_submission(user, challenge, submission_text):
    """Evaluate hands-on scenario lab response against technical verification concepts."""
    cleaned = submission_text.strip()
    keywords = [kw.strip() for kw in challenge.validation_keywords.split(',') if kw.strip()]
    lower_body = cleaned.lower()

    matched = [kw for kw in keywords if kw.lower() in lower_body]
    missing = [kw for kw in keywords if kw.lower() not in lower_body]

    if keywords and len(cleaned) >= 40:
        coverage = round((len(matched) / len(keywords)) * 100)
    elif len(cleaned) >= 40:
        coverage = 80
    else:
        coverage = 20

    existing = LabSubmission.objects.filter(user=user, challenge=challenge).first()
    already_verified = bool(existing and existing.status == 'verified')
    is_verified = coverage >= 60 and len(cleaned) >= 40

    if is_verified:
        status = 'verified'
        feedback = (
            f"Architecture check passed ({coverage}% concept coverage). "
            f"Verified principles: {', '.join(matched) or 'well-structured remediation'}."
        )
    else:
        status = 'needs_revision'
        missing_hint = ', '.join(missing[:3]) if missing else 'more detailed technical steps (>= 40 chars)'
        feedback = (
            f"Coverage reached {coverage}% (minimum 60% required). "
            f"Consider addressing: {missing_hint}."
        )

    submission, _ = LabSubmission.objects.update_or_create(
        user=user,
        challenge=challenge,
        defaults={
            'submission_text': cleaned,
            'score_percentage': coverage,
            'status': status,
            'feedback': feedback,
        },
    )

    if is_verified and not already_verified:
        profile = get_or_create_profile(user)
        profile.xp_points += challenge.xp_reward
        profile.save(update_fields=['xp_points'])
        boost_competency_score(
            user,
            challenge.module.course.category,
            delta=7.5,
            note=f"Verified practical scenario lab '{challenge.title}'.",
        )

    return submission


def get_peer_activity_feed(user, limit=6):
    """Build recent milestone highlights from followed peers or cohort leaders."""
    following_ids = list(
        PeerFollow.objects.filter(follower=user).values_list('following_id', flat=True)
    )
    events = []

    certs = Certificate.objects.select_related('user', 'course')
    if following_ids:
        certs = certs.filter(user_id__in=following_ids)
    for cert in certs[:limit]:
        events.append({
            'user': cert.user,
            'badge': 'Credential',
            'text': f"earned verified completion in {cert.course.code}",
            'timestamp': cert.issued_at,
        })

    labs = LabSubmission.objects.filter(status='verified').select_related('user', 'challenge', 'challenge__module__course')
    if following_ids:
        labs = labs.filter(user_id__in=following_ids)
    for lab in labs[:limit]:
        events.append({
            'user': lab.user,
            'badge': 'Lab Verified',
            'text': f"solved '{lab.challenge.title}' ({lab.score_percentage}%)",
            'timestamp': lab.submitted_at,
        })

    quizzes = QuizAttempt.objects.filter(passed=True).select_related('user', 'quiz', 'quiz__module__course')
    if following_ids:
        quizzes = quizzes.filter(user_id__in=following_ids)
    for attempt in quizzes[:limit]:
        events.append({
            'user': attempt.user,
            'badge': 'Quiz Passed',
            'text': f"scored {attempt.score_percentage}% on {attempt.quiz.title}",
            'timestamp': attempt.attempted_at,
        })

    events.sort(key=lambda e: e['timestamp'], reverse=True)
    return events[:limit]
