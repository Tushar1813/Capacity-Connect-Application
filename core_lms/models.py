"""
Data Models for Capacity Connect LMS.

Covers:
- Core LMS: Course, Module, Quiz, Enrollment, CompetencyScore, KnowledgeArticle
- Predictive Tracks & Profiles: CareerTrack, LearnerProfile, PeerFollow
- Interactive Learning & Verification: ModuleProgress, QuizQuestion, QuizChoice,
  QuizAttempt, LabChallenge, LabSubmission, ModuleNote, Certificate
"""

import uuid
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from django.utils.text import slugify


class Course(models.Model):
    """
    Represents a training or capacity-building course in the portal.
    """
    CATEGORY_CHOICES = [
        ('cloud_devops', 'Cloud Infrastructure & DevOps'),
        ('software_eng', 'Software Engineering & Architecture'),
        ('agile_gov', 'Agile Governance & Delivery'),
        ('data_analytics', 'Data Literacy & Analytics'),
        ('security', 'Cybersecurity & Compliance'),
    ]

    LEVEL_CHOICES = [
        ('foundational', 'Foundational'),
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
    ]

    title = models.CharField(max_length=200, help_text="Course title")
    code = models.CharField(max_length=50, unique=True, help_text="Course identification code (e.g., CC-DEVOPS-101)")
    description = models.TextField(help_text="Comprehensive overview of the course objectives")
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='cloud_devops')
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default='foundational')
    instructor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='courses_instructed',
        help_text="Course author or instructor"
    )
    is_published = models.BooleanField(default=True, help_text="Visibility toggle for learner catalog")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Course"
        verbose_name_plural = "Courses"

    def __str__(self):
        return f"[{self.code}] {self.title}"

    @property
    def total_modules(self):
        return self.modules.count()


class Module(models.Model):
    """
    A single instructional chapter or unit inside a Course.
    """
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='modules')
    title = models.CharField(max_length=200, help_text="Module title")
    order = models.PositiveIntegerField(default=1, help_text="Sequence order within the course")
    content = models.TextField(help_text="Detailed instructional content, lecture notes, or guide")
    estimated_duration = models.PositiveIntegerField(default=30, help_text="Estimated study duration in minutes")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['course', 'order']
        unique_together = ('course', 'order')
        verbose_name = "Course Module"
        verbose_name_plural = "Course Modules"

    def __str__(self):
        return f"{self.course.code} - Mod {self.order}: {self.title}"


class Quiz(models.Model):
    """
    A knowledge verification quiz associated with a Course Module.
    """
    module = models.OneToOneField(Module, on_delete=models.CASCADE, related_name='quiz')
    title = models.CharField(max_length=200, help_text="Quiz assessment title")
    passing_score = models.PositiveIntegerField(default=70, help_text="Minimum passing percentage (e.g., 70 for 70%)")
    total_questions = models.PositiveIntegerField(default=5, help_text="Number of evaluation questions")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Module Quiz"
        verbose_name_plural = "Module Quizzes"

    def __str__(self):
        return f"Quiz: {self.title} ({self.module.course.code})"


class Enrollment(models.Model):
    """
    Learner enrollment status, progress percentage, and completion timestamps.
    """
    STATUS_CHOICES = [
        ('enrolled', 'Enrolled'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('dropped', 'Dropped'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='enrolled')
    progress_percentage = models.PositiveIntegerField(default=0, help_text="Progress from 0 to 100")
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'course')
        ordering = ['-enrolled_at']
        verbose_name = "Enrollment"
        verbose_name_plural = "Enrollments"

    def __str__(self):
        return f"{self.user.username} -> {self.course.code} ({self.status} - {self.progress_percentage}%)"


class CompetencyScore(models.Model):
    """
    Quantitative capability scores for workforce skill matrices and radar chart analytics.
    """
    COMPETENCY_DIMENSIONS = [
        ('cloud_devops', 'Cloud Infrastructure & DevOps'),
        ('software_eng', 'Software Architecture & Development'),
        ('agile_delivery', 'Agile Governance & Delivery'),
        ('data_literacy', 'Data Literacy & Analytics'),
        ('cybersecurity', 'Cybersecurity & Compliance'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='competency_scores')
    competency_area = models.CharField(max_length=50, choices=COMPETENCY_DIMENSIONS)
    score = models.DecimalField(max_digits=5, decimal_places=2, help_text="Assessed score (0.00 to 100.00)")
    assessment_date = models.DateField(auto_now=True)
    evaluator = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='evaluated_scores',
        help_text="Lead assessor or automated evaluation engine"
    )
    remarks = models.TextField(blank=True, null=True, help_text="Evaluator observations or recommended action plan")

    class Meta:
        ordering = ['user', 'competency_area']
        unique_together = ('user', 'competency_area')
        verbose_name = "Competency Score"
        verbose_name_plural = "Competency Scores"

    def __str__(self):
        return f"{self.user.username} - {self.get_competency_area_display()}: {self.score}%"


class KnowledgeArticle(models.Model):
    """
    Knowledge Hub publication for organizational best practices, architecture blueprints, and playbooks.
    """
    CATEGORY_CHOICES = [
        ('playbook', 'DevOps & Infrastructure Playbook'),
        ('architecture', 'Systems Architecture Blueprint'),
        ('best_practice', 'Engineering Best Practice'),
        ('case_study', 'Capacity Building Case Study'),
    ]

    title = models.CharField(max_length=250)
    slug = models.SlugField(max_length=250, unique=True, blank=True)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='knowledge_articles')
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES, default='best_practice')
    summary = models.TextField(max_length=500, help_text="Executive summary of the publication")
    content = models.TextField(help_text="Detailed article content in markdown/HTML format")
    tags = models.CharField(max_length=200, help_text="Comma-separated keywords (e.g., Docker, Terraform, AWS, CI/CD)")
    is_featured = models.BooleanField(default=False, help_text="Highlight in Knowledge Hub carousel")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = "Knowledge Article"
        verbose_name_plural = "Knowledge Articles"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"[{self.get_category_display()}] {self.title}"


class CareerTrack(models.Model):
    """
    Target role skill profile used by the Predictive Trajectory & Skill-Gap Advisor.
    """
    title = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    tagline = models.CharField(max_length=160, blank=True)
    description = models.TextField()
    target_cloud_devops = models.PositiveIntegerField(default=85)
    target_software_eng = models.PositiveIntegerField(default=75)
    target_agile_delivery = models.PositiveIntegerField(default=75)
    target_data_literacy = models.PositiveIntegerField(default=70)
    target_cybersecurity = models.PositiveIntegerField(default=80)

    class Meta:
        ordering = ['title']
        verbose_name = "Career Track Benchmark"
        verbose_name_plural = "Career Track Benchmarks"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def target_vector(self):
        """Return target thresholds keyed by CompetencyScore dimension keys."""
        return {
            'cloud_devops': self.target_cloud_devops,
            'software_eng': self.target_software_eng,
            'agile_delivery': self.target_agile_delivery,
            'data_literacy': self.target_data_literacy,
            'cybersecurity': self.target_cybersecurity,
        }

    def __str__(self):
        return self.title


class LearnerProfile(models.Model):
    """
    Extended learner/mentor profile supporting XP, streaks, career goals, and peer visibility.
    """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    headline = models.CharField(max_length=160, default="Digital Capacity Builder")
    bio = models.TextField(blank=True)
    target_track = models.ForeignKey(
        CareerTrack,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='aspirants'
    )
    primary_focus = models.CharField(
        max_length=50,
        choices=CompetencyScore.COMPETENCY_DIMENSIONS,
        default='cloud_devops'
    )
    xp_points = models.PositiveIntegerField(default=100)
    streak_days = models.PositiveIntegerField(default=1)
    weekly_goal_modules = models.PositiveIntegerField(default=3)
    is_public = models.BooleanField(default=True, help_text="Show profile in Cohort Network & Leaderboard")
    mentor_badge = models.BooleanField(default=False)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-xp_points']
        verbose_name = "Learner Profile"
        verbose_name_plural = "Learner Profiles"

    @property
    def tier_title(self):
        """Return learner rank label derived from cumulative XP."""
        if self.xp_points >= 1200:
            return "Principal Architect"
        if self.xp_points >= 700:
            return "Senior Practitioner"
        if self.xp_points >= 300:
            return "Systems Builder"
        return "Rising Learner"

    def __str__(self):
        return f"{self.user.username} ({self.tier_title})"


class PeerFollow(models.Model):
    """
    Directed learner-to-peer/mentor follow relationship for social benchmarking.
    """
    follower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='following_relations')
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name='follower_relations')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('follower', 'following')
        ordering = ['-created_at']
        verbose_name = "Peer Follow"
        verbose_name_plural = "Peer Follows"

    def clean(self):
        if self.follower_id and self.follower_id == self.following_id:
            raise ValidationError("A learner cannot follow their own profile.")

    def __str__(self):
        return f"{self.follower.username} -> {self.following.username}"


class ModuleProgress(models.Model):
    """
    Exact per-module completion & quiz verification state per learner.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='module_progress')
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='learner_progress')
    completed = models.BooleanField(default=False)
    quiz_passed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'module')
        ordering = ['module__order']
        verbose_name = "Module Progress"
        verbose_name_plural = "Module Progress Records"

    def __str__(self):
        state = "Completed" if self.completed else "Active"
        return f"{self.user.username} - {self.module.title} ({state})"


class QuizQuestion(models.Model):
    """
    Individual multiple-choice evaluation prompt belonging to a module Quiz.
    """
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='questions')
    prompt = models.TextField()
    explanation = models.TextField(blank=True, help_text="Displayed after submission for adaptive feedback")
    order = models.PositiveIntegerField(default=1)

    class Meta:
        ordering = ['quiz', 'order', 'id']
        verbose_name = "Quiz Question"
        verbose_name_plural = "Quiz Questions"

    def __str__(self):
        return f"{self.quiz.title} - Q{self.order}"


class QuizChoice(models.Model):
    """
    Answer option for a QuizQuestion.
    """
    question = models.ForeignKey(QuizQuestion, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    class Meta:
        ordering = ['id']
        verbose_name = "Quiz Choice"
        verbose_name_plural = "Quiz Choices"

    def __str__(self):
        mark = "✓" if self.is_correct else "·"
        return f"[{mark}] {self.text[:60]}"


class QuizAttempt(models.Model):
    """
    Historical record of graded quiz submissions per learner.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score_percentage = models.DecimalField(max_digits=5, decimal_places=2)
    correct_count = models.PositiveIntegerField(default=0)
    total_count = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-attempted_at']
        verbose_name = "Quiz Attempt"
        verbose_name_plural = "Quiz Attempts"

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title}: {self.score_percentage}%"


class LabChallenge(models.Model):
    """
    Hands-on architecture or DevOps scenario task attached to complex modules.
    """
    DIFFICULTY_CHOICES = [
        ('intermediate', 'Intermediate'),
        ('advanced', 'Advanced'),
        ('expert', 'Expert'),
    ]

    module = models.OneToOneField(Module, on_delete=models.CASCADE, related_name='lab_challenge')
    title = models.CharField(max_length=200)
    scenario = models.TextField()
    starter_code = models.TextField(blank=True)
    validation_keywords = models.CharField(
        max_length=350,
        help_text="Comma-separated technical terms checked by the automated lab verifier"
    )
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='advanced')
    xp_reward = models.PositiveIntegerField(default=75)

    class Meta:
        verbose_name = "Scenario Lab Challenge"
        verbose_name_plural = "Scenario Lab Challenges"

    def __str__(self):
        return f"Lab: {self.title} ({self.module.course.code})"


class LabSubmission(models.Model):
    """
    Learner submission and automated/mentor verification record for a LabChallenge.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('verified', 'Verified'),
        ('needs_revision', 'Needs Revision'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='lab_submissions')
    challenge = models.ForeignKey(LabChallenge, on_delete=models.CASCADE, related_name='submissions')
    submission_text = models.TextField()
    score_percentage = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    feedback = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'challenge')
        ordering = ['-submitted_at']
        verbose_name = "Lab Submission"
        verbose_name_plural = "Lab Submissions"

    def __str__(self):
        return f"{self.user.username} - {self.challenge.title} ({self.status})"


class ModuleNote(models.Model):
    """
    Peer study notes & troubleshooting tips posted on complex learning modules.
    """
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name='notes')
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='module_notes')
    content = models.TextField(max_length=600)
    is_pinned = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-is_pinned', '-created_at']
        verbose_name = "Module Note"
        verbose_name_plural = "Module Notes"

    def __str__(self):
        return f"Note by {self.author.username} on {self.module.title}"


class Certificate(models.Model):
    """
    Verifiable completion credential generated automatically when a course hits 100%.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='certificates')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='certificates')
    certificate_code = models.CharField(max_length=32, unique=True, blank=True)
    final_score = models.DecimalField(max_digits=5, decimal_places=2, default=100.00)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'course')
        ordering = ['-issued_at']
        verbose_name = "Completion Certificate"
        verbose_name_plural = "Completion Certificates"

    def save(self, *args, **kwargs):
        if not self.certificate_code:
            token = uuid.uuid4().hex[:8].upper()
            self.certificate_code = f"CC-2026-{token}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.certificate_code} ({self.user.username} - {self.course.code})"


@receiver(post_save, sender=User)
def ensure_learner_profile(sender, instance, created, raw=False, **kwargs):
    """Ensure every newly created User receives an active LearnerProfile."""
    if raw or not created:
        return
    LearnerProfile.objects.get_or_create(user=instance)
